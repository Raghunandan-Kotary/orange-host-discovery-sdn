#!/usr/bin/env python3
"""Run the Mininet demo non-interactively and save proof-of-execution artifacts."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
ARTIFACT_DIR = REPO_ROOT / "docs" / "artifacts"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from mininet.link import TCLink
from mininet.log import setLogLevel
from mininet.net import Mininet
from mininet.node import OVSSwitch, RemoteController

from topology.host_discovery_topo import HostDiscoveryTopo


def run_command(command: list[str]) -> str:
    completed = subprocess.run(command, check=True, capture_output=True, text=True)
    return completed.stdout.strip()


def write_artifact(filename: str, content: str) -> None:
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    (ARTIFACT_DIR / filename).write_text(content.rstrip() + "\n", encoding="utf-8")


def topology_snapshot(net: Mininet) -> str:
    host_names = " ".join(sorted(host.name for host in net.hosts))
    switch_names = " ".join(sorted(switch.name for switch in net.switches))
    controller_names = " ".join(sorted(controller.name for controller in net.controllers))
    link_lines = []
    for link in net.links:
        link_lines.append(f"{link.intf1.node.name}:{link.intf1.name} <-> {link.intf2.node.name}:{link.intf2.name}")

    return "\n".join(
        [
            "MININET NET SNAPSHOT",
            f"hosts: {host_names}",
            f"switches: {switch_names}",
            f"controllers: {controller_names}",
            "links:",
            *sorted(link_lines),
        ]
    )


def iperf_output(server_host, client_host, port: int) -> str:
    server = server_host.popen(f"iperf -s -p {port}")
    time.sleep(1)
    try:
        client_output = client_host.cmd(f"iperf -c {server_host.IP()} -p {port} -t 3 -i 1")
    finally:
        server.terminate()
        try:
            server_output, _ = server.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            server.kill()
            server_output, _ = server.communicate()

    if isinstance(server_output, bytes):
        server_output = server_output.decode("utf-8", errors="replace")

    return "\n".join(
        [
            f"iperf server: {server_host.name} ({server_host.IP()})",
            f"iperf client: {client_host.name} ({client_host.IP()})",
            "",
            "SERVER OUTPUT",
            server_output.strip(),
            "",
            "CLIENT OUTPUT",
            client_output.strip(),
        ]
    )


def main() -> None:
    setLogLevel("warning")
    ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)
    subprocess.run(["mn", "-c"], capture_output=True, text=True, check=False)

    net = Mininet(
        topo=HostDiscoveryTopo(),
        controller=None,
        switch=OVSSwitch,
        link=TCLink,
        autoSetMacs=True,
        cleanup=True,
    )
    net.addController("c0", controller=RemoteController, ip="127.0.0.1", port=6633)

    try:
        net.start()
        time.sleep(5)

        h1, h2, h3 = net.get("h1", "h2", "h3")
        write_artifact("02_mininet_topology_net.txt", topology_snapshot(net))

        ping_12 = h1.cmd("ping -c 3 10.0.0.2")
        write_artifact("03_h1_h2_ping.txt", ping_12)

        iperf_12 = iperf_output(server_host=h2, client_host=h1, port=5001)
        write_artifact("04_h1_h2_iperf.txt", iperf_12)

        flow_12 = run_command(["ovs-ofctl", "-O", "OpenFlow10", "dump-flows", "s1"])
        write_artifact("05_flow_table_after_h1_h2.txt", flow_12)

        time.sleep(16)

        ping_31 = h3.cmd("ping -c 3 10.0.0.1")
        write_artifact("08_h3_h1_ping_or_iperf.txt", ping_31)

        iperf_31 = iperf_output(server_host=h1, client_host=h3, port=5002)
        existing = (ARTIFACT_DIR / "08_h3_h1_ping_or_iperf.txt").read_text(encoding="utf-8")
        write_artifact("08_h3_h1_ping_or_iperf.txt", existing + "\n\n" + iperf_31)

        flow_31 = run_command(["ovs-ofctl", "-O", "OpenFlow10", "dump-flows", "s1"])
        write_artifact("09_flow_table_after_h3.txt", flow_31)

        time.sleep(16)
    finally:
        net.stop()
        subprocess.run(["mn", "-c"], capture_output=True, text=True, check=False)


if __name__ == "__main__":
    main()
