# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component ComApplicationModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $SET_DOWNLINK_MODE($downlink_mode: U8) opcode 0x1
    telemetry $DownlinkQueueDepth: U32 id 0x2
    telemetry $LinkConnected: bool id 0x1
    telemetry $downlink_mode: U8 id 0x0
    event $commModeUpdate() severity activity high id 0x0 format "Snapshot event"
    event $pingReceived() severity activity low id 0x1 format "Snapshot event"
  }
  instance ComApplication: ComApplicationModel base id 0x20400000 queue size 16
}
