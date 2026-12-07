# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component ScienceApplicationModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CLEAR_ALGORITHM($index: U8) opcode 0x2
    async command $CLEAR_SCIENCE_TOPOLOGY() opcode 0x3
    async command $SET_ALGORITHM($index: U8, $algorithm: U32) opcode 0x0
    async command $SET_ALGORITHM_PRESET($index: U8, $preset: U32) opcode 0x1
    telemetry $ExperimentsCompleted: U32 id 0x0
    telemetry $ImagesFailed: U32 id 0x2
    telemetry $ImagesProcessed: U32 id 0x1
    telemetry $Mode: U8 id 0x3
    event $AlgorithmCleared($index: U8) severity activity high id 0x5 format "{}"
    event $AlgorithmIndexInvalid($index: U8) severity warning high id 0x7 format "{}"
    event $AlgorithmSet($index: U8) severity activity high id 0x4 format "{}"
    event $ExperimentCompleted() severity activity high id 0x8 format "Snapshot event"
    event $ImageProcessed() severity activity high id 0x1 format "Snapshot event"
    event $MalformedExperimentLine() severity warning high id 0xA format "Snapshot event"
    event $MarkProcessedFailed() severity warning high id 0x3 format "Snapshot event"
    event $NoExperimentReady() severity activity low id 0x9 format "Snapshot event"
    event $NoMatchingInputCombination($index: U8) severity warning high id 0xB format "{}"
    event $ProcessingFailed() severity warning high id 0x2 format "Snapshot event"
    event $StateChanged() severity activity low id 0x0 format "Snapshot event"
    event $TopologyCleared() severity activity high id 0x6 format "Snapshot event"
  }
  instance ScienceApplication: ScienceApplicationModel base id 0x20640000 queue size 16
}
