'use client';

import { useEffect, useState } from 'react';
import { useWatchContractEvent, usePublicClient } from 'wagmi';
import { formatUnits } from 'viem';
import { CLOK_CORE_ABI, OvertimeStatus, statusLabels, statusColors } from '@/lib/contracts';
import { mantleSepolia } from '@/lib/wagmi';

interface AttendanceEvent {
    user: string;
    timestamp: bigint;
    isClockIn: boolean;
    status: OvertimeStatus;
    blockNumber: bigint;
}

function shortenAddress(address: string): string {
    return `${address.slice(0, 6)}...${address.slice(-4)}`;
}

function formatTimestamp(timestamp: bigint): string {
    const date = new Date(Number(timestamp) * 1000);
    return date.toLocaleString('en-US', {
        timeZone: 'UTC',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        hour12: false,
    }) + ' (UTC)';
}

export function LiveFeed({ contractAddress }: { contractAddress: string }) {
    const [events, setEvents] = useState<AttendanceEvent[]>([]);

    useWatchContractEvent({
        address: contractAddress as `0x${string}`,
        abi: CLOK_CORE_ABI,
        eventName: 'AttendanceLogged',
        onLogs(logs) {
            const newEvents = logs.map((log) => ({
                user: log.args.user as string,
                timestamp: log.args.timestamp as bigint,
                isClockIn: log.args.isClockIn as boolean,
                status: log.args.status as OvertimeStatus,
                blockNumber: log.blockNumber,
            }));
            setEvents((prev) => [...newEvents, ...prev].slice(0, 10));
        },
    });

    return (
        <div className="bg-surface rounded-lg p-4 border border-border">
            <h2 className="text-lg font-semibold mb-4 text-accent">Live Attendance Feed</h2>
            <div className="space-y-2">
                {events.length === 0 ? (
                    <p className="text-gray-400 text-sm">Waiting for events...</p>
                ) : (
                    events.map((event, idx) => (
                        <div
                            key={`${event.user}-${event.blockNumber}-${idx}`}
                            className="flex items-center justify-between p-3 bg-surface-hover rounded-md"
                        >
                            <div className="flex items-center gap-3">
                                <span className="text-sm font-mono">{shortenAddress(event.user)}</span>
                                <span className="text-xs text-gray-400">
                                    {event.isClockIn ? 'clock in' : 'clock out'}
                                </span>
                            </div>
                            <div className="flex items-center gap-3">
                                <span className={`text-sm font-medium ${statusColors[event.status]}`}>
                                    {statusLabels[event.status]}
                                </span>
                                <span className="text-xs text-gray-500">{formatTimestamp(event.timestamp)}</span>
                            </div>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
