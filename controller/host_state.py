"""Shared host discovery state used by the POX controller and local tests."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Dict, List, Optional, Set


def utc_timestamp() -> str:
    """Return a stable, screenshot-friendly timestamp string."""
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S UTC")


@dataclass
class HostRecord:
    mac: str
    switch: str
    port: int
    first_seen: str
    last_seen: str
    packet_count: int = 0
    ip_addresses: Set[str] = field(default_factory=set)
    protocols: Set[str] = field(default_factory=set)


class HostDatabase:
    """In-memory host inventory that tracks joins and updates."""

    def __init__(self) -> None:
        self._hosts: Dict[str, HostRecord] = {}

    def observe_host(
        self,
        mac: str,
        switch: str,
        port: int,
        ip: Optional[str] = None,
        protocol: Optional[str] = None,
        seen_at: Optional[str] = None,
    ) -> str:
        """Create or refresh a host entry.

        Returns one of:
        - ``new`` when a host is seen for the first time
        - ``moved`` when a host changes switch/port
        - ``updated`` for normal refreshes
        """

        timestamp = seen_at or utc_timestamp()
        entry = self._hosts.get(mac)

        if entry is None:
            entry = HostRecord(
                mac=mac,
                switch=switch,
                port=port,
                first_seen=timestamp,
                last_seen=timestamp,
                packet_count=1,
            )
            if ip:
                entry.ip_addresses.add(ip)
            if protocol:
                entry.protocols.add(protocol)
            self._hosts[mac] = entry
            return "new"

        previous_location = (entry.switch, entry.port)
        entry.switch = switch
        entry.port = port
        entry.last_seen = timestamp
        entry.packet_count += 1
        if ip:
            entry.ip_addresses.add(ip)
        if protocol:
            entry.protocols.add(protocol)

        if previous_location != (switch, port):
            return "moved"
        return "updated"

    def lookup(self, mac: str) -> Optional[HostRecord]:
        return self._hosts.get(mac)

    def snapshot_lines(self) -> List[str]:
        if not self._hosts:
            return ["Host database is empty."]

        lines: List[str] = []
        for mac in sorted(self._hosts):
            record = self._hosts[mac]
            ips = ", ".join(sorted(record.ip_addresses)) or "N/A"
            protocols = ", ".join(sorted(record.protocols)) or "N/A"
            lines.append(
                (
                    f"MAC={record.mac} SWITCH={record.switch} PORT={record.port} "
                    f"IPs={ips} PROTOCOLS={protocols} "
                    f"FIRST_SEEN={record.first_seen} LAST_SEEN={record.last_seen} "
                    f"PACKETS={record.packet_count}"
                )
            )
        return lines

    def size(self) -> int:
        return len(self._hosts)
