# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component ThermalApplicationModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CLEAR_HEATER_OVERRIDE() opcode 0x1
    async command $SET_HEATER_OVERRIDE($dutyPercent: F32) opcode 0x0
    telemetry $DutyCycleNs: U32 id 0x0
    telemetry $Mode: U8 id 0x2
    telemetry $OverrideActive: bool id 0x3
    telemetry $OverrideRemainingS: U16 id 0x4
    telemetry $TempC: SnapshotOpaque48 id 0x1
    event $InsufficientValidSensors($valid_count: U8) severity warning high id 0x2 format "{}"
    event $OverrideCleared() severity activity high id 0x4 format "Snapshot event"
    event $OverrideEngaged($dutyPercent: F32) severity activity high id 0x3 format "{}"
    event $SensorInvalid($sensor: U32) severity warning high id 0x1 format "{}"
    event $StateChanged() severity activity high id 0x0 format "Snapshot event"
  }
  instance ThermalApplication: ThermalApplicationModel base id 0x20500000 queue size 16
}
