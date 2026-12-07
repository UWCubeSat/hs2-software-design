# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  passive component DeployPanelsManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    telemetry $DeploymentAttemptCount: U32 id 0x0
    telemetry $DeploymentComplete: bool id 0x1
    event $deploymentComplete() severity activity high id 0x1 format "Snapshot event"
    event $deploymentInitiated() severity activity high id 0x0 format "Snapshot event"
    event $deploymentRetry() severity warning high id 0x2 format "Snapshot event"
  }
  instance DeployPanelsManager: DeployPanelsManagerModel base id 0x20330000
}
