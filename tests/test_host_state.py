import unittest

from controller.host_state import HostDatabase


class HostDatabaseTests(unittest.TestCase):
    def test_new_host_is_added(self):
        db = HostDatabase()

        status = db.observe_host(
            mac="00:00:00:00:00:01",
            switch="00-00-00-00-00-01",
            port=1,
            ip="10.0.0.1",
            protocol="ARP",
            seen_at="2026-04-20 09:00:00 UTC",
        )

        self.assertEqual(status, "new")
        self.assertEqual(db.size(), 1)
        record = db.lookup("00:00:00:00:00:01")
        self.assertIsNotNone(record)
        self.assertEqual(record.port, 1)
        self.assertIn("10.0.0.1", record.ip_addresses)

    def test_existing_host_refresh_updates_packet_count(self):
        db = HostDatabase()
        db.observe_host(
            mac="00:00:00:00:00:01",
            switch="s1",
            port=1,
            ip="10.0.0.1",
            protocol="ARP",
            seen_at="2026-04-20 09:00:00 UTC",
        )

        status = db.observe_host(
            mac="00:00:00:00:00:01",
            switch="s1",
            port=1,
            ip="10.0.0.1",
            protocol="IPv4",
            seen_at="2026-04-20 09:00:10 UTC",
        )

        record = db.lookup("00:00:00:00:00:01")
        self.assertEqual(status, "updated")
        self.assertEqual(record.packet_count, 2)
        self.assertIn("IPv4", record.protocols)

    def test_host_move_is_detected(self):
        db = HostDatabase()
        db.observe_host(
            mac="00:00:00:00:00:03",
            switch="s1",
            port=3,
            ip="10.0.0.3",
            protocol="IPv4",
            seen_at="2026-04-20 09:00:00 UTC",
        )

        status = db.observe_host(
            mac="00:00:00:00:00:03",
            switch="s1",
            port=4,
            ip="10.0.0.3",
            protocol="IPv4",
            seen_at="2026-04-20 09:02:00 UTC",
        )

        record = db.lookup("00:00:00:00:00:03")
        self.assertEqual(status, "moved")
        self.assertEqual(record.port, 4)


if __name__ == "__main__":
    unittest.main()
