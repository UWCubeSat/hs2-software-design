# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component CmdSequencerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CS_CANCEL() opcode 0x2
    async command $CS_RUN($fileName: string size 240, $blockState: U8) opcode 0x0
    async command $CS_START() opcode 0x3
    async command $CS_VALIDATE($fileName: string size 240) opcode 0x1
    telemetry $CS_CancelCommands: U32 id 0x1
    telemetry $CS_CommandsExecuted: U32 id 0x3
    telemetry $CS_Errors: U32 id 0x2
    telemetry $CS_LoadCommands: U32 id 0x0
    telemetry $CS_SequencesCompleted: U32 id 0x4
  }
  instance CmdSequencer: CmdSequencerModel base id 0x21010000 queue size 16
}
