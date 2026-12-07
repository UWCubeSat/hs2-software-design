# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component FileDownlinkModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $Cancel() opcode 0x1
    async command $SendFile($sourceFileName: string size 100, $destFileName: string size 100) opcode 0x0
    async command $SendPartial($sourceFileName: string size 100, $destFileName: string size 100, $startOffset: U32, $length: U32) opcode 0x2
    telemetry $FilesSent: U32 id 0x0
    telemetry $PacketsSent: U32 id 0x1
    telemetry $Warnings: U32 id 0x2
    event $DownlinkCanceled($sourceFileName: string size 100, $destFileName: string size 100) severity activity high id 0x3 format "{} {}"
    event $FileOpenError($fileName: string size 100) severity warning high id 0x0 format "{}"
    event $FileReadError($fileName: string size 100, $status: I32) severity warning high id 0x1 format "{} {}"
    event $FileSent($sourceFileName: string size 100, $destFileName: string size 100) severity activity high id 0x2 format "{} {}"
    event $SendStarted($fileSize: U32, $sourceFileName: string size 100, $destFileName: string size 100) severity activity high id 0x4 format "{} {} {}"
  }
  instance FileDownlink: FileDownlinkModel base id 0x210B0000 queue size 16
}
