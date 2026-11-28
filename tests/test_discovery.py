import json
import queue
import socket
import time
import unittest
from unittest.mock import patch

from discovery import UDPPeerDiscovery, PEER_TIMEOUT


class DiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.events = queue.Queue()
        self.service = UDPPeerDiscovery('Alice', 5001, peer_id='a', event_queue=self.events)

    def packet(self, **changes):
        data = dict(v=1, type='PRESENCE', peer_id='b', name='Bob', tcp_port=5002, status='online')
        data.update(changes)
        return json.dumps(data).encode()

    def deliver(self, **changes):
        self.service.handle_datagram(self.packet(**changes), '192.168.1.20')

    def test_online_refresh_update_and_snapshot(self):
        self.deliver(ip='1.2.3.4')
        self.assertEqual(self.events.get_nowait().type, 'PEER_ONLINE')
        peer = self.service.get_peer('b')
        self.assertEqual(peer.ip, '192.168.1.20')
        peer.name = 'mutated'
        self.deliver()
        self.assertTrue(self.events.empty())
        self.assertEqual(self.service.get_peer('b').name, 'Bob')
        self.deliver(name='Robert', status='away', tcp_port=5012)
        self.assertEqual(self.events.get_nowait().type, 'PEER_UPDATED')
        self.assertEqual(self.service.get_peer('b').tcp_port, 5012)

    def test_malformed_self_and_oversize_are_ignored(self):
        for changes in ({'v':True}, {'type':[]}, {'tcp_port':True}, {'tcp_port':0},
                        {'status':{}}, {'name':''}, {'peer_id':'a'}, {'peer_id':'x'*129}):
            self.deliver(**changes)
        for raw in (b'\xff', b'{', b'[]', b'HELLO|Bob|5002|online', b' ' * 4097):
            self.service.handle_datagram(raw, '192.168.1.20')
        self.assertEqual(self.service.get_online_peers(), [])

    def test_loopback_does_not_flip_lan_address(self):
        self.deliver()
        self.events.get_nowait()
        self.service.handle_datagram(self.packet(), '127.0.0.1')
        self.assertEqual(self.service.get_peer('b').ip, '192.168.1.20')
        self.assertTrue(self.events.empty())

    def test_timeout_and_rediscovery_same_session(self):
        self.deliver()
        self.events.get_nowait()
        with patch('discovery.time.time', return_value=time.time()+PEER_TIMEOUT+1):
            self.service.check_timeouts()
        self.assertEqual(self.events.get_nowait().type, 'PEER_OFFLINE')
        self.assertIsNone(self.service.get_peer('b'))
        self.deliver()
        self.assertEqual(self.events.get_nowait().type, 'PEER_ONLINE')

    def test_bye_and_restart_with_new_identity(self):
        self.deliver()
        self.events.get_nowait()
        self.deliver(type='BYE')
        self.assertEqual(self.events.get_nowait().type, 'PEER_OFFLINE')
        self.deliver(peer_id='b-new')
        self.assertEqual(self.events.get_nowait().peer_id, 'b-new')
        self.assertIsNone(self.service.get_peer('b'))

    def test_callback_failure_does_not_prevent_events(self):
        def broken(peer):
            raise RuntimeError('UI callback failed')
        self.service.on_peer_online = broken
        with self.assertLogs(level='ERROR'):
            self.deliver()
        self.assertEqual(self.events.get_nowait().type, 'PEER_ONLINE')
        self.deliver(name='Robert')
        self.assertEqual(self.events.get_nowait().type, 'PEER_UPDATED')

    def test_start_stop_restart_and_socket_reuse(self):
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.bind(('', 0))
            port = sock.getsockname()[1]
        self.service.udp_port = port
        self.addCleanup(self.service.stop)
        for _ in range(2):
            self.service.start()
            threads = [self.service._listen_thread, self.service._broadcast_thread, self.service._cleanup_thread]
            self.service.stop()
            self.assertTrue(all(not thread.is_alive() for thread in threads))
            self.assertIsNone(self.service._recv_sock)
            self.assertEqual(self.service.get_online_peers(), [])
