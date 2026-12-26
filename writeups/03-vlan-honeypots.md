# A honeypot on every VLAN

**Date:** December 2026
**Tools:** OpenCanary, Wazuh, Proxmox, OPNsense, Home Assistant
**Rules:** [opencanary.xml](../detections/wazuh/opencanary.xml)

## Goal

I wanted to catch anyone moving around inside my network where they shouldn't be. Nothing legitimate has a reason to connect to a honeypot, so almost every alert from one is worth a look. Normal network alerts also fire on everyday traffic, which makes this a much cleaner signal. It catches anything scanning or poking around, whether that's a person or an infected device.

## Design

Each of my five network segments has one small Linux container running OpenCanary. It pretends to offer FTP, SSH, Telnet, and a web login.

```
Intruder --> honeypot --> syslog --> Wazuh rule --> phone notification
```

- **Any touch alerts:** a connection is level 12, and so is a login attempt. Level 12 alerts are sent to my phone.
- **No real way in:** real SSH is turned off on the containers. I manage them from the Proxmox console.
- **Contained:** firewall rules keep the honeypots from reaching other segments. When I tested from the honeypots on the guest, IoT, and gaming segments, the only service they could reach on my management or personal networks was the firewall's DNS.

I started with two Raspberry Pi 1 boards, then moved to containers. That made it practical to cover every segment and include the honeypots in nightly backups.

## How I tested it

On each of the five honeypots, I:

1. Tried to SSH in, to confirm there was no real way in.
2. Sent a TCP connection to it, and confirmed the alert reached my phone.

## Problems and trade-offs

- **The watchdog set them off.** My uptime watchdog's checks opened a TCP connection, which looks exactly like an intruder. I switched those checks to ping, which doesn't trip the honeypots.
- **So did the vulnerability scanner.** Its alerts on the honeypots are lowered to level 3, and its scans skip the honeypots. If the scanner itself were compromised, it could probe them without a high alert.
- **More phone alerts:** raising connections to level 12 means more notifications, which can lead to alert fatigue. I accept that because the honeypots stay quiet when nothing is wrong.
- **They can be spotted:** a careful attacker might recognize a fake service and avoid it, so this is one layer of detection, not the only one.
- **Shared hardware:** if the hypervisor goes down, every honeypot goes with it.

## What I took from it

1. A health check can look exactly like an attack, so monitoring has to be planned around the detection.
2. Test each sensor end to end, all the way to the alert on my phone, not just that the service is running.
