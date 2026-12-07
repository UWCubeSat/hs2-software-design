# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component VersionModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    guarded command $ENABLE($enable: U8) opcode 0x0
    guarded command $VERSION($versionType: U8) opcode 0x1
    telemetry $FrameworkVersion: string size 40 id 0x0
    telemetry $ProjectVersion: string size 40 id 0x1
  }
  instance Version: VersionModel base id 0x21050000
}
