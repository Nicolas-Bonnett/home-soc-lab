# Architecture

All addresses are examples, not the real ones.

```mermaid
flowchart TB
    NET[Internet] --> FW[OPNsense<br/>firewall, DNS, VPN]
    FW --> SW[Managed switch]
    SW --> MGMT[Management<br/>10.10.10.0/24]
    SW --> PERS[Personal<br/>10.10.20.0/24]
    SW --> IOT[IoT<br/>10.10.30.0/24]
    SW --> GUEST[Guest<br/>10.10.40.0/24]
    SW --> GAMES[Games<br/>10.10.50.0/24]
    SW -. mirrored traffic .-> SO[Security Onion]
    MGMT --> WZ[Wazuh]
    MGMT --> TH[TheHive and Cortex]
    MGMT --> VR[Velociraptor]
    MGMT --> GB[Greenbone]
    WZ -- high-severity alerts --> PHONE[Phone notification]
```

## Design decisions

**Segment by trust.** IoT devices have weak patching and little logging, so they sit apart from workstations and management. Traffic between segments is denied by default, and each exception is a specific rule on the interface where the traffic enters.

**Control DNS.** Plaintext DNS from every segment is redirected to the local resolver. DNS over TLS is blocked, and known DNS over HTTPS providers are on a blocklist. This keeps devices from bypassing local filtering and logging, although a DNS over HTTPS provider that isn't on the list would still work.

**Keep IoT local.** Smart plugs and switches are controlled locally, with their internet access blocked at the firewall.

**Use both host and network visibility.** Wazuh, Sysmon, and auditd show what happened on an endpoint. Suricata and Zeek show what crossed the network. Each covers gaps in the other.

**Watch the monitoring from outside.** A watchdog on separate hardware checks the lab's services and reports to an external heartbeat service. If the main host loses power, the missing heartbeat still raises an alert.

## Known limits

- Most of the security stack shares one physical host, so a hardware failure takes out several tools at once.
- The network sensor sees only mirrored traffic. Devices talking to each other within one access point or an unmanaged switch may not be visible to it.
