# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component FoundCameraManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $CameraTemperatureC: F32 id 0x5
    telemetry $CapturesCompleted: U16 id 0x1
    telemetry $LastCaptureStatus: U32 id 0x0
    telemetry $LastHealthCheckStatus: U32 id 0x2
    telemetry $LastImageBytes: U32 id 0x3
    telemetry $State: U32 id 0x4
    event $CaptureCompleted() severity activity high id 0x1 format "Snapshot event"
    event $CaptureFailed() severity warning high id 0x2 format "Snapshot event"
    event $CaptureStarted() severity activity high id 0x0 format "Snapshot event"
    event $GpioTriggerError() severity warning high id 0x3 format "Snapshot event"
    event $ImageWriteError() severity warning high id 0x5 format "Snapshot event"
    event $XiApiError() severity warning high id 0x4 format "Snapshot event"
  }
  instance FoundCameraManager: FoundCameraManagerModel base id 0x20620000
}
