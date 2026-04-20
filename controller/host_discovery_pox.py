"""POX controller application for the Orange problem: Host Discovery Service."""

from __future__ import annotations

from collections import defaultdict

from pox.core import core
from pox.lib.packet.arp import arp
from pox.lib.packet.ethernet import ethernet
from pox.lib.packet.ipv4 import ipv4
from pox.lib.recoco import Timer
from pox.lib.util import dpidToStr
import pox.openflow.libopenflow_01 as of

from host_state import HostDatabase


log = core.getLogger()


class HostDiscoveryService(object):
    """Learns hosts, maintains a host database, and installs forwarding flows."""

    def __init__(self) -> None:
        self.host_db = HostDatabase()
        self.mac_to_port = defaultdict(dict)

        core.openflow.addListeners(self)
        Timer(15, self._dump_host_database, recurring=True)
        log.info("Host Discovery Service started and waiting for PacketIn events.")

    def _handle_ConnectionUp(self, event) -> None:
        log.info("Switch connected: %s", dpidToStr(event.dpid))

    def _handle_PacketIn(self, event) -> None:
        packet = event.parsed
        if not packet or packet.type == ethernet.LLDP_TYPE:
            return

        src_mac = str(packet.src)
        dst_mac = str(packet.dst)
        switch_id = dpidToStr(event.dpid)
        in_port = event.port

        self.mac_to_port[event.dpid][src_mac] = in_port
        self._update_host_database(packet, switch_id, in_port)

        if packet.dst.is_multicast:
            self._flood(event, reason="multicast/broadcast destination")
            return

        if dst_mac in self.mac_to_port[event.dpid]:
            out_port = self.mac_to_port[event.dpid][dst_mac]
            self._install_flow(event, packet, out_port)
        else:
            self._flood(event, reason="destination not learned yet")

    def _update_host_database(self, packet, switch_id: str, in_port: int) -> None:
        src_mac = str(packet.src)
        protocol = self._packet_protocol(packet)
        src_ip = self._packet_ip(packet)

        status = self.host_db.observe_host(
            mac=src_mac,
            switch=switch_id,
            port=in_port,
            ip=src_ip,
            protocol=protocol,
        )

        record = self.host_db.lookup(src_mac)
        if record is None:
            return

        if status == "new":
            log.info(
                "[HOST_JOIN] MAC=%s SWITCH=%s PORT=%s IPs=%s",
                record.mac,
                record.switch,
                record.port,
                ",".join(sorted(record.ip_addresses)) or "N/A",
            )
        elif status == "moved":
            log.info(
                "[HOST_MOVED] MAC=%s SWITCH=%s PORT=%s",
                record.mac,
                record.switch,
                record.port,
            )
        else:
            log.debug(
                "[HOST_REFRESH] MAC=%s SWITCH=%s PORT=%s PACKETS=%s",
                record.mac,
                record.switch,
                record.port,
                record.packet_count,
            )

    def _packet_protocol(self, packet) -> str:
        if packet.find("arp"):
            return "ARP"
        if packet.find("ipv4"):
            return "IPv4"
        return packet.__class__.__name__

    def _packet_ip(self, packet):
        arp_packet = packet.find("arp")
        if isinstance(arp_packet, arp) and str(arp_packet.protosrc) != "0.0.0.0":
            return str(arp_packet.protosrc)

        ip_packet = packet.find("ipv4")
        if isinstance(ip_packet, ipv4):
            return str(ip_packet.srcip)

        return None

    def _install_flow(self, event, packet, out_port: int) -> None:
        flow_mod = of.ofp_flow_mod()
        flow_mod.match = of.ofp_match.from_packet(packet, event.port)
        flow_mod.idle_timeout = 30
        flow_mod.hard_timeout = 0
        flow_mod.priority = 100
        flow_mod.actions.append(of.ofp_action_output(port=out_port))
        flow_mod.data = event.ofp
        event.connection.send(flow_mod)

        log.info(
            "[FLOW_INSTALLED] SWITCH=%s SRC=%s DST=%s IN_PORT=%s OUT_PORT=%s",
            dpidToStr(event.dpid),
            packet.src,
            packet.dst,
            event.port,
            out_port,
        )

    def _flood(self, event, reason: str) -> None:
        packet_out = of.ofp_packet_out(data=event.ofp)
        packet_out.actions.append(of.ofp_action_output(port=of.OFPP_FLOOD))
        packet_out.in_port = event.port
        event.connection.send(packet_out)
        log.info(
            "[FLOOD] SWITCH=%s IN_PORT=%s REASON=%s",
            dpidToStr(event.dpid),
            event.port,
            reason,
        )

    def _dump_host_database(self) -> None:
        log.info("========== HOST DATABASE SNAPSHOT (%s hosts) ==========", self.host_db.size())
        for line in self.host_db.snapshot_lines():
            log.info(line)


def launch() -> None:
    core.registerNew(HostDiscoveryService)
