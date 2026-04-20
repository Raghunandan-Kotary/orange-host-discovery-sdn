# Demo Runbook

Use this runbook during the live demo and while taking the screenshots for the repository.

## 1. Start the controller

```bash
cd ~/orange-host-discovery-sdn
chmod +x scripts/*.sh
./scripts/run_pox.sh
```

Expected observation:
- Controller prints `Host Discovery Service started`
- When Mininet connects, a `Switch connected` log appears

## 2. Start Mininet in a second terminal

```bash
cd ~/orange-host-discovery-sdn
sudo mn -c
./scripts/run_mininet.sh
```

Expected observation:
- Hosts `h1`, `h2`, and `h3` are visible in `net`
- Switch `s1` is connected to the controller on port `6633`

## 3. Scenario 1: Host discovery and forwarding

Inside the Mininet CLI:

```bash
net
h1 ping -c 3 h2
iperf h1 h2
sh ./scripts/dump_flows.sh
```

What to capture:
- `net` output
- Successful ping between `h1` and `h2`
- Successful iperf throughput result
- Flow table showing controller-installed match-action rules
- POX logs showing `HOST_JOIN` for `h1` and `h2`

## 4. Scenario 2: Dynamic host database update

Inside the Mininet CLI:

```bash
h3 ping -c 3 h1
iperf h3 h1
sh ./scripts/dump_flows.sh
```

What to capture:
- POX log where `h3` appears for the first time
- Host database snapshot showing three tracked hosts
- Flow table after `h3` traffic triggers new rules
- Successful ping and iperf results for `h3`

## 5. Optional packet-level proof

If Wireshark is available:

```bash
sudo wireshark &
```

Capture on the Mininet switch interface and save one screenshot showing ARP/IPv4 traffic during discovery.

## 6. Cleanup

```bash
sudo mn -c
```
