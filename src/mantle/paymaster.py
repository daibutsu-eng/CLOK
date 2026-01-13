"""
Paymaster Service Module

Using ERC-4337 Account Abstraction,
providing functionality for administrators to sponsor gas fees.
"""
import structlog
from web3 import Web3
from typing import Any


logger = structlog.get_logger(__name__)


class PaymasterService:
    """
    Paymaster Service
    
    Uses ERC-4337 Paymaster to sponsor users' gas fees.
    
    Note:
        Current implementation uses direct gas payment from admin EOA.
        Full Account Abstraction with Bundler/Paymaster planned for future.
    """
    
    def __init__(
        self,
        admin_address: str,
        entrypoint_address: str | None = None,
        paymaster_address: str | None = None
    ):
        """
        Initialization
        
        Args:
            admin_address: Admin EOA address
            entrypoint_address: ERC-4337 EntryPoint address (optional)
            paymaster_address: Paymaster contract address (optional)
        """
        self.admin_address = admin_address
        self.entrypoint_address = entrypoint_address
        self.paymaster_address = paymaster_address
        
        logger.info(
            "Paymaster service initialized",
            admin=admin_address,
            mode="direct_sponsorship"  # Current is direct payment mode
        )
        
    def get_sponsorship_mode(self) -> str:
        """
        Get current sponsorship mode
        
        Returns:
            "direct": Direct payment from admin EOA
            "erc4337": Via ERC-4337 Paymaster
        """
        if self.paymaster_address:
            return "erc4337"
        return "direct"
        
    def estimate_gas_cost(
        self,
        gas_limit: int,
        gas_price: int
    ) -> dict:
        """
        Estimate gas cost
        
        Args:
            gas_limit: Gas limit
            gas_price: Gas price (Wei)
            
        Returns:
            Estimate info
        """
        total_cost_wei = gas_limit * gas_price
        total_cost_mnt = Web3.from_wei(total_cost_wei, "ether")
        
        return {
            "gas_limit": gas_limit,
            "gas_price_wei": gas_price,
            "gas_price_gwei": Web3.from_wei(gas_price, "gwei"),
            "total_cost_wei": total_cost_wei,
            "total_cost_mnt": float(total_cost_mnt),
            "sponsored_by": self.admin_address
        }
        
    def validate_user_operation(self, user_op: dict) -> bool:
        """
        Validate UserOperation
        
        In a full ERC-4337 implementation, the Paymaster decides whether
        to sponsor gas.
        
        Args:
            user_op: ERC-4337 UserOperation
            
        Returns:
            Whether to sponsor
            
        Note:
            Currently always returns True (sponsors all transactions)
        """
        # TODO: Whitelisting, rate limiting, etc. in the future
        logger.debug("UserOperation inspection", sender=user_op.get("sender"))
        return True
        
    def get_paymaster_data(self, user_op: dict) -> bytes:
        """
        Generate Paymaster data
        
        In a full ERC-4337 implementation, generates Paymaster 
        signature/data for UserOperation.
        
        Args:
            user_op: ERC-4337 UserOperation
            
        Returns:
            Paymaster data
            
        Note:
            Returns empty bytes in direct payment mode
        """
        if self.get_sponsorship_mode() == "direct":
            return b""
            
        # TODO: Implement when ERC-4337 Paymaster is supported
        raise NotImplementedError(
            "ERC-4337 Paymaster mode is not implemented"
        )
        
    def get_status(self) -> dict:
        """
        Get service status
        
        Returns:
            Status info
        """
        return {
            "mode": self.get_sponsorship_mode(),
            "admin_address": self.admin_address,
            "entrypoint_address": self.entrypoint_address,
            "paymaster_address": self.paymaster_address,
            "description": (
                "Direct gas payment from admin EOA"
                if self.get_sponsorship_mode() == "direct"
                else "Gas payment via ERC-4337 Paymaster"
            )
        }
