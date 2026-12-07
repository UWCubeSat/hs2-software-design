# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component SatStateMachineModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CHECKOUT_COMPLETE() opcode 0x2
    async command $RESET() opcode 0x3
    async command $SAFE_EXIT() opcode 0x1
    async command $SAFE_MODE() opcode 0x0
    async command $SET_MODE($mode: U32, $submode: U32) opcode 0x4
    telemetry $CheckoutComplete: bool id 0x2
    telemetry $DownlinkQueueDepth: U32 id 0x6
    telemetry $InSun: bool id 0x4
    telemetry $OverGroundStation: bool id 0x3
    telemetry $PowerSocPercent: U8 id 0x5
    telemetry $SatMode: U32 id 0x0
    telemetry $SatSubmode: U32 id 0x1
  }
  instance SatStateMachine: SatStateMachineModel base id 0x20100000 queue size 16
}
