# The IDS that was running but blind

**Date:** August 2026
**Tools:** Security Onion, Suricata, tcpdump
**Result:** Found and fixed a network sensor that reported healthy while inspecting nothing

## What I noticed

Suricata had raised no alerts. The status command showed every service as healthy. I sent a request from a test machine that should have triggered a well-known test signature, and no alert appeared.

## Investigation

I compared counters in Suricata's `stats.log` over several intervals:

| Counter | Reading | Meaning |
|---|---|---|
| `capture.kernel_packets` | 293,156 → 293,392 → 293,656 | Packets were reaching the host |
| `decoder.pkts` | 6,357 → 6,357 → 6,357 | Suricata was decoding none of them |
| `detect.alert` | 0 | Nothing was reaching detection |

Then I ruled out the other likely causes:

- **Port mirroring:** `tcpdump` on the capture interface showed traffic from several VLANs.
- **Configuration:** `HOME_NET` covered every segment, and no packet filter was set.
- **A crash:** the Suricata log had no errors.

## Likely cause

Earlier that day, the capture interface's MTU had been changed from 9000 to 1500 without restarting Suricata. The timing points to the capture threads getting stuck after that change. I did not reproduce the fault to prove it.

## Fix and verification

```bash
sudo so-suricata-restart
sudo grep "decoder.pkts" /opt/so/log/suricata/stats.log | tail -4
```

After the restart, `decoder.pkts` climbed on each reading: 1,220 → 1,465 → 1,725 → 1,989.

**What this didn't prove:** the test signature still didn't fire. It did not appear to be in the current ruleset, so I could confirm decoding but not a full path to an alert that night.

## What I took from it

1. A healthy process is not proof of a working sensor. Check that its counters are moving.
2. Restart and verify Suricata after any interface or MTU change.
3. Confirm that a test signature exists in the ruleset before relying on it.
