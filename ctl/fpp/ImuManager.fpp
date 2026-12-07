# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component ImuManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $ConsecutiveFailures: U32 id 0x3
    telemetry $ImuReadingCount: U32 id 0x4
    telemetry $State: U32 id 0x0
    telemetry $rawB: SnapshotOpaque280 id 0x1
    telemetry $rawIMU: SnapshotOpaque504 id 0x2
    event $SMsignalInvalid() severity warning high id 0x4 format "Snapshot event"
    event $immuError() severity warning high id 0x1 format "Snapshot event"
    event $immuStTrans() severity activity low id 0x0 format "Snapshot event"
    event $preferredBaudrate($baudrate: U32) severity activity low id 0x3 format "{}"
    event $sampleRateError() severity warning low id 0x2 format "Snapshot event"
  }
  instance ImuManager: ImuManagerModel base id 0x20210000
}
