"""Mininet topology for the Orange Host Discovery Service assignment."""

from mininet.topo import Topo


class HostDiscoveryTopo(Topo):
    def build(self):
        switch = self.addSwitch("s1", protocols="OpenFlow10")
        hosts = [
            ("h1", "10.0.0.1/24", "00:00:00:00:00:01"),
            ("h2", "10.0.0.2/24", "00:00:00:00:00:02"),
            ("h3", "10.0.0.3/24", "00:00:00:00:00:03"),
        ]

        for name, ip_address, mac_address in hosts:
            host = self.addHost(name, ip=ip_address, mac=mac_address)
            self.addLink(host, switch)


topos = {"hostdiscovery": HostDiscoveryTopo}
