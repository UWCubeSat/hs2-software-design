# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {
  queued component ScheduleManagerModel {
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
    async command $CANCEL_FLIGHT_SCHEDULE() opcode 0x0
    async command $UPLOAD_FLIGHT_SCHEDULE($fileName: string size 40) opcode 0x1
    telemetry $ActiveScheduleId: U32 id 0x0
    telemetry $ScheduleEntriesExecuted: U32 id 0x1
    telemetry $ScheduleEntriesRemaining: U32 id 0x2
  }
  instance ScheduleManager: ScheduleManagerModel base id 0x20120000 queue size 16
}
