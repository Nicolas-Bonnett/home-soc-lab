# Cutting Wazuh alert noise without losing coverage

**Date:** August 2026
**Tools:** Wazuh, Sysmon
**Rules:** [windows_noise_tuning.xml](../detections/wazuh/windows_noise_tuning.xml)

## The problem

Two Windows endpoints produced 415 alerts at level 12 or higher in one week. At that volume, a real alert would be easy to miss.

## Triage

I queried the Wazuh indexer for the week's high-severity alerts and grouped them by rule:

| Rule | Alerts | What it was |
|---|---|---|
| 92058 | 216 | Windows Application Compatibility Database activity |
| 92213 | 104 | Executables written to Temp, mostly unpacked by legitimate software |
| 61634 | 64 | Sysmon: `taskhost.exe` |
| 61638 | 21 | Sysmon: `dllhost.exe` |
| 204 | 7 | Agent event queue flooding |
| 92057 | 2 | Base64-encoded PowerShell |

Encoded PowerShell is a common attacker technique, so I decoded both of those before judging them. One was my own detection test, and the other was the Wazuh agent upgrading itself. I left that rule at full severity.

## The change

I lowered the severity of known-benign matches instead of disabling the original rules. The events are still logged and searchable. For rule 92213, the new rules match specific file paths, so other executables dropped in Temp still alert.

I tested the rules with `wazuh-logtest` before restarting the manager.

## What I gave up

- **PyInstaller DLLs:** attackers also package malware with PyInstaller. Its unpacked DLLs would now log at level 3. Sysmon process events and other rules still apply.
- **Installer names:** a filename is easy to copy. Matching on the signer or hash would be stronger.
- **Rules 92058, 61634, and 61638:** these are lowered everywhere, not just for specific paths, so they are the broadest trade-off here.

## What I took from it

1. Decode and identify an alert before suppressing it.
2. Lower severity before considering disabling a rule.
3. Write down the visibility each exception costs.
4. Back up the rules file first. A scripted find-and-replace later wiped mine, and I had to rebuild it.
