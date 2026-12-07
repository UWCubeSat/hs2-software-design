# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component TemperatureSensorManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $SET_SENSOR_LOWER_THRESHOLD($sensor: U32, $temp: I8) opcode 0x0
    async command $SET_SENSOR_UPPER_THRESHOLD($sensor: U32, $temp: I8) opcode 0x1
    telemetry $State: U32 id 0x2
    telemetry $temperature: SnapshotOpaque48 id 0x1
    telemetry $ticksWaited: U32 id 0x0
    event $Cold($sensor: U32, $temp: I8) severity warning high id 0x3 format "{} {}"
    event $Nominal($sensor: U32, $temp: I8) severity activity high id 0x4 format "{} {}"
    event $Overheating($sensor: U32, $temp: I8) severity warning high id 0x2 format "{} {}"
    event $SMsignalInvalid() severity warning high id 0x5 format "Snapshot event"
    event $SPIError() severity warning high id 0x1 format "Snapshot event"
    event $SensorSkipChanged() severity activity low id 0x6 format "Snapshot event"
    event $StateChanged() severity activity high id 0x0 format "Snapshot event"
    event $cleared() severity activity low id 0x8 format "Snapshot event"
    event $configured() severity activity low id 0x7 format "Snapshot event"
  }
  instance TemperatureSensorManager: TemperatureSensorManagerModel base id 0x20510000 queue size 16
}
