// CLOKCore Contract ABI
export const CLOK_CORE_ABI = [
    {
        inputs: [{ internalType: "address", name: "user", type: "address" }],
        name: "points",
        outputs: [{ internalType: "uint256", name: "", type: "uint256" }],
        stateMutability: "view",
        type: "function",
    },
    {
        inputs: [],
        name: "getUserCount",
        outputs: [{ internalType: "uint256", name: "", type: "uint256" }],
        stateMutability: "view",
        type: "function",
    },
    {
        inputs: [{ internalType: "uint256", name: "", type: "uint256" }],
        name: "users",
        outputs: [{ internalType: "address", name: "", type: "address" }],
        stateMutability: "view",
        type: "function",
    },
    {
        anonymous: false,
        inputs: [
            { indexed: true, internalType: "address", name: "user", type: "address" },
            { indexed: false, internalType: "bytes32", name: "cardIdHash", type: "bytes32" },
            { indexed: false, internalType: "uint256", name: "timestamp", type: "uint256" },
            { indexed: false, internalType: "bool", name: "isClockIn", type: "bool" },
            { indexed: false, internalType: "enum CLOKCore.OvertimeStatus", name: "status", type: "uint8" },
        ],
        name: "AttendanceLogged",
        type: "event",
    },
    {
        anonymous: false,
        inputs: [
            { indexed: true, internalType: "address", name: "user", type: "address" },
            { indexed: false, internalType: "uint256", name: "amount", type: "uint256" },
            { indexed: false, internalType: "uint256", name: "totalPoints", type: "uint256" },
        ],
        name: "PointGranted",
        type: "event",
    },
] as const;

// ERC20 ABI (balanceOf only)
export const ERC20_ABI = [
    {
        inputs: [{ internalType: "address", name: "account", type: "address" }],
        name: "balanceOf",
        outputs: [{ internalType: "uint256", name: "", type: "uint256" }],
        stateMutability: "view",
        type: "function",
    },
] as const;

// Status Enum
export enum OvertimeStatus {
    NONE = 0,
    GREEN = 1,
    YELLOW = 2,
    RED = 3,
}

export const statusLabels: Record<OvertimeStatus, string> = {
    [OvertimeStatus.NONE]: "",
    [OvertimeStatus.GREEN]: "Under 10h",
    [OvertimeStatus.YELLOW]: "10-12h",
    [OvertimeStatus.RED]: "Over 12h",
};

export const statusColors: Record<OvertimeStatus, string> = {
    [OvertimeStatus.NONE]: "text-gray-400",
    [OvertimeStatus.GREEN]: "text-status-green",
    [OvertimeStatus.YELLOW]: "text-status-yellow",
    [OvertimeStatus.RED]: "text-status-red",
};
