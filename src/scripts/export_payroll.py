"""
Payroll CSV Export Script

Generates wallet addresses from NFC ID list and calculates USD allocation based on points.
Exports CSV for payroll transfer and sends system fee (0.2%).

Usage:
    python src/scripts/export_payroll.py \
        --token 0x<MockMUSD_ADDRESS> \
        --amount 100 \
        --system-wallet 0x<SYSTEM_WALLET> \
        --nfc-ids-file data/nfc_ids.txt \
        --export-csv payroll_2026_01.csv
"""
import sys
import argparse
import csv
from pathlib import Path
import structlog
from web3 import Web3

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import get_settings
from src.mantle.client import MantleClient
from src.wallet.generator import WalletGenerator

logger = structlog.get_logger(__name__)


def load_nfc_ids(file_path: str) -> list[str]:
    """Load NFC ID list file"""
    with open(file_path, 'r') as f:
        return [line.strip() for line in f if line.strip()]


def main():
    parser = argparse.ArgumentParser(description="Payroll CSV Export Tool")
    parser.add_argument("--token", type=str, required=True, help="MockMUSD Contract Address")
    parser.add_argument("--amount", type=float, required=True, help="Total Distribution Amount (mUSD)")
    parser.add_argument("--system-wallet", type=str, required=True, help="System Provider Wallet Address")
    parser.add_argument("--nfc-ids-file", type=str, default="data/nfc_ids.txt", help="NFC ID List File")
    parser.add_argument("--export-csv", type=str, default="payroll_export.csv", help="CSV Output Path")
    parser.add_argument("--dry-run", action="store_true", help="Simulation Only")
    args = parser.parse_args()

    settings = get_settings()
    
    if not settings.mantle_private_key or not settings.contract_address:
        logger.error("Environment variables not set (MANTLE_PRIVATE_KEY, CONTRACT_ADDRESS)")
        return

    mantle = MantleClient(
        rpc_url=settings.mantle_rpc_url,
        private_key=settings.mantle_private_key,
        contract_address=settings.contract_address
    )
    
    # Initialize WalletGenerator
    wallet_gen = WalletGenerator(salt=settings.wallet_generation_salt)
    
    logger.info(
            "Starting Payroll CSV Export Process",
        dry_run=args.dry_run,
        total_amount=args.amount,
        system_wallet=args.system_wallet
    )
    
    try:
        # 1. Load NFC ID List
        nfc_ids = load_nfc_ids(args.nfc_ids_file)
        logger.info(f"NFC ID List Loaded: {len(nfc_ids)} entries")
        
        # 2. Get wallet address and points from each NFC ID
        allocations = {}
        total_points = 0
        
        for nfc_id in nfc_ids:
            try:
                # nfc_ids.txt is a raw ID list
                raw_nfc_id = nfc_id
                
                # NFC ID → Wallet (deterministic generation)
                wallet = wallet_gen.generate_from_id(raw_nfc_id)
                
                # Wallet → Points
                points = mantle.get_points(wallet.address)
                
                if points > 0:
                    allocations[nfc_id] = {
                        'wallet': wallet.address,
                        'points': points
                    }
                    total_points += points
                    logger.info(
                        f"Points retrieved: {nfc_id}",
                        wallet=wallet.address,
                        points=points
                    )
            except Exception as e:
                logger.error(f"NFC ID processing error: {nfc_id}", error=str(e))
        
        logger.info(f"Total points: {total_points} pt")
        
        if total_points == 0:
            logger.warning("Total points is 0, aborting process")
            # Raise error to notify frontend
            raise ValueError("NO_POINTS_FOUND")
            return
        
        # 3. Calculate distribution amount
        total_amount = args.amount
        system_fee = total_amount * 0.002  # 0.2%
        distributable = total_amount - system_fee
        
        logger.info(
            "Allocation calculation complete",
            total_amount=total_amount,
            system_fee=system_fee,
            distributable=distributable
        )
        
        # 4. Send system fee (actual ERC20 transfer)
        if not args.dry_run:
            system_fee_wei = Web3.to_wei(system_fee, "ether")
            tx_hash = mantle.send_erc20(args.token, args.system_wallet, system_fee_wei)
            logger.info("System fee sent", tx_hash=tx_hash, amount=system_fee)
        else:
            logger.info("[Dry Run] Skipping system fee transfer", amount=system_fee)
        
        # 5. CSV generation
        csv_data = []
        for nfc_id, data in allocations.items():
            usd_allocation = (data['points'] / total_points) * distributable
            csv_data.append({
                'nfc_id': nfc_id,
                'usd_allocation': f"{usd_allocation:.2f}"
            })
        
        with open(args.export_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['nfc_id', 'usd_allocation'])
            writer.writeheader()
            writer.writerows(csv_data)
        
        logger.info(f"CSV generated: {args.export_csv}")
        
        # 6. Reset Points
        if not args.dry_run:
            for nfc_id, data in allocations.items():
                try:
                    reset_tx = mantle.reset_points(data['wallet'])
                    logger.info(f"Points reset: {nfc_id}", tx_hash=reset_tx)
                except Exception as e:
                    logger.error(f"Points reset error: {nfc_id}", error=str(e))
        else:
            logger.info("[Dry Run] Skipping point reset")
        
        logger.info(
            "Payroll CSV Export Complete",
            total_distributed=f"{distributable:.2f} USD",
            system_fee=f"{system_fee:.2f} mUSD"
        )
        
    except Exception as e:
        logger.error("General Error", error=str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()
