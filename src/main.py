"""
CLOK - NFC Attendance System Main Entry Point

Runs on Raspberry Pi Docker environment, providing:
1. IC Card Reading via NFC Reader
2. Attendance ZKP Calculation (Future Work)
3. Mantle Network Interaction
"""
import asyncio
import signal
import sys
import structlog
import time
from pathlib import Path
from datetime import datetime

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from config.settings import get_settings, Settings
from src.nfc_reader.reader import NFCReader, CardReadResult
from src.nfc_reader.audio import AudioPlayer

from src.mantle.client import MantleClient
from src.mantle.paymaster import PaymasterService
from src.wallet.generator import WalletGenerator

import logging

# Standard library logging setup (INFO level and above)
logging.basicConfig(
    format="%(message)s",
    stream=sys.stdout,
    level=logging.INFO,
)

# Logging configuration
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


class CLOKApplication:
    """
    CLOK (Clock) Attendance Application
    
    Integrates NFC card reading, audio feedback,
    and attendance recording on Mantle Network.
    """
    
    def __init__(self, settings: Settings):
        """
        Initialize
        
        Args:
            settings: Application settings
        """
        self.settings = settings
        self._running = False
        self._last_card_id: str | None = None
        self._last_read_time: datetime | None = None
        
        # Initialize components
        self.nfc_reader: NFCReader | None = None
        self.audio: AudioPlayer | None = None

        self.mantle: MantleClient | None = None
        self.wallet_gen: WalletGenerator | None = None
        self.paymaster: PaymasterService | None = None
        
    def initialize(self) -> None:
        """Initialize all components"""
        logger.info("Initializing CLOK Application...")
        
        # NFC Reader
        self.nfc_reader = NFCReader(
            device_path=self.settings.nfc_device_path,
            on_card_read=self._on_card_read
        )
        
        # Audio Player
        self.audio = AudioPlayer(self.settings.sound_dir)
        self.audio.initialize()
        
        # Mantle Client
        self.mantle = MantleClient(
            rpc_url=self.settings.mantle_rpc_url,
            private_key=self.settings.mantle_private_key,
            contract_address=self.settings.contract_address
        )
        
        # Wallet Generator
        self.wallet_gen = WalletGenerator(self.settings.wallet_generation_salt)
        
        # Paymaster Service
        self.paymaster = PaymasterService(
            admin_address=self.mantle.address
        )
        
        logger.info(
            "CLOK Application Initialized",
            mantle_address=self.mantle.address,
            mantle_connected=self.mantle.is_connected,
            contract_configured=bool(self.settings.contract_address)
        )
        
    def _on_card_read(self, result: CardReadResult) -> None:
        """
        Callback upon card read
        
        Args:
            result: Read result
        """
        logger.info(
            "Card detected",
            card_id=result.card_id,
            timestamp=result.timestamp.isoformat()
        )
        
        # Prevent duplicate reads (same card within 2 seconds)
        if (
            self._last_card_id == result.card_id and
            self._last_read_time and
            (result.timestamp - self._last_read_time).total_seconds() < 2.0
        ):
            logger.debug("Skipping duplicate read")
            return
            
        self._last_card_id = result.card_id
        self._last_read_time = result.timestamp
        
        # Play sound
        if self.audio:
            self.audio.play_beep(self.settings.beep_sound_file)

        # Auto Register ID
        self._register_id_if_new(result.card_id)
            
        # Write to Mantle
        self._record_attendance(result)

    def _register_id_if_new(self, card_id: str) -> None:
        """
        Append ID to file if unknown
        
        Args:
            card_id: Card ID
        """
        try:
            # Resolve path (env or default)
            nfc_ids_file = Path("data/nfc_ids.txt")
            
            # Create directory if missing
            nfc_ids_file.parent.mkdir(parents=True, exist_ok=True)
            
            # Create file if missing
            if not nfc_ids_file.exists():
                nfc_ids_file.touch()
            
            # Check existing IDs
            existing_ids = set()
            with open(nfc_ids_file, "r") as f:
                for line in f:
                    stripped = line.strip()
                    if stripped:
                        existing_ids.add(stripped)
            
            if card_id not in existing_ids:
                logger.info(f"New ID detected: {card_id} -> Adding to list")
                with open(nfc_ids_file, "a") as f:
                    f.write(f"{card_id}\n")
        except Exception as e:
            logger.error("ID Registration Failed", error=str(e), card_id=card_id)
        

            
    def _record_attendance(self, result: CardReadResult) -> None:
        """
        Record attendance to blockchain
        
        Args:
            result: Card read result
        """
        if not self.mantle:
            logger.warning("Mantle client not initialized")
            return
            
        if not self.settings.contract_address:
            logger.warning(
                "Contract address not set. "
                "Attendance recording skipped."
            )
            return
            
        try:
            # 1. Generate Wallet
            account = self.wallet_gen.generate_from_id(result.card_id)
            user_address = account.address
            logger.info("Wallet generated", address=user_address)

            # 2. Check current status (Clocked in?)
            latest_record = self.mantle.get_latest_record(user_address)
            
            is_clock_in = True
            if latest_record and latest_record['isClockIn']:
                # If last was Clock In, this is Clock Out
                is_clock_in = False
            
            action_type = "Clock In" if is_clock_in else "Clock Out"
            logger.info(f"Action: {action_type}", user=user_address)

            # 3. Record to Blockchain (Contract handles overtime/points)
            tx_hash = self.mantle.log_attendance_for(
                target_user=user_address,
                card_id=result.card_id,
                timestamp=int(time.time()),
                is_clock_in=is_clock_in
            )
            
            # Await transaction receipt
            logger.info(f"Waiting for receipt: {tx_hash}")
            try:
                receipt = self.mantle.wait_for_receipt(tx_hash)
                if receipt and receipt.get("status") == 1:
                    logger.info("Tx Success", tx_hash=tx_hash)
                else:
                    logger.error("Tx Failed", tx_hash=tx_hash, receipt=str(receipt))
            except Exception as e:
                logger.error("Receipt check failed", error=str(e))

            # 4. Estimate Gas Cost (For Logging)
            if self.paymaster:
                gas_info = self.paymaster.estimate_gas_cost(
                    gas_limit=500000,
                    gas_price=self.mantle.w3.eth.gas_price
                )
                logger.debug(
                    "Gas Cost Info",
                    total_cost_mnt=gas_info["total_cost_mnt"],
                    sponsored_by=gas_info["sponsored_by"]
                )

            # 5. Check Points (For Display)
            try:
                points = self.mantle.get_points(user_address)
                logger.info("Current Points", user=user_address, points=points)
            except Exception as e:
                logger.warning("Failed to get points", error=str(e))
                
        except Exception as e:
            logger.error(
                "Attendance record error",
                error=str(e),
                card_id=result.card_id
            )
            # Log error details
            import traceback
            logger.error(traceback.format_exc())
            
    async def run(self) -> None:
        """Run main loop"""
        self._running = True
        
        logger.info("CLOK application started")
        logger.info("Please tap NFC card...")
        
        # Signal Handlers
        loop = asyncio.get_event_loop()
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, self.stop)
            
        try:
            # Run NFC reader continuous loop in separate thread
            await asyncio.get_event_loop().run_in_executor(
                None,
                self.nfc_reader.start_continuous
            )
        except KeyboardInterrupt:
            logger.info("Keyboard interrupt received")
        finally:
            self.cleanup()
            
    def stop(self) -> None:
        """Stop Application"""
        logger.info("Stopping CLOK application...")
        self._running = False
        
        if self.nfc_reader:
            self.nfc_reader.stop()
            
    def cleanup(self) -> None:
        """Cleanup Resources"""
        logger.info("Cleaning up resources...")
        
        # Audio Cleanup
        if self.audio:
            self.audio.cleanup()
            
        logger.info("Cleanup complete")


async def main() -> None:
    """Main Entry Point"""
    try:
        # Load Settings
        settings = get_settings()
        
        # Init and Run App
        app = CLOKApplication(settings)
        app.initialize()
        await app.run()
        
    except Exception as e:
        logger.error("Application Error", error=str(e))
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
