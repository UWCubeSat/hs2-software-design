# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component GnssManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $FixValid: bool id 0x6
    telemetry $GnssDateTime: SnapshotOpaque96 id 0x0
    telemetry $GnssFixClassification: SnapshotOpaque256 id 0x4
    telemetry $GnssHealth: SnapshotOpaque192 id 0x3
    telemetry $GnssPosition: SnapshotOpaque192 id 0x1
    telemetry $GnssVelocity: SnapshotOpaque192 id 0x2
    telemetry $SatellitesUsed: U8 id 0x7
    telemetry $State: U8 id 0x5
    event $GnssBannerRecognized() severity activity low id 0x1 format "Snapshot event"
    event $GnssBannerTimeout() severity warning high id 0x2 format "Snapshot event"
    event $GnssChecksumFail() severity warning low id 0x3 format "Snapshot event"
    event $GnssForcedReset() severity warning high id 0x7 format "Snapshot event"
    event $GnssLineOverflow() severity warning low id 0x5 format "Snapshot event"
    event $GnssUartError() severity warning high id 0x6 format "Snapshot event"
    event $GnssUnparseableLine() severity warning low id 0x4 format "Snapshot event"
    event $SmStateUpdate() severity activity low id 0x0 format "Snapshot event"
  }
  instance GnssManager: GnssManagerModel base id 0x20630000
}
