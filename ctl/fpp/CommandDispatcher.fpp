# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component CommandDispatcherModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CMD_CLEAR_TRACKING() opcode 0x1
    async command $CMD_NO_OP() opcode 0x0
    telemetry $CommandErrors: U32 id 0x1
    telemetry $CommandsDispatched: U32 id 0x0
    telemetry $CommandsDropped: U32 id 0x2
  }
  instance CommandDispatcher: CommandDispatcherModel base id 0x21000000 queue size 16
}
