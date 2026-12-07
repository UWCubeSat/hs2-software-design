# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component CcsdsSdlsDeframerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $AuthenticationFailures: U32 id 0x1
    telemetry $FramesAuthenticated: U32 id 0x0
    telemetry $ReplayRejects: U32 id 0x2
    event $InvalidLength($transmitted: U16, $actual: U32) severity warning high id 0x0 format "{} {}"
  }
  instance CcsdsSdlsDeframer: CcsdsSdlsDeframerModel base id 0x21110000
}
