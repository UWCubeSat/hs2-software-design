# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component StarTrackerManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CAPTURE_CALIBRATION_FRAME() opcode 0xF
    async command $ENABLE_PROTECTION($Wdt: bool, $current: U8) opcode 0x8
    async command $FORCE_RESET() opcode 0x0
    async command $REBOOT() opcode 0x7
    async command $UPLOAD_DISTORION_CONFIG($config_reference: string size 64) opcode 0x21
    telemetry $AttitudeTimestamp: SnapshotOpaque88 id 0x3
    telemetry $CalibratedAttitude: SnapshotOpaque256 id 0x1
    telemetry $ConsecutiveFailures: U32 id 0x4
    telemetry $IsTrustworthy: bool id 0x2
    telemetry $Mode: U8 id 0x5
    telemetry $ProtocolErrors: U32 id 0x6
    telemetry $SolutionValid: bool id 0x7
    telemetry $State: U32 id 0x0
    telemetry $TrackerTemperatureC: F32 id 0x8
    event $STBootTimeout() severity warning high id 0x2 format "Snapshot event"
    event $STCommError() severity warning high id 0x0 format "Snapshot event"
    event $STConfigTimeout() severity warning high id 0x3 format "Snapshot event"
    event $STConsecutiveErrorLimit() severity fatal id 0x1 format "Snapshot event"
  }
  instance StarTrackerManager: StarTrackerManagerModel base id 0x20240000 queue size 16
}
