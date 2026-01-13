'use client';

import { useState } from 'react';
import { useReadContract } from 'wagmi';
import { useQueryClient } from '@tanstack/react-query';
import { formatUnits } from 'viem';
import { ERC20_ABI, CLOK_CORE_ABI } from '@/lib/contracts';

interface ExportPanelProps {
    musdAddress: string;
    paymasterAddress: string;
    systemWallet: string;
}

export function ExportPanel({ musdAddress, paymasterAddress, systemWallet }: ExportPanelProps) {
    const [amount, setAmount] = useState<string>('100');
    const [isExporting, setIsExporting] = useState(false);
    const [result, setResult] = useState<{ success: boolean; message: string } | null>(null);
    const queryClient = useQueryClient();

    // Get Paymaster mUSD Balance
    const { data: balance } = useReadContract({
        address: musdAddress as `0x${string}`,
        abi: ERC20_ABI,
        functionName: 'balanceOf',
        args: [paymasterAddress as `0x${string}`],
    });

    const formattedBalance = balance ? formatUnits(balance, 18) : '0';

    const handleExport = async () => {
        setIsExporting(true);
        setResult(null);

        try {
            const response = await fetch('/api/export-payroll', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ amount: parseFloat(amount) }),
            });

            const data = await response.json();

            if (response.ok) {
                setResult({
                    success: true,
                    message: `CSV exported successfully! System fee: ${data.systemFee} mUSD`,
                });

                // Invalidate queries to reflect point reset
                // Update Leaderboard and StatsCard
                queryClient.invalidateQueries();

                // Download CSV
                if (data.downloadUrl) {
                    window.open(data.downloadUrl, '_blank');
                }
            } else {
                setResult({ success: false, message: data.error || 'Export failed' });
            }
        } catch (error) {
            setResult({ success: false, message: 'Network error' });
        } finally {
            setIsExporting(false);
        }
    };

    return (
        <div className="bg-surface rounded-lg p-4 border border-border">
            <h2 className="text-lg font-semibold mb-4 text-accent">Payroll Export</h2>

            {/* mUSD Balance */}
            <div className="mb-4 p-3 bg-surface-hover rounded-md">
                <p className="text-sm text-gray-400">Paymaster mUSD Balance</p>
                <p className="text-2xl font-bold text-white">{parseFloat(formattedBalance).toLocaleString()} mUSD</p>
            </div>

            {/* System Fee Recipient (Read-only) */}
            <div className="mb-4 p-3 bg-surface-hover rounded-md">
                <p className="text-sm text-gray-400">System Fee Recipient (0.2%)</p>
                <p className="text-sm font-mono text-gray-300">{systemWallet}</p>
                <p className="text-xs text-gray-500 mt-1">Read-only</p>
            </div>

            {/* Distribution Amount Input */}
            <div className="mb-4">
                <label className="block text-sm text-gray-400 mb-1">Distribution Amount (mUSD)</label>
                <input
                    type="number"
                    value={amount}
                    onChange={(e) => setAmount(e.target.value)}
                    className="w-full p-2 bg-background border border-border rounded-md text-white"
                    placeholder="100"
                />
            </div>

            {/* Export Button */}
            <button
                onClick={handleExport}
                disabled={isExporting}
                className="w-full py-3 bg-accent hover:bg-accent/80 text-white font-semibold rounded-md disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            >
                {isExporting ? 'Exporting...' : 'Export Payroll CSV'}
            </button>

            {/* Result Display */}
            {result && (
                <div
                    className={`mt-4 p-3 rounded-md ${result.success ? 'bg-status-green/20 text-status-green' : 'bg-status-red/20 text-status-red'
                        }`}
                >
                    {result.message}
                </div>
            )}
        </div>
    );
}
