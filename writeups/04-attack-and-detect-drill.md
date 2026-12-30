# Attacking my own network to find what my SIEM missed

**Date:** December 2026
**Tools:** Kali Linux, nmap, Wazuh, Suricata (Security Onion and OPNsense), wazuh-logtest, Home Assistant
**Rules:** [attack_paging.xml](../detections/wazuh/attack_paging.xml), [suricata_scan_paging.xml](../detections/wazuh/suricata_scan_paging.xml)

## Goal

My dashboards looked healthy, but a quiet dashboard only means nothing was reported. I wanted to know whether an attacker already inside my network would reach my phone. So I ran two common first moves from a Kali VM on the management network and checked each one end to end, from the attack to the notification.

## Round 1: what happened

| Attack | What saw it | Phone alert? |
|---|---|---|
| nmap SYN scan of a management server | Suricata on Security Onion logged it. None of it reached Wazuh. | No |
| Eight SSH logins with made-up usernames | Wazuh logged each failure at level 5 | No |

The scan also showed something I didn't expect: an open web port on that server. An unused notification helper container was published on every interface. Docker writes its own firewall rules, so the host firewall didn't block that port.

So I had three problems: network detections stopped at Security Onion, SSH guessing stayed below my alert threshold, and an unused service was reachable.

## Fixes

**1. Page on SSH brute force.** A new rule raises Wazuh's built-in brute force rule (5712) to level 12, which reaches my phone. It excludes my vulnerability scanner, which trips that rule every week. I deliberately left the Kali VM in scope so future drills test the paging. My first version listed two addresses in a single negated source match. `wazuh-analysisd -t` rejected it before any restart, so I kept only the scanner's address. I tested the rule with `wazuh-logtest`, using one sample from an unknown host and one from the scanner.

**2. Remove the exposure.** I stopped the unused container and turned off its restart policy, and I left its data in place in case I need it again. A 1,000-port re-scan from Kali now finds only SSH.

**3. Get Suricata's scan alerts into Wazuh.** The Wazuh agent on Security Onion now reads Suricata's event log. A `restrict` filter passes only `"event_type":"alert"` lines, so flow, DNS, and TLS records stay on Security Onion and can't flood the SIEM. OPNsense's Suricata alerts were already arriving through rule 86601, so the new rule covers both sensors:

- Any `ET SCAN` or `GPL SCAN` alert from an internal address is level 12. (Round 3 below changes this to one page per scan.)
- Scans from my vulnerability scanner don't page. They stay at the stock level 3.
- Internet scanners hitting the WAN stay at level 3. They never stop, and paging on them would train me to ignore the phone.

## The bug that cost me an hour

My first scan rule never fired. Next to it I had added a catch-all rule, a bare child of 86601, meant to keep every other Suricata alert quiet. In testing, the catch-all won every match, including the scans. It would also have hidden every OPNsense IDS alert I already relied on. I found this by testing the scan rule on its own, where it fired at once. I removed the catch-all entirely.

Before going live, I replayed a week of stored alerts through the new logic. Three would have matched, and all three came from the vulnerability scanner, so the rule would have produced zero false pages.

## Round 2: the same attack

The same scan from Kali raised 10 level-12 alerts within a minute, covering SSH, VNC, MSSQL, MySQL, Oracle, and PostgreSQL scan signatures. Seven notifications reached my phone.

Detection worked, but ten pages for one scan is how alert fatigue starts.

## Round 3: one page per scan

I split the rule in two:

- A **level 10 parent** stores every internal scan alert.
- A **level 12 child** pages, then `ignore="300"` mutes it for five minutes.

My first version put the two rules side by side. The live test paged once, which was right, but the repeats landed at level 3 under the stock rule instead of my level 10 rule. A muted Wazuh rule falls back to its parent, not to the rule next to it. `wazuh-logtest` didn't show this because it doesn't apply the `ignore` timer, so only a live run caught it. After I made the paging rule a child, the same scan produced **one** notification, with the other seven alerts stored at level 10.

I also moved the scanner exclusion into the parent's address match, using a regex lookahead. As a separate child rule, a scheduled scan could have started the five-minute quiet window and hidden a real scan that came right after it.

## What I gave up, and what's still open

- **One quiet window for everything.** The five-minute mute covers the whole rule, not each scanning host. A second scanner starting inside that window is stored at level 10 but doesn't page.
- **Why round 2 showed 7 notifications for 10 alerts.** Nothing was lost. My Home Assistant automation folds repeats of the same alert from the same machine into one notification with a count. Three signatures had fired twice, so 10 alerts became 7 notifications.
- **Signature-based.** A slow or fragmented scan may stay under Suricata's thresholds. The honeypots on every VLAN are the backstop for that.
- **The scanner is trusted.** Its scans and SSH failures never page. If it were compromised, it could probe without a high alert.
- **SSH paging, live re-run.** Twelve invalid-user logins from Kali fired the brute force rule at level 12. The same drill also tripped an unrelated guardrail rule with a misleading description, which is next on my list.

## What I took from it

1. A quiet SIEM isn't proof of coverage. Attack it and follow the alert all the way to the phone.
2. Test a rule against samples that should *not* fire as well as ones that should.
3. A broad sibling rule can shadow a narrow one, so test new rules alone first.
4. `wazuh-logtest` doesn't model timers like `ignore`, so rate-limiting rules need a live test.
5. Keep config backups out of Wazuh's shared agent folder. The manager pushes every file in that folder to every agent.
6. Check what a container publishes. Docker's port rules bypass the host firewall.
