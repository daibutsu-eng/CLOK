<p align="center">
  <img src="assets/clok_logo.png" width="200" />
</p>

<p align="center">
CLOK → Clock + Lock
</p>

# Project Overview

Verifiable WLB on Mantle.
Hash NFC attendance on-chain & reward work with mUSD yields.
A RealFi solution to end ghost hours with zero friction.

## Features

*   **NFC Touch Actions**: Simple "Touch to Clock In/Out". New cards are automatically registered.
*   **On-Chain Record**: Attendance data is recorded on the immutable Mantle Network blockchain.
*   **Smart Evaluation**: The contract automatically calculates work hours and evaluates performance (Green/Yellow/Red).
*   **Privacy First**: Card IDs are salted and hashed, mapped to dynamically generated wallet addresses.
*   **Token Incentive**: Points are granted based on evaluation, and mUSD (yield-bearing) is airdropped as payroll.
*   **Admin Dashboard**: A Next.js-based dashboard powered by Mantle Viem for real-time monitoring and payroll export.

## How it Works

1.  **Touch**: User taps NFC card.
2.  **Record**: Device validates history, automatically detects Clock In/Out state, and sends a transaction.
3.  **Evaluate**: Smart Contract (`CLOKCore`) calculates duration and evaluates health/balance.
    *   **Green**: < 10 hours (+20 pts) - Optimal Balance
    *   **Yellow**: 10-12 hours (+10 pts) - Warning
    *   **Red**: > 12 hours (+2 pts) - High Burnout Risk
4.  **Reward**: Admin executes "Export Payroll" from the dashboard to distribute mUSD based on accumulated points.

## Architecture
<p align="center">
  <img src="assets/Architecture.png" width="1000" />
</p>

## Hardware Requirements

*   Raspberry Pi 4
*   USB NFC Reader (Sony RC-P380)

## Setup

### 1. Environment Configuration

Copy `.env.example` to create `.env` and set the following variables:

```bash
cp .env.example .env
```

*   `MANTLE_PRIVATE_KEY`: Private Key for transaction submission (Admin)
*   `MANTLE_RPC_URL`: Mantle Network RPC URL
*   `CONTRACT_ADDRESS`: Deployed `CLOKCore` contract address
*   `WALLET_GENERATION_SALT`: Secret string for wallet generation (**Must be changed**)
*   `NEXT_PUBLIC_PAYMASTER_ADDRESS`: Paymaster address (usually same as Admin)
*   `NEXT_PUBLIC_MUSD_ADDRESS`: ERC20 Token address for rewards
*   `NEXT_PUBLIC_SYSTEM_WALLET`: Wallet address for system fees
*   `WALLET_CONNECT_PROJECT_ID`: (Optional) WalletConnect Cloud Project ID

### 2. Smart Contract Deployment

#### CLOKCore (Required)
Deploy `src/mantle/contracts/CLOKCore.sol` to Mantle Sepolia testnet and set the address in `.env`.

### 3. Application Startup

Use Docker Compose to start the Backend (Python/NFC) and Frontend (Next.js) on the Raspberry Pi.

```bash
docker compose up -d --build
```

*   **NFC Reader**: enters standby mode immediately. Check logs with `docker compose logs clok -f`.
*   **Dashboard**: Access `http://hostname:3000` in your browser.

## Operation Tools (Admin Dashboard)
<p align="center">
  <img src="assets/admin_dashboard.png" width="800" />
</p>
All operations and management are performed via the Web Dashboard.

### 1. Live Feed
Real-time display of employee Clock In/Out events in UTC.

### 2. Leaderboard
Top 5 employees ranked by accumulated points.

### 3. Payroll Export
Execute at the end of the month (or pay period).

1.  Check the "Export Payroll CSV" panel at the bottom right of the dashboard.
2.  **Total Amount (mUSD)**: Enter the total budget to distribute (e.g., 1000).
    *   This amount is distributed proportionally based on user points.
3.  **Run Export**: Click to start processing.
    *   Backend script runs to calculate allocation and deduct system fees (0.2%).
    *   **Points for all users are reset upon success.**
4.  **Download CSV**: Download the generated CSV file.
    *   Format: `nfc_id, usd_allocation`
    *   Import this CSV into your external payroll system for payment.

## Project Structure

```
clok/
├── docker-compose.yml
├── .env.example
├── src/                   # Python Backend & Scripts
│   ├── main.py            # Entry point / NFC Logic
│   ├── nfc_reader/        # Hardware Control
│   ├── wallet/            # Deterministic Wallet Gen
│   ├── mantle/            # Blockchain Client & Contracts
│   └── scripts/           # Admin Scripts (export_payroll.py)
├── frontend/              # Next.js Dashboard
│   ├── app/               # Pages & API Routes
│   ├── components/        # UI Components
│   └── lib/               # Web3 Logic
└── data/                  # Persistent Data (nfc_ids.txt)
```

## Technologies used
* Solidity, Mantle Network
* Python
* Next.js, TypeScript, Wagmi, Mantle Viem
* Docker, Docker Compose
* Raspberry Pi, NFC Reader (Sony RC-P380)
* ERC20 (mUSD)
* Tailwind CSS, PostCSS, pnpm

## Hardware Compliance (Note):
The hardware used in this demo (Raspberry Pi & NFC Reader) is compliant with local radio laws (e.g., Giteki in Japan / FCC / CE). For commercial deployment, CLOK-compatible devices will ensure full hardware certification in each region.

## License
This software is released under the MIT License, see LICENSE.txt.
