# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component MpptManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $MPPT_CLEAR_REG16($regAddr: U8, $mask: U16) opcode 0x5
    async command $MPPT_CLEAR_REG8($regAddr: U8, $mask: U8) opcode 0x2
    async command $MPPT_SET_REG16($regAddr: U8, $mask: U16) opcode 0x4
    async command $MPPT_SET_REG8($regAddr: U8, $mask: U8) opcode 0x1
    async command $MPPT_WRITE_REG16($regAddr: U8, $value: U16) opcode 0x3
    async command $MPPT_WRITE_REG8($regAddr: U8, $value: U8) opcode 0x0
    telemetry $CHARGING_STATE: U32 id 0x4
    telemetry $IAC_RAW: U16 id 0x3
    telemetry $IBATT_RAW: U16 id 0x1
    telemetry $VAC_MV: U32 id 0x2
    telemetry $VBATT_MV: U32 id 0x0
    event $flagWarning($flags: U32) severity warning high id 0x1 format "{}"
    event $registerWritten($operation: U8, $register: U8, $value: U16) severity activity low id 0x0 format "{} {} {}"
    event $writeError($register: U8) severity warning high id 0x2 format "{}"
  }
  instance MpptManager: MpptManagerModel base id 0x20310000 queue size 16
}
