"""
CLOK - NFC Attendance System Settings Module
"""
from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path


class Settings(BaseSettings):
    """Application settings"""
    
    # Mantle Network settings
    mantle_rpc_url: str = Field(
        default="https://rpc.sepolia.mantle.xyz",
        description="Mantle Sepolia RPC URL"
    )
    mantle_private_key: str = Field(
        ...,
        description="Paymaster EOA's private key"
    )
    contract_address: str = Field(
        default="",
        description="Attendance record smart contract address"
    )
    chain_id: int = Field(
        default=5003,
        description="Mantle Sepolia Chain ID"
    )
    
    # NFC reader settings
    nfc_device_path: str = Field(
        default="usb",
        description="NFC reader device path"
    )
    nfc_read_timeout: float = Field(
        default=5.0,
        description="NFC reader timeout (seconds)"
    )
    
    # Attendance settings
    work_start_time: str = Field(
        default="09:00",
        description="Start time (HH:MM)"
    )
    attendance_margin_minutes: int = Field(
        default=60,
        description="Margin minutes before start time"
    )
    
    # Wallet and point settings
    wallet_generation_salt: str = Field(
        default="change_this_to_random_string",
        description="Wallet generation salt"
    )
    daily_points: int = Field(
        default=10,
        description="1 day points"
    )

    # Audio settings
    sound_dir: Path = Field(
        default=Path("/app/sounds"),
        description="Sound directory"
    )
    beep_sound_file: str = Field(
        default="beep_sound.mp3",
        description="Beep sound file name"
    )
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }


# Singleton instance
_settings: Settings | None = None


def get_settings() -> Settings:
    """Get settings instance"""
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
