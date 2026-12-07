# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component EpsApplicationModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CHECK_BATTERY() opcode 0x1
    async command $DEPLOY_PANELS() opcode 0x0
    telemetry $CriticalBattery: bool id 0x2
    telemetry $PowerAvailable: bool id 0x1
    telemetry $StateOfChargePercent: U8 id 0x0
    event $CRITICAL_BATTERY() severity warning high id 0x1 format "Snapshot event"
    event $LOW_BATTERY() severity warning high id 0x0 format "Snapshot event"
    event $deployForwarded() severity activity high id 0x2 format "Snapshot event"
  }
  instance EpsApplication: EpsApplicationModel base id 0x20300000 queue size 16
}
