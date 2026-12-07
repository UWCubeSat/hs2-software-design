# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component DataProductsModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $BUILD_CATALOG() opcode 0x0
    async command $CLEAR_CATALOG() opcode 0x3
    async command $START_XMIT_CATALOG($wait: U8) opcode 0x1
    async command $STOP_XMIT_CATALOG() opcode 0x2
    telemetry $CatalogDps: U32 id 0x0
    telemetry $DpsSent: U32 id 0x1
    telemetry $NumBytes: U64 id 0x2
    telemetry $NumDataProducts: U32 id 0x3
    telemetry $NumFailedWrites: U32 id 0x4
  }
  instance DataProducts: DataProductsModel base id 0x210F0000 queue size 16
}
