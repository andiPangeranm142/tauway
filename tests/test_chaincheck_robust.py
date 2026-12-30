"""Regression: empty or non-JSON websocket frames must not crash chaincheck.

Run 52827548251 died with a raw JSONDecodeError when the localnet endpoint
sent an empty frame before the system_health response.
"""
import json
import unittest

from tauway import chaincheck


def server_frame(payload: bytes, opcode: int = 0x1) -> bytes:
    assert len(payload) < 126
    return bytes([0x80 | opcode, len(payload)]) + payload


class FakeSock:
    def __init__(self, incoming: bytes):
        self.incoming = incoming
        self.sent = []

    def sendall(self, data):
        self.sent.append(data)

    def recv(self, _size):
        chunk, self.incoming = self.incoming, b""
        return chunk

    def close(self):
        pass


def rpc_with(incoming: bytes):
    rpc = chaincheck.ChainRPC.__new__(chaincheck.ChainRPC)
    rpc.sock = FakeSock(incoming)
    rpc.buffer = b""
    rpc.next_id = 0
    return rpc


class ChaincheckRobustTest(unittest.TestCase):
    def test_empty_garbage_and_ping_frames_before_response(self):
        response = json.dumps(
            {"jsonrpc": "2.0", "id": 1, "result": {"peers": 3}}).encode()
        incoming = (server_frame(b"") + server_frame(b"not json")
                    + server_frame(b"hb", opcode=0x9)
                    + server_frame(response))
        rpc = rpc_with(incoming)
        self.assertEqual(rpc.call("system_health"), {"peers": 3})
        # request frame plus one pong answering the ping
        self.assertEqual(len(rpc.sock.sent), 2)
        self.assertEqual(rpc.sock.sent[1][0] & 0x0F, 0xA)

    def test_persistent_garbage_raises_clear_runtime_error(self):
        incoming = server_frame(b"") * (chaincheck.MAX_INVALID_FRAMES + 2)
        rpc = rpc_with(incoming)
        with self.assertRaises(RuntimeError) as ctx:
            rpc.call("system_health")
        self.assertIn("empty or non-JSON", str(ctx.exception))
        self.assertNotIsInstance(ctx.exception, json.JSONDecodeError)

    def test_close_frame_raises_connection_error(self):
        rpc = rpc_with(server_frame(b"", opcode=0x8))
        with self.assertRaises(ConnectionError):
            rpc.call("system_health")


if __name__ == "__main__":
    unittest.main()
