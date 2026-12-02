# CurrentSensorManager SDD

## 1. Overview

`CurrentSensorManager` is the Layer 2 hardware manager for the INA3221 triple-channel current/voltage monitor on the PDS (Power Distribution System) board. It owns all bus communication with the INA3221 (resetting, configuring, and reading the device), serves per-rail measurements to `EPSApplication` on demand through `railStateGet`, and emits them as telemetry on each rate group tick.

The INA3221 monitors three power rails (12 V, 5 V, 3.3 V), reporting bus voltage and current for each. `CurrentSensorManager` has no satellite mode awareness; it runs its startup and read loop unconditionally once initialized, driven entirely by the rate group tick. All bus access goes through the Layer 1 `LinuxI2cDriver`. `CurrentSensorManager` has no direct hardware knowledge beyond register addresses.

---

## 2. Requirements

| ID | Requirement | Verification |
|----|-------------|--------------|
| HS2-CSM-001 | CurrentSensorManager shall be the sole flight-software owner of the INA3221 over I2C. | Inspection |
| HS2-CSM-002 | CurrentSensorManager shall read the bus voltage and current of all three rails each rate group tick. | Inspection |
| HS2-CSM-003 | CurrentSensorManager shall return the most recent rail measurements to EPSApplication on railStateGet. | Inspection |
| HS2-CSM-004 | CurrentSensorManager shall emit telemetry channels for each rail's bus voltage and current. | Inspection |
| HS2-CSM-005 | CurrentSensorManager shall log a WARNING_HI event and transition to RESET on any I2C bus error. | Inspection |

---

## 3. Design

### 3.1 Component Type

Queued component with internal flat F' state machine (`Fw::Sm`).

### 3.2 Ports

| Port | Direction | Type | Purpose |
|------|-----------|------|---------|
| `schedIn` | Input | `Svc.Sched` | Rate group tick; drives the SM step |
| `busWrite` | Output | `Drv.I2c` | Write INA3221 registers (reset, configure) |
| `busWriteRead` | Output | `Drv.I2cWriteRead` | Write register pointer then read in one repeated-start transaction; channel reads |
| `railStateGet` | Input | Custom `guarded input` port returning railState struct | Per-rail bus voltage and current, cached by the RUN cycle |
| `cmdIn` | Input | `Fw.Cmd` | Register-access commands via CmdDispatcher |
| `cmdResponseOut` | Output | `Fw.CmdResponse` | Command completion status |
| `logOut` | Output | `Fw.Log` | Event logging (state transitions, I2C errors) |
| `tlmOut` | Output | `Fw.Tlm` | Telemetry (per-rail voltage and current) |

### 3.3 Commands

| Mnemonic | Args | Description |
|----------|------|-------------|
| `CURRENT_SENSOR_WRITE_REG16` | `regAddr: INA3221Reg`, `value: U16` | Write to a register |
| `CURRENT_SENSOR_SET_REG16` | `regAddr: INA3221Reg`, `mask: U16` | Read-modify-write: `reg \|= mask` |
| `CURRENT_SENSOR_CLEAR_REG16` | `regAddr: INA3221Reg`, `mask: U16` | Read-modify-write: `reg &= ~mask` |

`CurrentSensorManager` is not health-monitored. Bus-error recovery is handled autonomously by the self-healing SM.

### 3.4 Telemetry

| Channel | Type | Description |
|---------|------|-------------|
| `CH1_VOLTAGE` | `U32` | 12 V rail bus voltage (mV) |
| `CH1_CURRENT` | `F32` | 12 V rail current (mA) |
| `CH2_VOLTAGE` | `U32` | 5 V rail bus voltage (mV) |
| `CH2_CURRENT` | `F32` | 5 V rail current (mA) |
| `CH3_VOLTAGE` | `U32` | 3.3 V rail bus voltage (mV) |
| `CH3_CURRENT` | `F32` | 3.3 V rail current (mA) |

---

## 4. State Machine

`CurrentSensorManager` uses a flat four-state F' state machine following the hardware-manager pattern: `RESET → WAIT_RESET → CONFIGURE → RUN`. The INA3221 has no enable step, so the `ENABLE` state is omitted.

```
RESET
  entry: write the RST bit in the INA3221 CONFIGURATION register to restore register defaults
  on tick → WAIT_RESET

WAIT_RESET
  on tick: one-tick settling delay for the reset to complete
    if reset write OK → CONFIGURE
    if reset write error → log WARNING_HI → RESET

CONFIGURE
  on tick: write the CONFIGURATION register to set averaging mode and conversion times
    if write OK → RUN
    if write error → log WARNING_HI → RESET

RUN
  on tick: read the bus-voltage and shunt/current registers for all three channels
           assemble railState struct and cache it for railStateGet
           emit telemetry channels
           if any busWriteRead error → log WARNING_HI (throttled) → RESET
```

**Error self-healing:** any bus error from `WAIT_RESET`, `CONFIGURE`, or `RUN` emits a `WARNING_HI` event and re-enters `RESET`, retrying the full startup sequence on subsequent ticks.

**Error recovery:** any of `WAIT_RESET`, `CONFIGURE`, or `RUN` return directly to `RESET` on a bus error.

Reference: [`INA3221Manager` (FeatherCdh)](https://github.com/UWCubeSat), [FPP flat state machines](https://github.com/nasa/fpp/blob/main/docs/users-guide/Defining-State-Machines.adoc)

### 4.1 Sequence Diagram

One `rateGroup2` tick, showing the I2C traffic in each state-machine state, the dispatch of a queued ground command after the tick, and `EPSApplication` pulling the cached state on its own thread. Drawn from `FlightComputer/Components/CurrentSensorManager/` in HS2-CDH. The PNG in `images/` is rendered from this block with `mmdc` (`@mermaid-js/mermaid-cli`).

```mermaid
sequenceDiagram
    autonumber
    participant RG as rateGroup2<br/>«active» Svc.ActiveRateGroup (1 Hz)
    participant CD as cmdDisp<br/>«active» Svc.CommandDispatcher
    participant C as currentSensorManager<br/>«queued» Eps.CurrentSensorManager
    participant I2C as i2cDriver<br/>«passive» Drv.LinuxI2cDriver
    participant EV as eventLogger / tlmChan<br/>(CdhCore)
    participant EPS as epsApplication<br/>«active» Eps.EPSApplication

    opt ground command arrives between ticks
        CD-)C: cmdIn: CURRENT_SENSOR_SET_REG16(regAddr, mask)
        Note over C: async command, queued until the next schedIn
    end

    RG->>+C: schedIn(context)
    C->>C: stateMachine_sendSignal_tick()

    alt state RESET
        C-)EV: logOut: IcReset
        C->>+I2C: busWrite(0x43, [CONFIGURATION 0x00, 0x80 0x00])
        I2C-->>-C: I2cStatus (cached, checked next tick)
        Note over C: → WAIT_RESET
    else state WAIT_RESET
        Note over C: settling tick, no bus traffic<br/>CHECK_RESET: busOk → CONFIGURE, else BusError → RESET
    else state CONFIGURE
        C->>+I2C: busWrite(0x43, [CONFIGURATION 0x00, 0x71 0x27])
        I2C-->>-C: I2cStatus
        opt I2C_OK
            C-)EV: logOut: IcRunning
        end
        Note over C: CHECK_CONFIGURE: busOk → RUN, else BusError → RESET
    else state RUN
        loop CH1..CH3: BUS_VOLTAGE then SHUNT_VOLTAGE (6 reads)
            C->>+I2C: busWriteRead(0x43, [reg], read 2 bytes, MSB first)
            I2C-->>-C: I2cStatus + bytes
            Note over C: stops at the first non-OK status
        end
        alt all reads I2C_OK
            C->>C: mV = (raw >> 3) × 8, mA = (shunt/8) × 40 µV / Rshunt
            C->>C: lock(), m_railState = RailState(...), unLock()
            C-)EV: tlmOut: CH1/CH2/CH3_VOLTAGE, CH1/CH2/CH3_CURRENT
            Note over C: CHECK_RUN: busOk → RUN
        else bus error
            C-)EV: logOut: BusError(status) (WARNING_HI, throttled)
            Note over C: CHECK_RUN → RESET (self-heal)
        end
    end

    loop doDispatch() until queue empty (max DISPATCH_BUDGET = 20)
        Note over C: queued CURRENT_SENSOR_SET_REG16 runs here (read-modify-write)
        C->>+I2C: busWriteRead(0x43, [reg], read 2 bytes)
        I2C-->>-C: I2cStatus + current value
        C->>+I2C: busWrite(0x43, [reg, current | mask])
        I2C-->>-C: I2cStatus
        C-)EV: logOut: RegisterWritten (or RegisterWriteError)
        C-)CD: cmdResponseOut: OK (or EXECUTION_ERROR)
    end
    C-->>-RG: return

    Note over EPS,C: independently, on epsApplication's own 1 Hz tick (its thread)
    EPS->>+C: railStateGet() «guarded»
    C-->>-EPS: RailState (cached copy from the last RUN tick)
```

---

## 5. Notes

- Current is derived from the INA3221 shunt-voltage registers (40 µV/LSB) and the per-channel shunt resistance: `I_mA = Vshunt_uV / Rshunt_mOhm`, with CH1 = 25 mΩ (12 V), CH2 = 50 mΩ (5 V), CH3 = 36 mΩ (3.3 V).
- `CurrentSensorManager` is instantiated inside the EPS subtopology. Its `busWrite`/`busWriteRead` ports connect to a `LinuxI2cDriver` instance at the top-level topology; `EPSApplication` calls `railStateGet`.
- `CurrentSensorManager` is **excluded from health monitoring** (`Svc::Health`). Only `EPSApplication` is health-checked.
- The INA3221 is PDS-dependent hardware; it is present only in the flight/PDS configuration.
- In the current hardware, Pin A0 is tied to SCL, meaning that the device I2C address is 0b1000011
