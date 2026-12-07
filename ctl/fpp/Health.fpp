# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component HealthModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $HLTH_CHNG_PING($entry: string size 40, $warningValue: U32, $fatalValue: U32) opcode 0x2
    async command $HLTH_ENABLE($enable: U8) opcode 0x0
    async command $HLTH_PING_ENABLE($entry: string size 40, $enable: U8) opcode 0x1
    telemetry $PingLateWarnings: U32 id 0x0
  }
  instance Health: HealthModel base id 0x21040000 queue size 16
}
