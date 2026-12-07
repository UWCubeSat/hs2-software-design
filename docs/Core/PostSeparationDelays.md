# Post-Separation Variable Delays

CDH-22 / UNP12-96 requires the spacecraft to support variable delays after
separation from the launch vehicle before the start of RF transmission, active
deployable actuation, attitude maneuvers, and orbital maneuvers. The slide
identifies the final delay times as values to be provided by UNP before Phase C;
no numerical delay is assumed here. The four action classes have separately
configurable delay values, so each permission can become available at its own
deadline.

## Parameter and Action Paths

`Svc::PrmDb` stores the configured delay parameters and provides them to the
relevant applications through the F' parameter interfaces. Each application
coordinates the associated action with its hardware manager. On an action
request, the controlling path compares time elapsed since confirmed separation
against the applicable delay before enabling the physical output:

| Action | Application | Manager / output | Delay |
|---|---|---|---|
| Deployable actuation | `EPSApplication` | `DeployPanelsManager` / burn-wire GPIO | Deployable delay |
| RF transmission | `ComApplication` | `TmtcRadioManager` / radio TX | RF delay |
| Attitude maneuver | `AdcsApplication` | `MagnetorquerManager` / PWM and direction | Attitude-maneuver delay |
| Orbital maneuver | Orbit-control path, if applicable | Orbit actuator interface | Orbital-maneuver delay |

The slide shows the first three application/manager paths. The requirement also
covers orbital maneuvers; the applicable hardware and software path are to be
identified before such a maneuver is enabled. Checking the request in the
application does not remove the need for the final hardware-owning manager and
any independent hardware inhibit to enforce their assigned safety constraints.
The exact interfaces and ownership of each check must be verified in the flight
topology; the diagram specifies the required behavior, not proof that all
connections are implemented.

```mermaid
flowchart LR
  P["Svc.PrmDb<br/>RF, deployable, attitude and orbit delays"]
  SEP["Confirmed separation and elapsed time"]
  P --> EPS["EPSApplication"]
  P --> COM["ComApplication"]
  P --> ADCS["AdcsApplication"]
  P --> ORBIT["Orbit-control path<br/>if applicable"]
  SEP --> EPS
  SEP --> COM
  SEP --> ADCS
  SEP --> ORBIT
  EPS --> DEP["DeployPanelsManager<br/>burn-wire GPIO"]
  COM --> RADIO["TmtcRadioManager<br/>radio TX"]
  ADCS --> MTQ["MagnetorquerManager<br/>PWM and direction"]
  ORBIT --> ACT["Orbit actuator interface<br/>if applicable"]
```

## Timing, Inhibits, and Recovery

The reference time is separation, not simply processor startup or an unqualified
wall-clock reading. The flight design must establish how separation is detected,
how the time source is validated, how elapsed time is measured, and how the
interval is handled across reset or loss of time. Until the separation indication,
time, and delay configuration are trustworthy, the corresponding hazardous
output remains inhibited. A permitted elapsed interval releases only its own
action class; a mode transition, ground command, or autonomous request does not
bypass an active delay. Commands that disable an output should remain available.

The parameter values, allowed update rules, timer resolution, separation source,
and any independent electrical inhibits require Systems and launch-provider
confirmation. The delay check must not be shortened by missing or invalid
parameters. Telemetry or events should make the inhibit state and a blocked
request observable so ground can distinguish a deliberate delay from a device
fault.

## Verification

Exercise ground and autonomous requests before, at, and after each configured
deadline. Observe the actual radio, burn-wire, and actuator interfaces, not just
application state. Test missing or invalid parameters, separation evidence,
time source, communications between the application and manager, and reset
while a delay is running. Verify the orbital path when applicable and test any
independent hardware inhibits separately. Record final delay values and approved
acceptance criteria in the relevant test procedures and RVM.
