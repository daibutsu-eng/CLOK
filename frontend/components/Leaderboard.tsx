'use client';

import { useEffect, useState } from 'react';
import { useReadContract, useReadContracts, useWatchContractEvent } from 'wagmi';
import { CLOK_CORE_ABI } from '@/lib/contracts';

interface LeaderboardEntry {
    address: string;
    points: bigint;
}

function shortenAddress(address: string): string {
    return `${address.slice(0, 6)}...${address.slice(-4)}`;
}

export function Leaderboard({ contractAddress }: { contractAddress: string }) {
    const [entries, setEntries] = useState<LeaderboardEntry[]>([]);

    // Get User Count
    const { data: userCount, refetch: refetchUserCount } = useReadContract({
        address: contractAddress as `0x${string}`,
        abi: CLOK_CORE_ABI,
        functionName: 'getUserCount',
    });

    // Get all user addresses
    const userIndexes = userCount ? Array.from({ length: Number(userCount) }, (_, i) => i) : [];

    const { data: usersData, refetch: refetchUsers } = useReadContracts({
        contracts: userIndexes.map((i) => ({
            address: contractAddress as `0x${string}`,
            abi: CLOK_CORE_ABI,
            functionName: 'users',
            args: [BigInt(i)],
        })),
    });

    // Get all user points
    // Explicitly type 'd' to avoid implicit any
    const userAddresses = usersData?.map((d: any) => d.result as string).filter(Boolean) || [];

    const { data: pointsData, refetch: refetchPoints } = useReadContracts({
        contracts: userAddresses.map((addr: string) => ({
            address: contractAddress as `0x${string}`,
            abi: CLOK_CORE_ABI,
            functionName: 'points',
            args: [addr as `0x${string}`],
        })),
    });

    // Event Listeners
    useWatchContractEvent({
        address: contractAddress as `0x${string}`,
        abi: CLOK_CORE_ABI,
        eventName: 'AttendanceLogged',
        onLogs() {
            refetchUserCount();
            refetchUsers();
        },
    });

    useWatchContractEvent({
        address: contractAddress as `0x${string}`,
        abi: CLOK_CORE_ABI,
        eventName: 'PointGranted',
        onLogs() {
            refetchPoints();
        },
    });

    useEffect(() => {
        if (userAddresses.length > 0 && pointsData) {
            const leaderboard: LeaderboardEntry[] = userAddresses
                .map((addr: string, i: number) => ({
                    address: addr,
                    // Use optional chaining and fallback
                    points: (pointsData[i]?.result as bigint) || BigInt(0),
                }))
                .sort((a: LeaderboardEntry, b: LeaderboardEntry) => {
                    const pointsA = a.points;
                    const pointsB = b.points;
                    if (pointsB > pointsA) return 1;
                    if (pointsB < pointsA) return -1;
                    return 0;
                })
                .slice(0, 5);
            setEntries(leaderboard);
        }
    }, [userAddresses.length, pointsData]);

    return (
        <div className="bg-surface rounded-lg p-4 border border-border">
            <h2 className="text-lg font-semibold mb-4 text-accent-gold">Leaderboard</h2>
            <div className="space-y-2">
                {entries.length === 0 ? (
                    <p className="text-gray-400 text-sm">No users yet</p>
                ) : (
                    entries.map((entry: LeaderboardEntry, idx: number) => (
                        <div
                            key={entry.address}
                            className="flex items-center justify-between p-3 bg-surface-hover rounded-md"
                        >
                            <div className="flex items-center gap-3">
                                <span className="text-accent-gold font-bold">#{idx + 1}</span>
                                <span className="text-sm font-mono">{shortenAddress(entry.address)}</span>
                            </div>
                            <span className="text-sm font-medium">{entry.points.toString()} pts</span>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
