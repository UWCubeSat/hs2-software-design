# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component CurrentSensorManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CURRENT_SENSOR_CLEAR_REG16($regAddr: U8, $mask: U16) opcode 0x2
    async command $CURRENT_SENSOR_SET_REG16($regAddr: U8, $mask: U16) opcode 0x1
    async command $CURRENT_SENSOR_WRITE_REG16($regAddr: U8, $value: U16) opcode 0x0
    telemetry $CH1_CURRENT: F32 id 0x1
    telemetry $CH1_VOLTAGE: U32 id 0x0
    telemetry $CH2_CURRENT: F32 id 0x3
    telemetry $CH2_VOLTAGE: U32 id 0x2
    telemetry $CH3_CURRENT: F32 id 0x5
    telemetry $CH3_VOLTAGE: U32 id 0x4
    event $i2cError() severity warning high id 0x0 format "Snapshot event"
    event $stateRecovery() severity activity high id 0x1 format "Snapshot event"
  }
  instance CurrentSensorManager: CurrentSensorManagerModel base id 0x20320000 queue size 16
}
