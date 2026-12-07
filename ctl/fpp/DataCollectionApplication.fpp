# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component DataCollectionApplicationModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $ABORT_EXPERIMENT() opcode 0x1
    async command $EXP_STATUS_REQ() opcode 0x2
    async command $QUEUE_EXPERIMENT($expId: U8, $imageTypeCode: U32, $cameraCode: U32) opcode 0x0
    async command $RUN_EXPERIMENT() opcode 0x3
    telemetry $ActiveExperimentId: U8 id 0x4
    telemetry $ExperimentsCompleted: U32 id 0x1
    telemetry $ExperimentsFailed: U32 id 0x2
    telemetry $LastImageId: U32 id 0x5
    telemetry $QueuedExperiments: U8 id 0x3
    telemetry $State: U32 id 0x0
    event $CameraCheckupFailed() severity warning high id 0x6 format "Snapshot event"
    event $CameraPowerOnFailed() severity warning high id 0x8 format "Snapshot event"
    event $ExperimentCompleted() severity activity high id 0x3 format "Snapshot event"
    event $ExperimentFailed() severity warning high id 0x4 format "Snapshot event"
    event $ExperimentQueued() severity activity low id 0x2 format "Snapshot event"
    event $ExperimentStarted() severity activity high id 0x1 format "Snapshot event"
    event $ExperimentsCsvWriteFailed() severity warning high id 0x9 format "Snapshot event"
    event $NoAvailableOrientation() severity warning high id 0x5 format "Snapshot event"
    event $SmStateChanged() severity activity low id 0x0 format "Snapshot event"
    event $StorageCheckFailed() severity warning high id 0x7 format "Snapshot event"
  }
  instance DataCollectionApplication: DataCollectionApplicationModel base id 0x20600000 queue size 16
}
