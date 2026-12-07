# Documentation-only framework stubs; not flight software interfaces.
module Fw {
  port Cmd()
  port CmdReg()
  port CmdResponse()
  port Log()
  port LogText()
  port Time()
  port Tlm()
  module DpCfg { constant CONTAINER_USER_DATA_SIZE = 32; enum ProcType: U8 { NONE = 0 } }
  enum DpState: U8 { UNKNOWN = 0 }
}
dictionary type FwChanIdType = U32
dictionary type FwEventIdType = U32
dictionary type FwOpcodeType = U32
dictionary type FwSizeStoreType = U16
dictionary type FwTimeContextStoreType = U8
dictionary constant FW_SERIALIZE_TRUE_VALUE = 0xFF
dictionary constant FW_SERIALIZE_FALSE_VALUE = 0x00
constant FW_FIXED_LENGTH_STRING_SIZE = 256
type FwTimeBaseStoreType = U16
type FwTlmPacketizeIdType = U16
type FwDpIdType = U32
type FwDpPriorityType = U32
type FwPrmIdType = U32
type FwSizeType = U32
type FwIndexType = I32
type FwEnumStoreType = I32
type FwPacketDescriptorType = U16
type FwBufferSizeType = U32
module Hs2Ctl {
  array SnapshotOpaque192 = [24] U8
  array SnapshotOpaque256 = [32] U8
  array SnapshotOpaque280 = [35] U8
  array SnapshotOpaque48 = [6] U8
  array SnapshotOpaque504 = [63] U8
  array SnapshotOpaque88 = [11] U8
  array SnapshotOpaque96 = [12] U8
}
