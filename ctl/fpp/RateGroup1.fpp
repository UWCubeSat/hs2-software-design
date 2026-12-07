# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component RateGroup1Model {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $RgCycleSlips: U32 id 0x0
    event $RateGroupCycleSlip($cycle: U32) severity warning high id 0x1 format "{}"
    event $RateGroupStarted() severity diagnostic id 0x0 format "Snapshot event"
  }
  instance RateGroup1: RateGroup1Model base id 0x21080000
}
