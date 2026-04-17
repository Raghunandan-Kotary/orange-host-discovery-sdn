"""
Ryu controller app: Host Discovery Service.

Features:
- Detects hosts from PacketIn traffic
- Maintains live host database keyed by source MAC
- Updates host record when IP/switch/port changes
- Logs host discovery/update events and packet source/destination
- Installs explicit OpenFlow forwarding rules
"""

from datetime import datetime

from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER, set_ev_cls
from ryu.lib.packet import ethernet, ether_types, ipv4, packet
from ryu.ofproto import ofproto_v1_3


class HostDiscoveryController(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Host database keyed by source MAC:
        # {
        #   "mac": {
        #       "ip": "10.0.0.x",
        #       "switch": "1",
        #       "port": 1,
        #       "first_seen": "YYYY-mm-dd HH:MM:SS",
        #       "last_seen": "YYYY-mm-dd HH:MM:SS"
        #   }
        # }
        self.host_db = {}
        # Per-switch L2 learning table: dpid -> {mac -> port}
        self.mac_to_port = {}
        self.logger.info("Host Discovery Controller started.")

    @staticmethod
    def _now():
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        """Install a table-miss flow entry when switch connects."""
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser

        # Table miss: send unmatched packets to controller.
        match = parser.OFPMatch()
        actions = [
            parser.OFPActionOutput(ofproto.OFPP_CONTROLLER, ofproto.OFPCML_NO_BUFFER)
        ]
        self._add_flow(datapath, priority=0, match=match, actions=actions)
        self.logger.info("Switch connected: dpid=%s, table-miss flow installed.", datapath.id)

    def _add_flow(self, datapath, priority, match, actions, buffer_id=None):
        """Install flow entries explicitly using match-action."""
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]

        if buffer_id is not None:
            mod = parser.OFPFlowMod(
                datapath=datapath,
                buffer_id=buffer_id,
                priority=priority,
                match=match,
                instructions=inst,
            )
        else:
            mod = parser.OFPFlowMod(
                datapath=datapath, priority=priority, match=match, instructions=inst
            )
        datapath.send_msg(mod)

    def _update_host_db(self, src_mac, src_ip, dpid, in_port):
        """Insert or update host record. Returns True when DB changed."""
        now = self._now()
        dpid_str = str(dpid)
        src_ip = src_ip if src_ip else "N/A"

        existing = self.host_db.get(src_mac)
        if existing is None:
            self.host_db[src_mac] = {
                "ip": src_ip,
                "switch": dpid_str,
                "port": in_port,
                "first_seen": now,
                "last_seen": now,
            }
            self.logger.info(
                "New host detected: MAC=%s IP=%s SWITCH=%s PORT=%s",
                src_mac,
                src_ip,
                dpid_str,
                in_port,
            )
            return True

        changed = False
        if existing["ip"] != src_ip:
            existing["ip"] = src_ip
            changed = True
        if existing["switch"] != dpid_str:
            existing["switch"] = dpid_str
            changed = True
        if existing["port"] != in_port:
            existing["port"] = in_port
            changed = True

        existing["last_seen"] = now
        if changed:
            self.logger.info(
                "Host updated: MAC=%s IP=%s SWITCH=%s PORT=%s",
                src_mac,
                existing["ip"],
                existing["switch"],
                existing["port"],
            )
        return changed

    def _print_host_table(self):
        self.logger.info("============== HOST TABLE ==============")
        self.logger.info(
            "%-17s | %-15s | %-8s | %-4s | %-19s | %-19s",
            "MAC",
            "IP",
            "SWITCH",
            "PORT",
            "FIRST_SEEN",
            "LAST_SEEN",
        )
        for mac, details in sorted(self.host_db.items()):
            self.logger.info(
                "%-17s | %-15s | %-8s | %-4s | %-19s | %-19s",
                mac,
                details["ip"],
                details["switch"],
                details["port"],
                details["first_seen"],
                details["last_seen"],
            )
        self.logger.info("========================================")

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        msg = ev.msg
        datapath = msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        in_port = msg.match["in_port"]
        dpid = datapath.id

        pkt = packet.Packet(msg.data)
        eth = pkt.get_protocol(ethernet.ethernet)
        if eth is None:
            return

        # Ignore LLDP to avoid cluttering host discovery.
        if eth.ethertype == ether_types.ETH_TYPE_LLDP:
            return

        ip_pkt = pkt.get_protocol(ipv4.ipv4)
        src_mac = eth.src
        dst_mac = eth.dst
        src_ip = ip_pkt.src if ip_pkt else "N/A"
        dst_ip = ip_pkt.dst if ip_pkt else "N/A"

        self.logger.info(
            "PacketIn: dpid=%s in_port=%s src_mac=%s dst_mac=%s src_ip=%s dst_ip=%s",
            dpid,
            in_port,
            src_mac,
            dst_mac,
            src_ip,
            dst_ip,
        )

        db_changed = self._update_host_db(src_mac, src_ip, dpid, in_port)
        if db_changed:
            self._print_host_table()

        # Basic L2 forwarding + explicit flow install.
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][src_mac] = in_port

        if dst_mac in self.mac_to_port[dpid]:
            out_port = self.mac_to_port[dpid][dst_mac]
        else:
            out_port = ofproto.OFPP_FLOOD

        actions = [parser.OFPActionOutput(out_port)]

        # Install a unicast flow only when destination is known.
        if out_port != ofproto.OFPP_FLOOD:
            match = parser.OFPMatch(in_port=in_port, eth_src=src_mac, eth_dst=dst_mac)
            if msg.buffer_id != ofproto.OFP_NO_BUFFER:
                self._add_flow(
                    datapath,
                    priority=10,
                    match=match,
                    actions=actions,
                    buffer_id=msg.buffer_id,
                )
                return
            self._add_flow(datapath, priority=10, match=match, actions=actions)

        # Forward packet with PacketOut.
        data = None if msg.buffer_id != ofproto.OFP_NO_BUFFER else msg.data
        out = parser.OFPPacketOut(
            datapath=datapath,
            buffer_id=msg.buffer_id,
            in_port=in_port,
            actions=actions,
            data=data,
        )
        datapath.send_msg(out)
