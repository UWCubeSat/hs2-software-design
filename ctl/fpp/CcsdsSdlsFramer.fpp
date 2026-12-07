# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component CcsdsSdlsFramerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $SET_ACTIVE_SA($securityAssociation: U16) opcode 0x0
    telemetry $ActiveSecurityAssociation: U16 id 0x0
    telemetry $EncryptionFailures: U32 id 0x3
    telemetry $FramesEncrypted: U32 id 0x2
    telemetry $SecurityAssociationState: U8 id 0x1
  }
  instance CcsdsSdlsFramer: CcsdsSdlsFramerModel base id 0x21100000 queue size 16
}
