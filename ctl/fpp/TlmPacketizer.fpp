# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component TlmPacketizerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $SEND_PKT($packetId: U32) opcode 0x1
    async command $SET_LEVEL($level: U32) opcode 0x0
    telemetry $PacketsSent: U32 id 0x1
    telemetry $SendLevel: U32 id 0x0
    telemetry $UnknownChannelCount: U32 id 0x2
  }
  instance TlmPacketizer: TlmPacketizerModel base id 0x21030000 queue size 16
}
