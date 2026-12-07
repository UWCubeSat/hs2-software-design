# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component MissionOperationsModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $HK_REQ() opcode 0x0
    async command $REBOOT_CDH() opcode 0x1
    async command $SET_TIME($seconds: U64) opcode 0x2
    async command $UPLOAD_PARAMETERS($fileName: string size 40) opcode 0x3
    telemetry $AcceptedCommandCount: U32 id 0x0
    telemetry $RejectedCommandCount: U32 id 0x1
    telemetry $SpacecraftTimeMicroseconds: U32 id 0x3
    telemetry $SpacecraftTimeSeconds: U64 id 0x2
  }
  instance MissionOperations: MissionOperationsModel base id 0x20110000 queue size 16
}
