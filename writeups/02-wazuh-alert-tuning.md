# Cutting Wazuh alert noise without losing coverage

**Date:** August 2026, updated December 2026
**Tools:** Wazuh, Sysmon, wazuh-logtest
**Rules:** [windows_noise_tuning.xml](../detections/wazuh/windows_noise_tuning.xml), [lab_noise_tuning.xml](../detections/wazuh/lab_noise_tuning.xml)

## The problem

Two Windows PCs produced 415 alerts at level 12 or higher in one week, and every one turned out to be harmless. Alert fatigue is real. At that volume a critical alert could get lost, and a high alert had stopped meaning anything.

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

## The encoded PowerShell

I never assume something is harmless, whether I ran it or another program did. Attackers encode PowerShell to hide what a command does, and malware can pretend to be a tool you trust. So I decoded both alerts before deciding anything. One was my own detection test, and the other was the Wazuh agent upgrading itself. I left that rule at full severity.

## The change

I lowered the severity of the harmless matches instead of turning the rules off. I still want to know it's happening, just not get an alert for it. At level 3 or 4 the event is still stored as a low alert, so I can search it during a hunt or an investigation. Turning a rule off would lose that record, along with any malicious variant of the same activity.

For rule 92213 I only lowered specific file paths, so any other executable dropped in Temp still raises a high alert.

Later tuning added two more kinds of rule:

- **Dropped (level 0):** printer and device re-enumeration, Windows Update staging, Universal Print sign-in errors, and Wazuh's own CIS benchmark checks. Level 0 stores no alert, so I use it only for events that are never useful, and I match each one as narrowly as the event allows.
- **Scanner and container noise (level 3):** my weekly vulnerability scanner trips the brute force and login rules, and Docker puts its virtual interfaces in promiscuous mode on every container start. Only the scanner's own address and Docker's `veth` interfaces are lowered. Physical interfaces still alert.

Before each restart I checked the rules with `wazuh-analysisd -t` and `wazuh-logtest`.

## What I gave up

- **PyInstaller DLLs:** attackers also package malware with PyInstaller. Its unpacked DLLs now log at level 3. Sysmon process events and other rules still apply.
- **Installer names:** a filename is easy to copy. Matching on the signer or hash would be stronger.
- **Rules 92058, 61634 and 61638:** these are lowered everywhere, not just for specific paths, so they are the broadest trade-off here.
- **The scanner:** a compromised scanner could brute force SSH without a high alert, and its hits no longer trigger the automatic firewall block.
- **Level 0 rules:** those events leave no alert at all, so a mistake in one of them would hide activity completely.

## What I do differently now

1. I decode or look up an alert before I change anything.
2. I match narrowly, on one file path, source address or interface, never the whole rule.
3. I lower first, and drop an alert to level 0 only when the event is never useful.
4. I back up the rules file, edit it with nano, and check it with `wazuh-analysisd -t` before a restart. A scripted find-and-replace once wiped my rules file, and I had to rebuild it.
5. I test afterward with a real trigger, like touching a honeypot, and I write down what each change gives up.
