'use client';

import { getDefaultConfig } from '@rainbow-me/rainbowkit';
import { http } from 'wagmi';
import { defineChain } from 'viem';

// Mantle Sepolia Testnet定義
export const mantleSepolia = defineChain({
    id: 5003,
    name: 'Mantle Sepolia Testnet',
    nativeCurrency: {
        decimals: 18,
        name: 'MNT',
        symbol: 'MNT',
    },
    rpcUrls: {
        default: {
            http: [process.env.NEXT_PUBLIC_MANTLE_RPC_URL || 'https://rpc.sepolia.mantle.xyz'],
        },
    },
    blockExplorers: {
        default: { name: 'Mantle Explorer', url: 'https://explorer.sepolia.mantle.xyz' },
    },
    testnet: true,
});

// wagmi設定
export const config = getDefaultConfig({
    appName: 'CLOK Dashboard',
    projectId: process.env.NEXT_PUBLIC_WALLET_CONNECT_PROJECT_ID || 'demo-project-id',
    chains: [mantleSepolia],
    transports: {
        [mantleSepolia.id]: http(),
    },
    ssr: true,
});
