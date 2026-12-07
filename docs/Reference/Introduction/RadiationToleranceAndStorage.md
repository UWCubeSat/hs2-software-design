# Radiation and Storage Architecture

This section describes how HuskySat-2 stores flight-software state, mission data, and recovery images, and how the software will detect and recover from faults that could be caused by radiation or other single-event disturbances. The radiation environment and final hardware assurance analysis are not yet baselined, so the approach below describes the current design direction and the software controls that can be verified independently of the final dose and upset-rate analysis.

## Historical Architecture

The original flight-computer memory concept separated data by volatility, criticality, and recovery value. Volatile working data was placed in RAM, static configuration was assigned to EEPROM, mission-critical state was assigned to three redundant NOR flash devices connected over SPI, and bulk data was assigned to eMMC and an eUSB SSD. The BeagleBone Black's internal eMMC was also considered for the bootloader, Linux kernel, root file system, and a flight-software recovery image.

The three NOR devices were intended to provide redundancy for state and fault data: one device would be active at a time, while the software tracked device health, wear information, and the status of the stored software copy. A decision flow separated data that could be regenerated from data that needed to survive a reboot or be recovered after a fault. This architecture provided a clear place for duplicated mission state and recovery metadata, but it depended on interfaces and boot paths that were difficult to realize on the selected BeagleBone Black configuration.

```mermaid
flowchart TB
    subgraph OLD[Historical storage concept]
        RAM[RAM<br/>volatile working data]
        EEPROM[EEPROM<br/>static configuration]
        NOR[NOR Flash 0-3<br/>SPI redundant critical state]
        EMMC[eMMC<br/>bulk data]
        SSD[eUSB SSD<br/>bulk data and images]
        BBEMMC[BeagleBone eMMC<br/>boot and recovery image]
    end

    APP[Flight software and F' services] --> RAM
    APP --> EEPROM
    APP --> NOR
    APP --> EMMC
    APP --> SSD
    BOOT[Linux boot path] --> BBEMMC
```

The historical architecture is retained in this SDD as design rationale and as a record of the intended radiation and redundancy considerations. It is not the current flight configuration.

The original concept is documented in the archived [FlightComputerMemory design](https://github.com/UWCubeSat/hs2-software-design/blob/storage/docs/Core/FlightComputerMemory.md).

## Storage Architecture

The flight-storage baseline uses the SSD as the primary device and OS-image
target, with the microSD as the secondary boot device. The copy counts and
protection boundaries below follow the storage architecture. This supersedes
the earlier SDD assumption that microSD is the only normal boot medium. Exact
partition sizes, placement, and selection details remain to be determined.

- **SSD — primary storage and OS-image target:** writable telemetry, subsystem
  data, experiment data, and photographs occupy areas outside the indicated
  Reed–Solomon-protected system-image area. The baseline has two OS copies and
  four copies each of the flight software (FSW), LOST, and FOUND in the protected
  area. These are depicted copy counts, not an assertion that independent failure
  domains or a selection algorithm have been demonstrated.
- **microSD — secondary boot device:** it contains two protected OS image
  copies. The card is mechanically secured with epoxy and a structural latch.
  Whether it also stores mission-data backups, and the extent of its recovery
  capabilities, remain deployment decisions.

```mermaid
flowchart TB
  subgraph SSD["Primary SSD"]
    subgraph DATA["Mission data - no RS parity"]
      TLM["Telemetry"]
      SUB["Subsystem data"]
      SCI["Experiment data and photographs"]
    end
    subgraph PROT["RS-protected system images"]
      OS["OS images x2"]
      FSW["Flight software x4"]
      LOST["LOST x4"]
      FOUND["FOUND x4"]
    end
  end
  subgraph SD["Secondary microSD"]
    SDOS["Protected OS images x2"]
  end
```

The x2 and x4 labels in the source diagram denote redundancy; the software image
format, placement, parity allocation, and how a valid copy is chosen are TBR.
Normal writable data are not implied to be covered by dm-verity or by the
system-image Reed–Solomon parity. Data protection, backup frequency, partitions,
capacity margins, and image-retention policy must be specified separately.

## Boot and Image Recovery

The baseline separates early boot-image recovery from runtime read-only image
verification:

1. The processor ROM locates a supported boot source and loads the initial
   bootloader stage. U-Boot SPL loads full U-Boot into RAM. Which media the ROM
   can directly access, the placement of SPL/U-Boot, and SSD discovery are
   board-specific and must be demonstrated; an SSD OS-image target does not
   itself prove that ROM can boot directly from the SSD.
2. Full U-Boot selects an OS FIT image, targeting the SSD in the primary
   path, and checks the configured image integrity value. A modified `unecc`
   recovery operation uses Reed–Solomon redundancy
   if the image is damaged, followed by a fresh integrity check. The actual
   pre-kernel implementation, ECC format, parity placement, correction limits,
   and integration with U-Boot must be selected and verified. The cited
   Quarkslab `unecc` script is an ECC-data extraction reference, not a ready-made
   correction implementation for this system.
3. Only an image that passes the configured post-recovery verification is
   eligible to boot. If recovery fails, the design must try another approved
   copy or the secondary microSD boot path; failure policy, retry limits, and
   boot-order persistence are TBR. A hash or checksum detects corruption but
   does not establish authenticity by itself; signed FIT verification requires
   a separately configured trust chain.
4. After the Linux kernel starts, the read-only system-image path uses
   dm-verity to check blocks against a hash tree. The baseline configures its
   optional forward-error correction with suitable Reed–Solomon parity data;
   this can attempt to recover corrupted blocks and verifies
   the recovered result against the hash tree. On an unrecoverable or unverified
   block the system must not silently use the bad data. The failure response and
   trusted root-hash provisioning are TBR.
5. The deployment mounts the writable mission-data areas separately and starts
   FSW from a verified system image. The FSW, LOST, and FOUND binaries reside
   within the protected system-image area and must be included in the configured
   dm-verity mapping. Writable
   telemetry, images, logs, and subsystem data need their own integrity,
   retention, and recovery mechanisms.

**Early boot and FIT recovery:**

```mermaid
flowchart LR
  BOOT["ROM → SPL → U-Boot"] --> CHECK{"SSD FIT<br/>integrity check"}
  CHECK -->|"valid"| KERNEL["Boot Linux"]
  CHECK -->|"invalid"| ECC["unecc<br/>RS recovery"]
  ECC --> RECHECK{"Recheck"}
  RECHECK -->|"valid"| KERNEL
  RECHECK -->|"failed"| ALT["Other copy or<br/>secondary microSD"]
```

```mermaid
flowchart LR
  READ["Read system-image block"] --> HASH{"dm-verity<br/>hash check"}
  HASH -->|"valid"| USE["Use verified block"]
  HASH -->|"invalid"| FEC["Reed-Solomon<br/>FEC recovery"]
  FEC --> RECHECK{"Verify recovered<br/>block"}
  RECHECK -->|"valid"| USE
  RECHECK -->|"failed"| FAIL["Reject block and<br/>enter recovery"]
```

The baseline uses secondary microSD boot, U-Boot ECC recovery, and dm-verity
for the protected FSW and science system images. These paths must be demonstrated
on the selected hardware; configuration and behavior after unrecoverable
corruption remain to be defined. Verification must include injected image and parity damage,
failed verification after attempted correction, replica selection, missing SSD,
and a real power cycle. Checksums and redundant copies do not ensure correction
of arbitrary damage, and two files on the same device do not protect against loss
of that device.

## Storage Partitioning and Runtime Recovery

The writable SSD regions are intended for telemetry, subsystem data, captured
images, science results, logs, and staging files. File operations use the F'
file-management and file-downlink services; applications own mission-specific
capture, retention, and deletion decisions. Separate quotas or partitions should
prevent payload growth from consuming space needed for boot and recovery. Final
partition names, sizes, filesystem types, reserved margins, and whether selected
data are backed up to microSD remain TBR.

The recovery policy validates stored configuration and important data
using the integrity metadata specified for each data class. An invalid copy is
rejected or quarantined, and recovery from a known-good copy is controlled and
recorded. Writes should use a temporary or in-progress name until complete, so a
reset does not make a partial product appear valid. Runtime state that existed
only in RAM, including queued commands and incomplete processing buffers, is lost
on reset. The actual checks, backup cadence, failure telemetry, and operator
procedures require implementation and integrated verification.

## Runtime RAM Contents

RAM is volatile and is not treated as a persistent archive. During normal operation it contains the working state required by the F' deployment and the mission components, including:

- F' component instances, object state, parameter caches, state-machine state, and health-monitoring counters;
- active-component thread stacks, queues, synchronization objects, and scheduler state provided through the F' OSAL;
- `Fw::Buffer` instances and buffers used by command, event, telemetry, file, and CCSDS packet paths;
- pending commands, event records, telemetry values, packetizer work, and communications queues;
- sensor samples, cached hardware-manager state, algorithm intermediates, and control-loop data; and
- temporary image, DMA, compression, and science-processing buffers.

The exact allocation depends on the deployment configuration and image-processing workload. Any state that must survive a reboot is written to the microSD card or SSD through the applicable F' file or data-product path. A reset will discard in-flight commands, queued packets, unsaved sensor samples, and incomplete processing buffers; software will complete writes or mark incomplete products when practical so that they can be detected during recovery.

## Software-Level Radiation and Fault Mitigation

The spacecraft does not rely on the storage devices or RAM being radiation-hardened. The software-level approach is to detect corrupted or implausible state, preserve recoverable copies, and return the affected subsystem to a known state. Planned controls include:

- **Integrity checks:** persistent files and important data records use CRCs, with version or validity metadata where needed. A failed check causes the copy to be rejected rather than used as authoritative state.
- **Redundant copies:** the storage layout includes multiple protected system-image copies and a secondary microSD OS boot path. FSW placement on the microSD, cross-device data backups, and their recovery procedures remain to be established.
- **Atomic and recoverable file operations:** writes use temporary or otherwise clearly marked incomplete records until the final data is committed. Startup code and file services identify incomplete products and prevent them from being mistaken for valid images or state.
- **Input validation and state-machine recovery:** hardware managers validate register values and sensor ranges, use timeouts and retries for device transactions, and return to their reset or safe state after unrecoverable errors. Applications similarly reject invalid data before it reaches control or science algorithms.
- **Liveness monitoring and watchdog recovery:** `Svc::Health` detects missed component responses, while `WatchdogPinger` services the EPS hardware watchdog. Fatal conditions are reported through `Svc::EventManager` and `Svc::FatalHandler`; the application-manager interfaces can then apply the appropriate subsystem reset policy.
- **Safe operational behavior:** after a detected fault, the satellite discards the output, preserves fault context, and `Svc::FatalHandler` decides whether to reset hardware (if it is a more contained issue) or reset the system (if it is a larger issue such as flight software failing to run).

These mechanisms mitigate many software-visible effects of single-event upsets and corrupted storage, and we use both the microSD and SSD for redundancy purposes.

## Computational Load and Power Protection

Image processing, compression, encryption, and ADCS filtering can create CPU, memory, storage-I/O, and power demands on the BeagleBone Black. Representative payload processing, image compression, encryption, and ADCS-filtering workloads have been run successfully on the target-class computer without observed overload. The software will still treat these operations as nonessential work and will protect the timing of command handling, health monitoring, EPS monitoring, communications, and ADCS control.

The deployment will likely [TBR] migrate from Debian Linux to Buildroot Linux. Buildroot will provide a smaller and more lightweight operating-system image, reducing the storage required for the redundant OS and flight-software backups while reducing unnecessary runtime services. If measurements show that standard Linux scheduling does not provide sufficient timing predictability, the deployment will apply the PREEMPT-RT patch to improve scheduler behavior for the flight-software and payload workloads.

The primary operational mitigation will be scheduling separation. The spacecraft will not start a new experiment while it is in the `Downlink` mode. Payload capture and processing will therefore not be scheduled in the same operational interval as the communications workload that transmits stored products. The state machine and application mode interfaces will enforce this separation; the applications will also reject or defer a new experiment if a conflicting downlink or processing operation is already active. Long-running processing, compression, and encryption will run in active or queued execution contexts rather than in synchronous command or control handlers.

If runtime measurements show insufficient CPU time, memory, storage-I/O capacity, voltage margin, or thermal margin, the flight software will reduce the experiment rate: it will accept fewer `RUN_EXPERIMENT` opportunities, process one image or algorithm chain at a time, defer compression or encryption, or pause nonessential payload work until the next allowable window. Pending work will remain in a recoverable state where possible, and the application will emit an event describing the deferral or interruption. The payload rate will be the adjustable resource; health, EPS protection, command handling, communications, and safety-critical control schedules will retain priority.

Low-voltage, brownout, thermal, watchdog, or liveness indications will immediately take priority over payload work. `SatStateMachine` can move the spacecraft to a safe or charge-oriented mode, and the application will quiesce its own work in response to that mode change. `Svc::Health`, the EPS watchdog, telemetry, and event logs will provide evidence of the interruption and resulting recovery. Final execution-time, queue-depth, buffer, voltage, and thermal thresholds will be set from the power and data budgets and verified in GDS, subsystem, and integrated deployment tests with representative processing loads.

## Data Retention and Ground Operations

Continuous retention of every raw telemetry sample is not required. `Svc::TlmPacketizer` collects the configured telemetry channels for downlink, and between ground passes the flight software will use aggregates over approximately five-minute intervals rather than retaining every raw sample indefinitely. However, during a ground pass, we do also downlink real-time telemetry. The detailed volume and rates are described in the data budget.

`Svc::EventManager` packages F' events for downlink. Fatal events and other selected events are also written to an onboard log for ground review, with the log transferred through the file-downlink path. Logs will retain enough context to identify the component, fault class, and recovery action, subject to the final capacity and rollover policy.

Ground operations control the persistence and disposal of large products. Ground commands will be used to:

- request image downlink and select the images or files to transfer;
- delete images after successful downlink or when storage margins require reclamation; and
- schedule experiments, which determines when new images and associated science products are created.

The data budget defines the expected image volume, log retention, telemetry aggregation, downlink priority, and storage-margin calculations in more detail. This SDD defines the software ownership and recovery behavior.
