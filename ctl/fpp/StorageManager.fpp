# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component StorageManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $DELETE_IMAGE($fileName: string size 40) opcode 0x0
    async command $DELETE_IMAGE_DIRECTORY($directory: string size 40) opcode 0x1
    async command $DELETE_LOG($fileName: string size 40) opcode 0x2
    async command $DOWNLINK_IMAGE($fileName: string size 40) opcode 0x3
    async command $DOWNLINK_LOG($fileName: string size 40) opcode 0x4
    async command $DOWNLINK_TELEMETRY($fileName: string size 40) opcode 0x5
    async command $LIST_IMAGES() opcode 0x6
    async command $LIST_LOGS() opcode 0x7
    telemetry $ActiveTransferBytesSent: U64 id 0x4
    telemetry $ActiveTransferId: U32 id 0x3
    telemetry $ImageCount: U32 id 0x1
    telemetry $LogCount: U32 id 0x2
    telemetry $StorageBytesFree: U64 id 0x0
  }
  instance StorageManager: StorageManagerModel base id 0x20130000 queue size 16
}
