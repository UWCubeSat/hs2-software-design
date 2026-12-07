# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component SdlsRouterModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $ProtectRequests: U32 id 0x0
    telemetry $RouteErrors: U32 id 0x2
    telemetry $UnprotectRequests: U32 id 0x1
  }
  instance SdlsRouter: SdlsRouterModel base id 0x21120000
}
