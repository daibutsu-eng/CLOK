"""
Wallet Generation Module

Deterministically generate wallet address and private key from NFC card ID.
"""
import structlog
from web3 import Web3
from eth_account import Account
from eth_account.signers.local import LocalAccount

logger = structlog.get_logger(__name__)


class WalletGenerator:
    """NFC ID-based Wallet Generator"""
    
    def __init__(self, salt: str):
        """
        Initialization
        
        Args:
            salt: Salt for generation (prevents guessing)
        """
        if not salt or salt == "change_this_to_random_string":
            logger.warning("Default or empty salt is used. Security risk.")
            
        self.salt = salt
        
    def generate_from_id(self, card_id: str) -> LocalAccount:
        """
        Generate wallet from card ID
        
        Args:
            card_id: IC Card identification ID
            
        Returns:
            LocalAccount: Generated account
        """
        # Hash card ID combined with salt
        # This ensures the same private key is always generated for the same card (deterministic)
        seed_string = f"{self.salt}:{card_id}"
        private_key_bytes = Web3.keccak(text=seed_string)
        
        # Create account from private key
        account: LocalAccount = Account.from_key(private_key_bytes)
        
        logger.debug(
            "Wallet generated",
            card_id=card_id,
            address=account.address
        )
        
        return account
