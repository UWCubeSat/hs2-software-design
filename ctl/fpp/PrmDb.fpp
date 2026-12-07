# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component PrmDbModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $PRM_COMMIT_STAGED() opcode 0x2
    async command $PRM_LOAD_FILE($fileName: string size 40, $merge: U8) opcode 0x1
    async command $PRM_SAVE_FILE() opcode 0x0
    telemetry $ParameterLoadErrors: U32 id 0x0
    telemetry $ParametersLoaded: U32 id 0x1
  }
  instance PrmDb: PrmDbModel base id 0x21060000 queue size 16
}
