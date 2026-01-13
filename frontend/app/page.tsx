'use client';

import { ConnectButton } from '@rainbow-me/rainbowkit';
import Image from 'next/image';
import { useAccount } from 'wagmi';
import { LiveFeed } from '@/components/LiveFeed';
import { Leaderboard } from '@/components/Leaderboard';
import { ExportPanel } from '@/components/ExportPanel';
import { StatsCard } from '@/components/StatsCard';

// Get from Environment Variables
const CONTRACT_ADDRESS = process.env.NEXT_PUBLIC_CONTRACT_ADDRESS || '';
const MUSD_ADDRESS = process.env.NEXT_PUBLIC_MUSD_ADDRESS || '';
const PAYMASTER_ADDRESS = process.env.NEXT_PUBLIC_PAYMASTER_ADDRESS || '';
const SYSTEM_WALLET = process.env.NEXT_PUBLIC_SYSTEM_WALLET || '';

export default function Dashboard() {
    const { isConnected } = useAccount();

    return (
        <div className="min-h-screen bg-background">
            {/* Header */}
            <header className="border-b border-border">
                <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
                    <div className="flex items-center gap-3">
                        <Image
                            src="/logo.png"
                            alt="CLOK Logo"
                            width={164}
                            height={40}
                            className="h-8 w-auto object-contain"
                            priority
                        />
                        <span className="text-sm text-gray-400">Admin Dashboard</span>
                    </div>
                    <ConnectButton />
                </div>
            </header>

            {/* Main Content */}
            <main className="max-w-7xl mx-auto px-4 py-6">
                {!isConnected ? (
                    <div className="flex flex-col items-center justify-center h-[60vh]">
                        <p className="text-gray-400 mb-4">Connect your wallet to access the dashboard</p>
                        <ConnectButton />
                    </div>
                ) : (
                    <div className="space-y-6">
                        {/* Stats */}
                        <StatsCard
                            contractAddress={CONTRACT_ADDRESS}
                        />

                        {/* Main Grid */}
                        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                            {/* Live Feed - 2 columns */}
                            <div className="lg:col-span-2">
                                <LiveFeed contractAddress={CONTRACT_ADDRESS} />
                            </div>

                            {/* Right Sidebar */}
                            <div className="space-y-6">
                                <Leaderboard contractAddress={CONTRACT_ADDRESS} />
                                <ExportPanel
                                    musdAddress={MUSD_ADDRESS}
                                    paymasterAddress={PAYMASTER_ADDRESS}
                                    systemWallet={SYSTEM_WALLET}
                                />
                            </div>
                        </div>
                    </div>
                )}
            </main>

            {/* Footer */}
            <footer className="border-t border-border mt-auto">
                <div className="max-w-7xl mx-auto px-4 py-4">
                    <p className="text-sm text-gray-500 text-center">
                        CLOK - NFC Attendance System on Mantle Network
                    </p>
                </div>
            </footer>
        </div>
    );
}
