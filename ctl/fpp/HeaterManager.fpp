# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component HeaterManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $DutyCycleNs: U32 id 0x2
    telemetry $DutyPercent: F32 id 0x1
    telemetry $State: U32 id 0x0
    event $DutyClamped($requested: F32, $applied: F32) severity activity high id 0x1 format "{} {}"
    event $HeaterCmdDropped() severity warning low id 0x6 format "Snapshot event"
    event $PwmDisableFailed() severity warning high id 0x4 format "Snapshot event"
    event $PwmGeneralFailure() severity warning high id 0x3 format "Snapshot event"
    event $PwmWriteFailed() severity warning high id 0x2 format "Snapshot event"
    event $SMsignalInvalid() severity warning high id 0x5 format "Snapshot event"
    event $StateChanged() severity activity high id 0x0 format "Snapshot event"
  }
  instance HeaterManager: HeaterManagerModel base id 0x20520000
}
