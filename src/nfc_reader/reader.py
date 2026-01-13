"""
NFC Card Reader Module

Uses Sony RC-S380/P to read IC card info and get ID/UTC timestamp.
"""
import nfc
import structlog
from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Callable


logger = structlog.get_logger(__name__)


@dataclass
class CardReadResult:
    """Card read result"""
    card_id: str          # IC Card IDm (Identifier)
    timestamp: datetime   # Read timestamp (UTC)
    
    def to_dict(self) -> dict:
        """Convert to dictionary"""
        return {
            "card_id": self.card_id,
            "timestamp": self.timestamp.isoformat()
        }


class NFCReader:
    """
    NFC Card Reader
    
    Reads card info from Sony RC-S380/P using nfcpy.
    """
    
    def __init__(
        self,
        device_path: str = "usb",
        on_card_read: Callable[[CardReadResult], None] | None = None
    ):
        """
        Initialize
        
        Args:
            device_path: NFC reader device path
            on_card_read: Callback function for card read
        """
        self.device_path = device_path
        self.on_card_read = on_card_read
        self._running = False
        self._clf: nfc.ContactlessFrontend | None = None
        
    def _on_connect(self, tag: nfc.tag.Tag) -> bool:
        """
        Callback for card connection
        
        Args:
            tag: Tag information read
            
        Returns:
            True: Release tag after processing
        """
        try:
            # Get IDm (for Felica)
            card_id = tag.identifier.hex().upper()
            timestamp = datetime.now(timezone.utc)
            
            result = CardReadResult(
                card_id=card_id,
                timestamp=timestamp
            )
            
            logger.info(
                "Read card",
                card_id=card_id,
                timestamp=timestamp.isoformat()
            )
            
            # Call callback
            if self.on_card_read:
                self.on_card_read(result)
                
        except Exception as e:
            logger.error("Card read error", error=str(e))
            
        return True  # Release tag after processing
    
    def start(self, timeout: float | None = None) -> CardReadResult | None:
        """
        Start card reading (single read)
        
        Args:
            timeout: Timeout in seconds, None for unlimited
            
        Returns:
            Card read result, None on timeout
        """
        result: CardReadResult | None = None
        
        def on_connect(tag: nfc.tag.Tag) -> bool:
            nonlocal result
            try:
                card_id = tag.identifier.hex().upper()
                timestamp = datetime.now(timezone.utc)
                result = CardReadResult(card_id=card_id, timestamp=timestamp)
                logger.info("Read card", card_id=card_id)
            except Exception as e:
                logger.error("Card read error", error=str(e))
            return True
        
        try:
            with nfc.ContactlessFrontend(self.device_path) as clf:
                clf.connect(
                    rdwr={"on-connect": on_connect},
                    terminate=lambda: not self._running if timeout is None else None
                )
        except IOError as e:
            logger.error("Failed to connect to NFC reader", error=str(e))
            raise
            
        return result
    
    def start_continuous(self, interval: float = 0.5) -> None:
        """
        Start continuous card reading
        
        Args:
            interval: Reading interval in seconds
        """
        self._running = True
        logger.info("NFC Reader started", device=self.device_path)
        
        try:
            with nfc.ContactlessFrontend(self.device_path) as clf:
                self._clf = clf
                while self._running:
                    clf.connect(
                        rdwr={"on-connect": self._on_connect},
                        terminate=lambda: not self._running
                    )
        except IOError as e:
            logger.error("Failed to connect to NFC reader", error=str(e))
            raise
        finally:
            self._clf = None
            
    def stop(self) -> None:
        """Stop card reading"""
        self._running = False
        logger.info("NFC Reader stopped")
