#!/usr/bin/env python3
"""Create a standalone FPP model from the recovered CTL snapshot.

This is a one-time import, not a flight deployment. Type and event-format
placeholders are described in the generated files and the CTL README.
"""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re


QUALIFIED = re.compile(r'\[(?:[^\[\]]*; )?(Hs2Ctl\.([A-Za-z_][A-Za-z_0-9]*)\.([A-Za-z_][A-Za-z_0-9]*))\]$')
VALUE = re.compile(r'0x[0-9a-fA-F]+\s*/\s*(\d+)')
SEVERITY = {'WARNING_HI': 'warning high', 'WARNING_LO': 'warning low',
            'ACTIVITY_HI': 'activity high', 'ACTIVITY_LO': 'activity low',
            'DIAGNOSTIC': 'diagnostic', 'FATAL': 'fatal', 'COMMAND': 'command'}


def analyze(group, item):
    match = QUALIFIED.search(item['description'])
    if not match:
        raise ValueError(f"Missing FPP name: {item['title']}")
    key = {'commands': 'OPCODE', 'telemetry': None, 'events': 'EVENT_ID'}[group]
    text = next(row[1] for row in item['rows'] if row[0] == key) if key else item['rows'][-1][1]
    value = VALUE.search(text)
    if not value:
        raise ValueError(f"Missing numeric ID: {item['title']}")
    delimiter = {'commands': 'OPCODE', 'telemetry': 'TIMESTAMP', 'events': 'TIMESTAMP'}[group]
    index = next(i for i, row in enumerate(item['rows']) if row[0] == delimiter)
    return match.group(1), match.group(2), match.group(3), int(value.group(1)), item['rows'][index + 1:]


def fpp_type(row, columns):
    fields = dict(zip(columns, row))
    kind, bits = fields['Data Type'], int(fields['Bit Size'])
    if kind == 'UINT': return f'U{bits}'
    if kind == 'INT': return f'I{bits}'
    if kind == 'FLOAT': return f'F{bits}'
    if kind == 'BOOL': return 'bool'
    if kind == 'STRING':
        return f'string size {bits // 8 - 2}'
    if kind == 'ENUM': return f'U{bits}'  # HTML does not reveal enum definitions or signedness.
    if kind in ('STRUCT', 'ARRAY'):
        if bits % 8: raise ValueError(f'Unsupported composite width: {bits}')
        return f'SnapshotOpaque{bits}'
    raise ValueError(f'Unsupported displayed type: {kind} ({bits})')


def reconstruct(snapshot, root):
    root.mkdir(parents=True, exist_ok=True)
    if list(root.glob('*.fpp')):
        raise ValueError(f'{root} already contains FPP files')
    records = defaultdict(list)
    for group in ('commands', 'telemetry', 'events'):
        for item in snapshot['groups'][group]:
            qname, component, name, ident, fields = analyze(group, item)
            records[component].append((group, item, qname, name, ident, fields))
    opaque = sorted({fpp_type(row, item['columns'])
                     for entries in records.values() for group, item, _, _, _, fields in entries
                     for row in fields if dict(zip(item['columns'], row))['Data Type'] in ('STRUCT', 'ARRAY')})
    framework = '''# Documentation-only framework stubs; not flight software interfaces.\nmodule Fw {\n  port Cmd()\n  port CmdReg()\n  port CmdResponse()\n  port Log()\n  port LogText()\n  port Time()\n  port Tlm()\n  module DpCfg { constant CONTAINER_USER_DATA_SIZE = 32; enum ProcType: U8 { NONE = 0 } }\n  enum DpState: U8 { UNKNOWN = 0 }\n}\ndictionary type FwChanIdType = U32\ndictionary type FwEventIdType = U32\ndictionary type FwOpcodeType = U32\ndictionary type FwSizeStoreType = U16\ndictionary type FwTimeContextStoreType = U8\ndictionary constant FW_SERIALIZE_TRUE_VALUE = 0xFF\ndictionary constant FW_SERIALIZE_FALSE_VALUE = 0x00\nconstant FW_FIXED_LENGTH_STRING_SIZE = 256\ntype FwTimeBaseStoreType = U16\ntype FwTlmPacketizeIdType = U16\ntype FwDpIdType = U32\ntype FwDpPriorityType = U32\ntype FwPrmIdType = U32\ntype FwSizeType = U32\ntype FwIndexType = I32\ntype FwEnumStoreType = I32\ntype FwPacketDescriptorType = U16\ntype FwBufferSizeType = U32\nmodule Hs2Ctl {\n'''
    for name in opaque:
        bits=int(name.removeprefix('SnapshotOpaque'))
        framework += f'  array {name} = [{bits // 8}] U8\n'
    framework += '}\n'
    (root / 'Framework.fpp').write_text(framework, encoding='utf-8')
    instances=[]
    for component, entries in sorted(records.items()):
        base = min(item[4] for item in entries) & 0xFFFF0000
        has_async = any(group == 'commands' and '[async command;' in item['description']
                        for group, item, *_ in entries)
        component_kind = 'queued' if has_async else 'passive'
        queue_size = ' queue size 16' if has_async else ''
        text = f'''# Reconstructed from the supplied CDR handbook; not verified flight FPP.
# ENUM types use integer placeholders; composite telemetry uses opaque bytes.
module Hs2Ctl {{
  {component_kind} component {component}Model {{
    command recv port cmdRecv
    command reg port cmdReg
    command resp port cmdResp
    event port eventOut
    text event port textEventOut
    time get port timeGet
    telemetry port tlmOut
'''
        for group, item, qname, name, ident, fields in entries:
            if ident < base or ident - base > 0xFFFF:
                raise ValueError(f'Unexpected component ID range: {qname}')
            if group in ('commands', 'events'):
                args=', '.join('$'+r[0]+': '+fpp_type(r,item['columns']) for r in fields)
                if group == 'commands':
                    kind = item['description'].rsplit('[',1)[1].split(' command;',1)[0]
                    line=f'{kind} command ${name}({args}) opcode 0x{ident-base:X}'
                else:
                    sev=item['description'].rsplit('[',1)[1].split(';',1)[0]
                    fmt=' '.join('{}' for _ in fields) or 'Snapshot event'
                    line=f'event ${name}({args}) severity {SEVERITY[sev]} id 0x{ident-base:X} format "{fmt}"'
            else:
                if len(fields)!=1:raise ValueError(f'Unexpected telemetry fields: {qname}')
                line=f'telemetry ${name}: {fpp_type(fields[0],item["columns"])} id 0x{ident-base:X}'
            text += f'    {line}\n'
        text += f'  }}\n  instance {component}: {component}Model base id 0x{base:X}{queue_size}\n}}\n'
        (root / f'{component}.fpp').write_text(text,encoding='utf-8')
        instances.append(component)
    topology='module Hs2Ctl {\n  deployment topology CTL {\n'+''.join(f'    instance {x}\n' for x in instances)+'  }\n}\n'
    (root / 'Topology.fpp').write_text(topology,encoding='utf-8')
    print(f'Reconstructed {len(instances)} components from the CTL.')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('snapshot',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    reconstruct(json.loads(args.snapshot.read_text(encoding='utf-8')),args.output)


if __name__ == '__main__':
    main()
