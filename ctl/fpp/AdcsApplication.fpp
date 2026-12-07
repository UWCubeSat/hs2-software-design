# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component AdcsApplicationModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $RESET() opcode 0x0
    telemetry $ADCS_ConsecutiveStaleTicks: U32 id 0x2
    telemetry $ADCS_Mode: U8 id 0x0
    telemetry $ADCS_MomentVector: SnapshotOpaque192 id 0x1
    event $ADCSAntennaPointint() severity activity high id 0x4 format "Snapshot event"
    event $ADCSAttitudeHold() severity activity high id 0x6 format "Snapshot event"
    event $ADCSDetumble() severity activity high id 0x2 format "Snapshot event"
    event $ADCSEarthLimbPointing() severity activity high id 0x5 format "Snapshot event"
    event $ADCSModeoff() severity activity high id 0x1 format "Snapshot event"
    event $ADCSSunPointting() severity activity high id 0x3 format "Snapshot event"
    event $AdcsHardwareStale($stale_ticks: U32) severity warning high id 0x7 format "{}"
    event $AdcsHardwareUnrecoverable($stale_ticks: U32) severity fatal id 0x8 format "{}"
    event $AdcsResetCommandRecieved() severity command id 0x0 format "Snapshot event"
  }
  instance AdcsApplication: AdcsApplicationModel base id 0x20200000 queue size 16
}
