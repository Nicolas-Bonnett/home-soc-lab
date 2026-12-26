# A honeypot on every VLAN

**Date:** December 2026
**Tools:** OpenCanary, Wazuh, Proxmox, OPNsense
**Rules:** [opencanary.xml](../detections/wazuh/opencanary.xml)

## Goal

Detect someone moving around inside the network. Nothing legitimate should contact a honeypot, so almost any connection deserves a look. That makes it a much quieter signal than general network alerts.

## Design

Each of the five segments has one small Linux container running OpenCanary, with fake FTP, SSH, Telnet, and HTTP services.

```
Intruder --> honeypot --> syslog --> Wazuh rule --> phone notification
```

- **Containment:** firewall rules let the honeypots send logs to Wazuh and block their other traffic between segments.
- **No real remote access:** SSH on the containers is disabled. I manage them from the hypervisor console.
- **Severity by behavior:** a connection is level 10. A login attempt is level 12.

I started with two Raspberry Pi 1 boards, then moved to containers. That made it practical to cover every segment and include the honeypots in nightly backups.

## Verification

I attempted a login against each honeypot and confirmed that the level 12 rule fired for all five.

## Problems and trade-offs

- **The watchdog triggered the honeypots.** An uptime check that opens a TCP connection looks like an intruder. I switched those checks to ping.
- **The vulnerability scanner also triggers them.** Its address is lowered to level 3, so a compromised scanner could probe the honeypots without a high-severity alert.
- **Shared hardware:** if the hypervisor goes down, every honeypot goes with it.
