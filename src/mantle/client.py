"""
Mantle Network Client Module

Connects to Mantle Sepolia testnet and executes transactions.
"""
import structlog
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from eth_account import Account
from eth_account.signers.local import LocalAccount
from typing import Any
import time


logger = structlog.get_logger(__name__)


# ERC20 standard ABI (transfer function only)
ERC20_ABI = [
    {
        "constant": False,
        "inputs": [
            {"name": "_to", "type": "address"},
            {"name": "_value", "type": "uint256"}
        ],
        "name": "transfer",
        "outputs": [{"name": "", "type": "bool"}],
        "type": "function"
    },
    {
        "constant": True,
        "inputs": [{"name": "_owner", "type": "address"}],
        "name": "balanceOf",
        "outputs": [{"name": "balance", "type": "uint256"}],
        "type": "function"
    }
]


# CLOKCore contract ABI
ATTENDANCE_CONTRACT_ABI = [
    {
        "inputs": [
            {"internalType": "bytes32", "name": "cardIdHash", "type": "bytes32"},
            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
            {"internalType": "bool", "name": "isClockIn", "type": "bool"}
        ],
        "name": "logAttendance",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "user", "type": "address"},
            {"internalType": "bytes32", "name": "cardIdHash", "type": "bytes32"},
            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
            {"internalType": "bool", "name": "isClockIn", "type": "bool"}
        ],
        "name": "logAttendanceFor",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "anonymous": False,
        "inputs": [
            {"indexed": True, "internalType": "address", "name": "user", "type": "address"},
            {"indexed": False, "internalType": "bytes32", "name": "cardIdHash", "type": "bytes32"},
            {"indexed": False, "internalType": "uint256", "name": "timestamp", "type": "uint256"},
            {"indexed": False, "internalType": "bool", "name": "isClockIn", "type": "bool"},
            {"indexed": False, "internalType": "enum CLOKCore.OvertimeStatus", "name": "status", "type": "uint8"}
        ],
        "name": "AttendanceLogged",
        "type": "event"
    },
    {
        "anonymous": False,
        "inputs": [
            {"indexed": True, "internalType": "address", "name": "user", "type": "address"},
            {"indexed": False, "internalType": "uint256", "name": "amount", "type": "uint256"},
            {"indexed": False, "internalType": "uint256", "name": "totalPoints", "type": "uint256"}
        ],
        "name": "PointGranted",
        "type": "event"
    },
    {
        "inputs": [
            {"internalType": "address", "name": "", "type": "address"},
            {"internalType": "uint256", "name": "", "type": "uint256"}
        ],
        "name": "records",
        "outputs": [
            {"internalType": "bytes32", "name": "cardIdHash", "type": "bytes32"},
            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
            {"internalType": "bool", "name": "isClockIn", "type": "bool"},
            {"internalType": "enum CLOKCore.OvertimeStatus", "name": "status", "type": "uint8"}
        ],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "name": "users",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [],
        "name": "getUserCount",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "user", "type": "address"}],
        "name": "points",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "user", "type": "address"}],
        "name": "resetPoints",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "user", "type": "address"}],
        "name": "getRecordCount",
        "outputs": [{"internalType": "uint256", "name": "", "type": "uint256"}],
        "stateMutability": "view",
        "type": "function"
    },
    {
        "inputs": [{"internalType": "address", "name": "user", "type": "address"}],
        "name": "getLatestRecord",
        "outputs": [
            {"internalType": "bytes32", "name": "cardIdHash", "type": "bytes32"},
            {"internalType": "uint256", "name": "timestamp", "type": "uint256"},
            {"internalType": "bool", "name": "isClockIn", "type": "bool"},
            {"internalType": "enum CLOKCore.OvertimeStatus", "name": "status", "type": "uint8"}
        ],
        "stateMutability": "view",
        "type": "function"
    }
]


class MantleClient:
    """
    Mantle Network Client
    
    Connects to Mantle Sepolia testnet to record attendance.
    """
    
    # Mantle Sepolia settings
    CHAIN_ID = 5003
    DEFAULT_RPC_URL = "https://rpc.sepolia.mantle.xyz"
    
    def __init__(
        self,
        rpc_url: str,
        private_key: str,
        contract_address: str = ""
    ):
        """
        Initialize
        
        Args:
            rpc_url: Mantle Sepolia RPC URL
            private_key: EOA's private key
            contract_address: Attendance record contract address
        """
        self.rpc_url = rpc_url
        self.contract_address = contract_address
        
        # Web3 instance creation
        self.w3 = Web3(Web3.HTTPProvider(rpc_url))
        
        # PoA middleware addition
        self.w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
        
        # Account setting
        self.account: LocalAccount = Account.from_key(private_key)
        
        # Contract instance
        self._contract = None
        if contract_address:
            self._contract = self.w3.eth.contract(
                address=Web3.to_checksum_address(contract_address),
                abi=ATTENDANCE_CONTRACT_ABI
            )
            
        logger.info(
            "Mantle Client Initialized",
            rpc_url=rpc_url,
            address=self.account.address,
            chain_id=self.CHAIN_ID
        )
        
        # Variable to track the last used nonce
        self._last_used_nonce = -1
        
    @property
    def is_connected(self) -> bool:
        """Check if connected to the network"""
        return self.w3.is_connected()
        
    @property
    def address(self) -> str:
        """EOA address"""
        return self.account.address
        
    def get_balance(self) -> int:
        """Get MNT balance (in Wei)"""
        return self.w3.eth.get_balance(self.account.address)
        
    def get_balance_mnt(self) -> float:
        """Get MNT balance (in MNT)"""
        return self.w3.from_wei(self.get_balance(), "ether")
        
    def set_contract_address(self, address: str) -> None:
        """
        Set contract address
        
        Args:
            address: Contract address
        """
        self.contract_address = address
        self._contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(address),
            abi=ATTENDANCE_CONTRACT_ABI
        )
        logger.info("Contract address set", address=address)
        
    def _build_transaction(self, func: Any) -> dict:
        """
        Build transaction
        
        Args:
            func: Contract function
            
        Returns:
            Transaction data
        """
        # pending state (unconfirmed) transaction nonce
        rpc_nonce = self.w3.eth.get_transaction_count(self.account.address, 'pending')
        
        # RPC nonce and locally tracked nonce comparison, use the larger one
        # This prevents nonce duplication (nonce too low) due to RPC update delay
        nonce = max(rpc_nonce, self._last_used_nonce + 1)
        
        # Record the used nonce
        self._last_used_nonce = nonce
        
        # Get gas price
        gas_price = self.w3.eth.gas_price
        
        # Gas estimation
        try:
            estimated_gas = func.estimate_gas({
                "from": self.account.address,
                "nonce": nonce,
                "value": 0
            })
            # Add a safety margin (1.2x)
            gas_limit = int(estimated_gas * 1.2)
        except Exception as e:
            logger.warning("Gas estimation failed. Using default value.", error=str(e))
            gas_limit = 500000  # Increased fallback value

        tx = func.build_transaction({
            "chainId": self.CHAIN_ID,
            "from": self.account.address,
            "nonce": nonce,
            "gas": gas_limit,
            "gasPrice": gas_price
        })
        
        return tx
        
    def _sign_and_send(self, tx: dict) -> str:
        """
        Sign and send transaction
        
        Args:
            tx: Transaction data
            
        Returns:
            Transaction hash
        """
        signed_tx = self.account.sign_transaction(tx)
        tx_hash = self.w3.eth.send_raw_transaction(signed_tx.raw_transaction)
        return tx_hash.hex()
        
    def log_attendance(
        self,
        card_id: str,
        timestamp: int,
        is_clock_in: bool
    ) -> str:
        """
        Write attendance record to blockchain
        
        Args:
            card_id: IC Card ID
            timestamp: Unix Timestamp
            is_clock_in: True for Clock In, False for Clock Out
            
        Returns:
            Transaction hash
            
        Raises:
            ValueError: Contract address not set
        """
        if self._contract is None:
            raise ValueError("Contract address not set")
            
        # Retry logic (up to 5 times)
        max_retries = 5
        retry_delay = 1.0
        
        for attempt in range(max_retries):
            try:
                # Hash the card ID (privacy protection)
                card_id_hash = Web3.keccak(text=card_id)
                
                # Build transaction
                func = self._contract.functions.logAttendance(
                    card_id_hash,
                    timestamp,
                    is_clock_in
                )
                
                tx = self._build_transaction(func)
                
                # Sign and send transaction
                tx_hash = self._sign_and_send(tx)
                
                logger.info(
                    "Sent attendance record",
                    tx_hash=tx_hash,
                    is_clock_in=is_clock_in,
                    attempt=attempt + 1
                )
                
                return tx_hash
                
            except Exception as e:
                error_msg = str(e).lower()
                is_nonce_error = "nonce" in error_msg or "replacement transaction underpriced" in error_msg
                
                if is_nonce_error and attempt < max_retries - 1:
                    logger.warning(
                        "Transaction submission error (Nonce related). Retrying.",
                        attempt=attempt + 1,
                        error=str(e)
                    )
                    time.sleep(retry_delay)
                    continue
                
                # Retry failed or other error
                logger.error(
                    "Transaction submission failed",
                    card_id=card_id,
                    error=str(e)
                )
                raise
                
    def log_attendance_for(
        self,
        target_user: str,
        card_id: str,
        timestamp: int,
        is_clock_in: bool
    ) -> str:
        """
        Write attendance record for specific user (Proxy)
        
        Args:
            target_user: Target user wallet address
            card_id: IC Card ID
            timestamp: Unix Timestamp
            is_clock_in: True for Clock In
            
        Returns:
            Transaction hash
        """
        if self._contract is None:
            raise ValueError("Contract address not set")
            
        # Retry logic (up to 5 times)
        max_retries = 5
        retry_delay = 1.0
        
        for attempt in range(max_retries):
            try:
                # Hash the card ID (privacy protection)
                card_id_hash = Web3.keccak(text=card_id)
                
                # Build transaction (using logAttendanceFor)
                func = self._contract.functions.logAttendanceFor(
                    Web3.to_checksum_address(target_user),
                    card_id_hash,
                    timestamp,
                    is_clock_in
                )
                
                tx = self._build_transaction(func)
                
                # Sign and send transaction
                tx_hash = self._sign_and_send(tx)
                
                logger.info(
                    "Attendance record (proxy) sent",
                    tx_hash=tx_hash,
                    target_user=target_user,
                    attempt=attempt + 1
                )
                
                return tx_hash
                
            except Exception as e:
                # Retry logic (same logic as log_attendance)
                error_msg = str(e).lower()
                is_nonce_error = "nonce" in error_msg or "replacement transaction underpriced" in error_msg
                if is_nonce_error and attempt < max_retries - 1:
                    logger.warning("Retrying", attempt=attempt+1, error=str(e))
                    time.sleep(retry_delay)
                    continue
                
                logger.error(
                    "Proxy submission failed",
                    target_user=target_user,
                    error=str(e)
                )
                raise
                

    def wait_for_receipt(self, tx_hash: str, timeout: int = 120) -> dict:
        """
        Wait for transaction receipt
        
        Args:
            tx_hash: Transaction hash
            timeout: Timeout (seconds)
            
        Returns:
            Transaction receipt
        """
        receipt = self.w3.eth.wait_for_transaction_receipt(tx_hash, timeout=timeout)
        
        logger.info(
            "Transaction confirmed",
            tx_hash=tx_hash,
            status="success" if receipt["status"] == 1 else "failed",
            block_number=receipt["blockNumber"]
        )
        
        
        return dict(receipt)

    def get_points(self, address: str) -> int:
        """Get points balance"""
        if self._contract is None:
            return 0
        return self._contract.functions.points(Web3.to_checksum_address(address)).call()

    def get_all_users(self) -> list[str]:
        """Get list of all user addresses"""
        if self._contract is None:
            return []
            
        count = self._contract.functions.getUserCount().call()
        users = []
        for i in range(count):
            user = self._contract.functions.users(i).call()
            users.append(user)
        return users

    def reset_points(self, user_address: str) -> str:
        """Reset points for a specific user (admin only)"""
        if self._contract is None:
            raise ValueError("No contract")
            
        func = self._contract.functions.resetPoints(Web3.to_checksum_address(user_address))
        tx = self._build_transaction(func)
        return self._sign_and_send(tx)

    def send_mnt(self, to_address: str, amount_wei: int) -> str:
        """Send MNT"""
        tx = {
            "chainId": self.CHAIN_ID,
            "to": Web3.to_checksum_address(to_address),
            "value": amount_wei,
            "gas": 21000,
            "gasPrice": self.w3.eth.gas_price,
            "nonce": self.w3.eth.get_transaction_count(self.account.address, 'pending'),
        }
        return self._sign_and_send(tx)

    def send_erc20(self, token_address: str, to_address: str, amount: int) -> str:
        """
        Send ERC20 token
        
        Args:
            token_address: ERC20 token contract address
            to_address: Destination address
            amount: Amount to send (in Wei)"
            
        Returns:
            Transaction hash
        """
        # ERC20 contract instance creation
        token_contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(token_address),
            abi=ERC20_ABI
        )
        
        # transfer function call
        func = token_contract.functions.transfer(
            Web3.to_checksum_address(to_address),
            amount
        )
        
        tx = self._build_transaction(func)
        return self._sign_and_send(tx)

    def get_erc20_balance(self, token_address: str, owner_address: str) -> int:
        """
        Get ERC20 token balance
        
        Args:
            token_address: ERC20 token contract address
            owner_address: Address to check balance
            
        Returns:
            Balance (in Wei)
        """
        token_contract = self.w3.eth.contract(
            address=Web3.to_checksum_address(token_address),
            abi=ERC20_ABI
        )
        return token_contract.functions.balanceOf(Web3.to_checksum_address(owner_address)).call()

    def get_latest_record(self, user_address: str) -> dict | None:
        """
        Get latest attendance record for a user
        
        Args:
            user_address: User address
            
        Returns:
            Latest attendance record (None if none exists)
        """
        if self._contract is None:
            return None
            
        try:
            # Check record count
            count = self._contract.functions.getRecordCount(Web3.to_checksum_address(user_address)).call()
            if count == 0:
                return None
                
            # Call getLatestRecord
            # Returns: (cardIdHash, timestamp, isClockIn, status)
            result = self._contract.functions.getLatestRecord(Web3.to_checksum_address(user_address)).call()
            
            return {
                "cardIdHash": result[0].hex(),
                "timestamp": result[1],
                "isClockIn": result[2],
                "status": result[3]
            }
        except Exception as e:
            logger.warning("Failed to get latest record", error=str(e))
            return None
