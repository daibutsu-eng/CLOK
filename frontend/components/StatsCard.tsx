'use client';

import { useReadContract, useWatchContractEvent } from 'wagmi';
import { CLOK_CORE_ABI } from '@/lib/contracts';



export function StatsCard({ contractAddress }: { contractAddress: string }) {
    // Get User Count
    const { data: userCount, refetch: refetchUserCount } = useReadContract({
        address: contractAddress as `0x${string}`,
        abi: CLOK_CORE_ABI,
        functionName: 'getUserCount',
    });

    // Event Listener (New User Registration)
    useWatchContractEvent({
        address: contractAddress as `0x${string}`,
        abi: CLOK_CORE_ABI,
        eventName: 'AttendanceLogged',
        onLogs() {
            refetchUserCount();
        },
    });

    return (
        <div className="grid grid-cols-1 gap-4">
            <div className="bg-surface rounded-lg p-4 border border-border">
                <p className="text-sm text-gray-400">Total Users</p>
                <p className="text-3xl font-bold text-white">{userCount?.toString() || '0'}</p>
            </div>
        </div>
    );
}
