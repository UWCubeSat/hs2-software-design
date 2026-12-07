# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component SystemResourcesModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    guarded command $ENABLE($enable: U8) opcode 0x0
    telemetry $CPU: F32 id 0x3
    telemetry $MEMORY_TOTAL: U64 id 0x0
    telemetry $MEMORY_USED: U64 id 0x1
    telemetry $NON_VOLATILE_FREE: U64 id 0x2
  }
  instance SystemResources: SystemResourcesModel base id 0x21070000
}
