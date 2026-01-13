// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title CLOKCore
 * @notice Core contract to manage attendance records and token economy
 * @dev Intended for deployment on Mantle Sepolia testnet
 */
contract CLOKCore {
    
    /// @notice Contract owner
    address public owner;

    /// @notice Attendance record structure
    struct Record {
        bytes32 cardIdHash;    // Hash of Card ID (Privacy protection)
        uint256 timestamp;     // Unix timestamp (UTC)
        bool isClockIn;        // true: Clock In, false: Clock Out
        OvertimeStatus status; // Overtime status
    }

    /// @notice Overtime status
    enum OvertimeStatus { NONE, GREEN, YELLOW, RED }
    
    /// @notice Attendance records per address
    mapping(address => Record[]) public records;
    
    /// @notice List of all users
    address[] public users;

    /// @notice Flag for registered users
    mapping(address => bool) public isUserRecorded;

    /// @notice Total number of attendance records
    uint256 public totalRecords;

    /// @notice Points held by each user
    mapping(address => uint256) public points;

    /// @notice Last timestamp when points were granted
    mapping(address => uint256) public lastBonusTimestamp;

    /// @notice Last clock-in timestamp per user
    mapping(address => uint256) public lastClockInTime;

    /// @notice Daily points configuration
    uint256 public pointsGreen = 20;
    uint256 public pointsYellow = 10;
    uint256 public pointsRed = 2;

    /// @notice Work duration thresholds
    uint256 public workHoursGreen = 36000;  // 10 hours = 10 * 3600 seconds
    uint256 public workHoursYellow = 43200; // 12 hours = 12 * 3600 seconds
    
    /// @notice Flag to check daily limit (Demo mode: set to false)
    bool public checkDailyLimit = true;
    
    /// @notice Attendance logged event
    event AttendanceLogged(
        address indexed user,
        bytes32 cardIdHash,
        uint256 timestamp,
        bool isClockIn,
        OvertimeStatus status
    );

    /// @notice Points granted event
    event PointGranted(
        address indexed user,
        uint256 amount,
        uint256 totalPoints
    );
    
    /**
     * @notice Constructor
     */
    constructor() {
        owner = msg.sender;
    }

    /// @notice Modifier restricted to owner
    modifier onlyOwner() {
        require(msg.sender == owner, "Caller is not the owner");
        _;
    }

    /**
     * @notice Log attendance
     * @param cardIdHash Keccak256 hash of IC card ID
     * @param timestamp Unix timestamp of clock-in/out
     * @param isClockIn true: Clock In, false: Clock Out
     */
    function logAttendance(
        bytes32 cardIdHash,
        uint256 timestamp,
        bool isClockIn
    ) external {
        _logAttendance(msg.sender, cardIdHash, timestamp, isClockIn);
    }

    /**
     * @notice Log attendance for a specific user (Proxy logging)
     * @dev Used when the device (admin) records for a generated wallet address
     * @param user Target user address
     * @param cardIdHash Keccak256 hash of IC card ID
     * @param timestamp Unix timestamp of clock-in/out
     * @param isClockIn true: Clock In, false: Clock Out
     */
    function logAttendanceFor(
        address user,
        bytes32 cardIdHash,
        uint256 timestamp,
        bool isClockIn
    ) external onlyOwner {
        _logAttendance(user, cardIdHash, timestamp, isClockIn);
    }

    /**
     * @notice Internal attendance logging process
     */
    function _logAttendance(
        address user,
        bytes32 cardIdHash,
        uint256 timestamp,
        bool isClockIn
    ) internal {
        OvertimeStatus status = OvertimeStatus.NONE;
        uint256 pointsToGrant = 0;

        // Case: Clock In
        if (isClockIn) {
            lastClockInTime[user] = timestamp;
        } 
        // Case: Clock Out
        else {
            if (lastClockInTime[user] != 0) {
                uint256 duration = timestamp - lastClockInTime[user];
                
                // Do not grant points if duration is over 24 hours (anomaly)
                if (duration < 1 days) {
                    // Determine based on work duration
                    if (duration < workHoursGreen) {
                        status = OvertimeStatus.GREEN;
                        pointsToGrant = pointsGreen;
                    } else if (duration < workHoursYellow) {
                        status = OvertimeStatus.YELLOW;
                        pointsToGrant = pointsYellow;
                    } else {
                        status = OvertimeStatus.RED;
                        pointsToGrant = pointsRed;
                    }
                }
                
                // Reset clock-in time as clock-out is complete
                lastClockInTime[user] = 0;

                // Daily bonus limit check
                if (pointsToGrant > 0 && (!checkDailyLimit || timestamp >= lastBonusTimestamp[user] + 1 days)) {
                    points[user] += pointsToGrant;
                    lastBonusTimestamp[user] = timestamp;
                    emit PointGranted(user, pointsToGrant, points[user]);
                }
            }
        }

        records[user].push(Record({
            cardIdHash: cardIdHash,
            timestamp: timestamp,
            isClockIn: isClockIn,
            status: status
        }));
        
        totalRecords++;
        
        emit AttendanceLogged(user, cardIdHash, timestamp, isClockIn, status);

        // Add to list if new user
        if (!isUserRecorded[user]) {
            users.push(user);
            isUserRecorded[user] = true;
        }
    }
    
    /**
     * @notice Get attendance record count for a user
     * @param user User address
     * @return count Number of records
     */
    function getRecordCount(address user) external view returns (uint256 count) {
        return records[user].length;
    }
    
    /**
     * @notice Get specific attendance record for a user
     * @param user User address
     * @param index Record index
     * @return cardIdHash Card ID hash
     * @return timestamp Timestamp
     * @return isClockIn Clock In/Out flag
     * @return status Overtime status
     */
    function getRecord(
        address user,
        uint256 index
    ) external view returns (
        bytes32 cardIdHash,
        uint256 timestamp,
        bool isClockIn,
        OvertimeStatus status
    ) {
        require(index < records[user].length, "Index out of bounds");
        Record memory record = records[user][index];
        return (record.cardIdHash, record.timestamp, record.isClockIn, record.status);
    }
    
    /**
     * @notice Get latest attendance record for a user
     * @param user User address
     * @return cardIdHash Card ID hash
     * @return timestamp Timestamp
     * @return isClockIn Clock In/Out flag
     * @return status Overtime status
     */
    function getLatestRecord(
        address user
    ) external view returns (
        bytes32 cardIdHash,
        uint256 timestamp,
        bool isClockIn,
        OvertimeStatus status
    ) {
        require(records[user].length > 0, "No records found");
        Record memory record = records[user][records[user].length - 1];
        return (record.cardIdHash, record.timestamp, record.isClockIn, record.status);
    }

    /**
     * @notice Reset points (Admin only)
     * @dev Call after USD allocation calculation
     * @param user Target user
     */
    function resetPoints(address user) external onlyOwner {
        points[user] = 0;
    }

    /**
     * @notice Get total user count
     */
    function getUserCount() external view returns (uint256) {
        return users.length;
    }

    /**
     * @notice Set work duration thresholds (Admin only)
     * @param _green Seconds for Green threshold (less than this is Green)
     * @param _yellow Seconds for Yellow threshold (less than this is Yellow)
     */
    function setThresholds(uint256 _green, uint256 _yellow) external onlyOwner {
        require(_green < _yellow, "Green threshold must be less than Yellow");
        workHoursGreen = _green;
        workHoursYellow = _yellow;
    }

    /**
     * @notice Set points granted (Admin only)
     * @param _green Points for Green status
     * @param _yellow Points for Yellow status
     * @param _red Points for Red status
     */
    function setPoints(uint256 _green, uint256 _yellow, uint256 _red) external onlyOwner {
        pointsGreen = _green;
        pointsYellow = _yellow;
        pointsRed = _red;
    }

    /**
     * @notice Set daily limit check flag (Admin only)
     * @param _enabled true: Check daily limit, false: Disable limit
     */
    function setDailyLimitCheck(bool _enabled) external onlyOwner {
        checkDailyLimit = _enabled;
    }
}
