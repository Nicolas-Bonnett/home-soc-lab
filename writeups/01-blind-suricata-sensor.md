# The IDS that was running but blind

**Date:** August 2026
**Tools:** Security Onion, Suricata, tcpdump, Kali Linux
**Result:** Found and fixed a network sensor that looked healthy but wasn't reading any traffic

## What I noticed

Suricata had no alerts, but the Security Onion dashboard was green. I sent test traffic from Kali that should have triggered an alert, and nothing showed up.

## How I knew the sensor was broken

The decoded packet count wasn't going up, even though the captured packet count was. Traffic was arriving, and Suricata wasn't reading it.

| Counter | Three readings in a row | What it told me |
|---|---|---|
| `capture.kernel_packets` | 293,156 → 293,392 → 293,656 | Packets were arriving |
| `decoder.pkts` | 6,357 → 6,357 → 6,357 | Suricata wasn't reading them |
| `detect.alert` | 0 | No alerts were being raised |

## What I ruled out

- **The switch mirror:** `tcpdump` showed traffic from several VLANs reaching the sensor.
- **The network settings:** `HOME_NET` covered every segment, and no packet filter was set.
- **A crash:** the Suricata log had no errors.

## The likely cause

It was most likely my own change. Earlier that day I had lowered the MTU, the maximum packet size, on the capture interface from 9000 to 1500, and I hadn't restarted Suricata. The timing fits, but I didn't recreate the problem to prove it.

## The fix

I restarted Suricata and watched the decoded count:

```bash
sudo so-suricata-restart
sudo grep "decoder.pkts" /opt/so/log/suricata/stats.log | tail -4
```

It started climbing again: 1,220 → 1,465 → 1,725 → 1,989.

The Kali test still didn't raise an alert afterward. The rule it relies on didn't appear to be in the current ruleset, so that test wasn't strong evidence either way. The counters were what showed the problem and confirmed the fix.

## What I do differently now

1. I make a backup first so I can roll back.
2. I make the change.
3. I test it immediately, instead of assuming a green dashboard means it's working.
