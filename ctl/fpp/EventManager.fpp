# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component EventManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $SET_EVENT_FILTER($filterLevel: U8, $filterEnabled: bool) opcode 0x0
    async command $SET_ID_FILTER($ID: U32, $idFilterEnabled: bool) opcode 0x2
    telemetry $FilteredEventCount: U32 id 0x0
    event $ID_FILTER_ENABLED($ID: U32) severity activity high id 0x1 format "{}"
    event $ID_FILTER_LIST_FULL($ID: U32) severity warning low id 0x2 format "{}"
    event $ID_FILTER_NOT_FOUND($ID: U32) severity warning low id 0x4 format "{}"
    event $ID_FILTER_REMOVED($ID: U32) severity activity high id 0x3 format "{}"
    event $SEVERITY_FILTER_STATE($severity: U8, $enabled: bool) severity activity low id 0x0 format "{} {}"
  }
  instance EventManager: EventManagerModel base id 0x21020000 queue size 16
}
