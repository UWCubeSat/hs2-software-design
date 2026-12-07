# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component MagnetorquerManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $MTQ_AppliedDutyCycles: SnapshotOpaque96 id 0x2
    telemetry $MTQ_ConsecutiveFailures: U32 id 0x1
    telemetry $MTQ_State: U8 id 0x0
    telemetry $StateTransitionCount: U32 id 0x3
    event $invalidDutycycleParam() severity warning high id 0x2 format "Snapshot event"
    event $magnetorquerCommandedDC($duty_cycle: F32) severity activity low id 0x1 format "{}"
    event $magnetorquerStTrans() severity activity low id 0x0 format "Snapshot event"
    event $noMagneticField() severity warning high id 0x3 format "Snapshot event"
  }
  instance MagnetorquerManager: MagnetorquerManagerModel base id 0x20230000
}
