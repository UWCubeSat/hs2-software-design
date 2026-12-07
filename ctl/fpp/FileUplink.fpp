# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component FileUplinkModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $FilesReceived: U32 id 0x0
    telemetry $PacketsReceived: U32 id 0x1
    telemetry $Warnings: U32 id 0x2
    event $BadChecksum($fileName: string size 40, $computed: U32, $read: U32) severity warning high id 0x0 format "{} {} {}"
    event $DecodeError($status: I32) severity warning high id 0x7 format "{}"
    event $FileReceived($fileName: string size 40) severity activity high id 0x1 format "{}"
    event $FileWriteError($fileName: string size 40) severity warning high id 0x2 format "{}"
    event $InvalidPacketReceived($packetType: U8) severity warning high id 0x8 format "{}"
    event $PacketDuplicate($packetIndex: U32) severity warning high id 0x5 format "{}"
    event $PacketOutOfBounds($packetIndex: U32, $fileName: string size 40) severity warning high id 0x3 format "{} {}"
    event $PacketOutOfOrder($packetIndex: U32, $lastPacketIndex: U32) severity warning high id 0x4 format "{} {}"
    event $UplinkCanceled() severity activity high id 0x6 format "Snapshot event"
  }
  instance FileUplink: FileUplinkModel base id 0x210C0000
}
