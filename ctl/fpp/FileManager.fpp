# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component FileManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CreateDirectory($dirName: string size 40) opcode 0x0
    async command $FileSize($fileName: string size 40) opcode 0x4
    async command $ListDirectory($dirName: string size 40) opcode 0x5
    async command $MoveFile($sourceFileName: string size 40, $destFileName: string size 40) opcode 0x1
    async command $RemoveDirectory($dirName: string size 40) opcode 0x2
    async command $RemoveFile($fileName: string size 40, $ignoreErrors: bool) opcode 0x3
    telemetry $CommandsExecuted: U32 id 0x0
    telemetry $Errors: U32 id 0x1
    event $CreateDirectorySucceeded($dirName: string size 40) severity activity high id 0x4 format "{}"
    event $DirectoryCreateError($dirName: string size 40, $status: U32) severity warning high id 0x0 format "{} {}"
    event $DirectoryRemoveError($dirName: string size 40, $status: U32) severity warning high id 0x1 format "{} {}"
    event $FileMoveError($sourceFileName: string size 40, $destFileName: string size 40, $status: U32) severity warning high id 0x2 format "{} {} {}"
    event $FileRemoveError($fileName: string size 40, $status: U32) severity warning high id 0x3 format "{} {}"
    event $FileSizeError($fileName: string size 40, $status: U32) severity warning high id 0x8 format "{} {}"
    event $FileSizeSucceeded($fileName: string size 40, $size: U32) severity activity high id 0x7 format "{} {}"
    event $ListDirectoryError($dirName: string size 40, $status: U32) severity warning high id 0xA format "{} {}"
    event $ListDirectorySucceeded($dirName: string size 40, $fileCount: U32) severity activity high id 0x9 format "{} {}"
    event $RemoveDirectorySucceeded($dirName: string size 40) severity activity high id 0x5 format "{}"
    event $RemoveFileSucceeded($fileName: string size 40) severity activity high id 0x6 format "{}"
  }
  instance FileManager: FileManagerModel base id 0x210D0000 queue size 16
}
