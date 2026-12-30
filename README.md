# Home SOC Lab

A segmented home network with a self-hosted security operations stack. I use it to practice detection tuning, incident investigation, and infrastructure hardening on systems I own.

## Start here

|Write-up|What it shows|
|-|-|
|[The IDS that was running but blind](writeups/01-blind-suricata-sensor.md)|Troubleshooting a silent sensor failure from its counters|
|[Cutting Wazuh alert noise without losing coverage](writeups/02-wazuh-alert-tuning.md)|Alert triage, custom rules, and the trade-offs of suppression|
|[A honeypot on every VLAN](writeups/03-vlan-honeypots.md)|Low-noise detection of lateral movement|
|[Attacking my own network to find what my SIEM missed](writeups/04-attack-and-detect-drill.md)|Purple-team testing, closing detection gaps, end-to-end alert verification|

## The environment

|Function|Tool|
|-|-|
|Virtualization|Proxmox VE|
|Firewall, routing, VPN, DNS|OPNsense, WireGuard, Unbound|
|Endpoint monitoring and SIEM|Wazuh, Sysmon, auditd|
|Network monitoring|Security Onion (Suricata, Zeek)|
|Case management and enrichment|TheHive, Cortex|
|Endpoint forensics|Velociraptor|
|Vulnerability scanning|Greenbone|
|Deception|OpenCanary|

Five network segments separate management, personal, IoT, guest, and gaming devices. See [the architecture page](docs/architecture.md) for the diagram and design decisions.

## Repository layout

```
docs/        Architecture and design decisions
writeups/    Problems I investigated, how, and what I learned
detections/  Custom Wazuh rules
tools/       Check that blocks sensitive data from being committed
```

## About the data

Addresses, hostnames, and network names here are changed. A [pre-commit check](tools/check.py) blocks real addresses, keys, and other private details, and the same script runs in GitHub Actions.

I use AI assistants for some configuration, scripting, and drafting in this lab.

## Contact

Nicolas Bonnett. CompTIA Security+, Network+, A+. B.A.T. in Cybersecurity, Collin College.

[linkedin.com/in/nicolas-bonnett](https://www.linkedin.com/in/nicolas-bonnett)

