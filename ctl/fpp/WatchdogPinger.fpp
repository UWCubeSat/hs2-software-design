# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component WatchdogPingerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $HeartbeatCount: U32 id 0x0
    telemetry $LastHeartbeatOk: bool id 0x1
  }
  instance WatchdogPinger: WatchdogPingerModel base id 0x20340000
}
