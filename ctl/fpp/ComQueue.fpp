# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component ComQueueModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $BufferQueueDepth: U32 id 0x1
    telemetry $ComQueueDepth: U32 id 0x0
    event $QueueOverflow($queueType: U8, $index: U32) severity warning high id 0x0 format "{} {}"
  }
  instance ComQueue: ComQueueModel base id 0x210E0000
}
