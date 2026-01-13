// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import "@openzeppelin/contracts/token/ERC20/ERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";

/**
 * @title MockMUSD
 * @notice Mock implementation of Mantle USD (mUSD) for testing purposes
 * @dev This is a simple ERC20 token that mimics mUSD behavior on testnet
 */
contract MockMUSD is ERC20, Ownable {
    
    /**
     * @notice Constructor that mints initial supply to deployer
     * @param initialSupply Initial amount of tokens to mint (in whole tokens, not wei)
     */
    constructor(uint256 initialSupply) ERC20("Mock Mantle USD", "mUSD") Ownable(msg.sender) {
        // Mint initial supply to the deployer (Paymaster wallet)
        _mint(msg.sender, initialSupply * 10**decimals());
    }
    
    /**
     * @notice Mint additional tokens (only owner)
     * @dev Useful for simulating "yield generation" in demos
     * @param to Address to receive minted tokens
     * @param amount Amount of tokens to mint (in whole tokens)
     */
    function mint(address to, uint256 amount) external onlyOwner {
        _mint(to, amount * 10**decimals());
    }
    
    /**
     * @notice Burn tokens from caller's balance
     * @param amount Amount of tokens to burn (in whole tokens)
     */
    function burn(uint256 amount) external {
        _burn(msg.sender, amount * 10**decimals());
    }
}
