# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component SunSensorManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $SSM_CalibratedIntensities: SnapshotOpaque192 id 0x2
    telemetry $SSM_ConsecutiveFailures: U32 id 0x0
    telemetry $SSM_RawIntensities: SnapshotOpaque96 id 0x1
    telemetry $State: U8 id 0x5
    telemetry $SunSensorReadCtr: U32 id 0x3
    telemetry $SunVectorValid: bool id 0x4
    event $SSMReset() severity activity low id 0x2 format "Snapshot event"
    event $SSMRun() severity activity low id 0x4 format "Snapshot event"
    event $SSMWaitReset() severity activity low id 0x3 format "Snapshot event"
    event $SSM_SPI_ERROR() severity warning high id 0x1 format "Snapshot event"
    event $SSM_STATE_TRANSITION() severity activity low id 0x0 format "Snapshot event"
  }
  instance SunSensorManager: SunSensorManagerModel base id 0x20220000
}
