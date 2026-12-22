"""Read-only chain check over a minimal stdlib WebSocket JSON-RPC client.

The local node and testnet dry-run gap, closed as far as it can be without
funds or a wallet: connect to a subtensor endpoint (local chain by default
in the official docs, public testnet, or mainnet), read system health and
the latest header, and report the block height. No transaction is built,
signed, or sent, and no key is touched. A full localnet dry run still needs
the official Docker image or a source build; this command proves the chain
side answers and gives the exact endpoint a scaffold would target.
"""
import base64
import hashlib
import json
import os
import socket
import ssl
import struct
from urllib.parse import urlparse

ENDPOINTS = {
    "local": "ws://127.0.0.1:9944",
    "test": "wss://test.finney.opentensor.ai:443",
    "finney": "wss://entrypoint-finney.opentensor.ai:443",
}
GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"


def encode_frame(payload: bytes, mask_key: bytes = None) -> bytes:
    mask_key = mask_key or os.urandom(4)
    header = bytearray([0x81])
    length = len(payload)
    if length < 126:
        header.append(0x80 | length)
    elif length < 65536:
        header.append(0x80 | 126)
        header += struct.pack(">H", length)
    else:
        header.append(0x80 | 127)
        header += struct.pack(">Q", length)
    masked = bytes(b ^ mask_key[i % 4] for i, b in enumerate(payload))
    return bytes(header) + mask_key + masked


def decode_frame(data: bytes, expect_masked: bool = False):
    if len(data) < 2:
        return None, data
    length = data[1] & 0x7F
    offset = 2
    if length == 126:
        if len(data) < offset + 2:
            return None, data
        length = struct.unpack(">H", data[offset:offset + 2])[0]
        offset += 2
    elif length == 127:
        if len(data) < offset + 8:
            return None, data
        length = struct.unpack(">Q", data[offset:offset + 8])[0]
        offset += 8
    masked = bool(data[1] & 0x80)
    mask_key = b""
    if masked:
        if len(data) < offset + 4:
            return None, data
        mask_key = data[offset:offset + 4]
        offset += 4
    if len(data) < offset + length:
        return None, data
    payload = data[offset:offset + length]
    if masked:
        payload = bytes(b ^ mask_key[i % 4] for i, b in enumerate(payload))
    return payload, data[offset + length:]


class ChainRPC:
    def __init__(self, endpoint: str, timeout: float = 20.0):
        parsed = urlparse(endpoint)
        self.endpoint = endpoint
        host = parsed.hostname
        port = parsed.port or (443 if parsed.scheme == "wss" else 80)
        raw = self._connect(host, port, timeout)
        if parsed.scheme == "wss":
            raw = ssl.create_default_context().wrap_socket(
                raw, server_hostname=host)
        self.sock = raw
        self.buffer = b""
        key = base64.b64encode(os.urandom(16)).decode()
        path = parsed.path or "/"
        request = (
            f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\n"
            "Upgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n")
        self.sock.sendall(request.encode())
        response = b""
        while b"\r\n\r\n" not in response:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise ConnectionError("endpoint closed during handshake")
            response += chunk
        head, _, rest = response.partition(b"\r\n\r\n")
        if b" 101" not in head.split(b"\r\n")[0]:
            raise ConnectionError(
                f"websocket upgrade refused: {head.splitlines()[0]!r}")
        accept = base64.b64encode(hashlib.sha1(
            (key + GUID).encode()).digest()).decode()
        if accept.encode() not in head:
            raise ConnectionError("websocket accept key mismatch")
        self.buffer = rest
        self.next_id = 0

    @staticmethod
    def _connect(host, port, timeout):
        proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
        no_proxy = os.environ.get("no_proxy", "")
        if not proxy or host in no_proxy:
            return socket.create_connection((host, port), timeout=timeout)
        parsed = urlparse(proxy)
        sock = socket.create_connection(
            (parsed.hostname, parsed.port or 3128), timeout=timeout)
        lines = [f"CONNECT {host}:{port} HTTP/1.1", f"Host: {host}:{port}"]
        if parsed.username:
            token = base64.b64encode(
                f"{parsed.username}:{parsed.password or ''}".encode()).decode()
            lines.append(f"Proxy-Authorization: Basic {token}")
        sock.sendall(("\r\n".join(lines) + "\r\n\r\n").encode())
        response = b""
        while b"\r\n\r\n" not in response:
            chunk = sock.recv(4096)
            if not chunk:
                raise ConnectionError("proxy closed during CONNECT")
            response += chunk
        if b" 200" not in response.split(b"\r\n")[0]:
            raise ConnectionError(
                f"proxy CONNECT refused: {response.splitlines()[0]!r}")
        return sock

    def call(self, method: str, params=None):
        self.next_id += 1
        request_id = self.next_id
        payload = json.dumps({"jsonrpc": "2.0", "id": request_id,
                              "method": method,
                              "params": params or []}).encode()
        self.sock.sendall(encode_frame(payload))
        while True:
            frame, self.buffer = decode_frame(self.buffer)
            if frame is None:
                chunk = self.sock.recv(65536)
                if not chunk:
                    raise ConnectionError("endpoint closed mid-response")
                self.buffer += chunk
                continue
            message = json.loads(frame.decode("utf-8"))
            if message.get("id") != request_id:
                continue
            if "error" in message:
                raise RuntimeError(f"{method} error: {message['error']}")
            return message["result"]

    def close(self):
        try:
            self.sock.close()
        except OSError:
            pass


def summarize(endpoint: str, network: str, health: dict, header: dict) -> dict:
    return {
        "network": network,
        "endpoint": endpoint,
        "block_number": int(header["number"], 16),
        "peers": health.get("peers"),
        "syncing": bool(health.get("isSyncing")),
        "caveat": ("Read-only chain check, no transaction was built, signed, "
                   "or sent, and no wallet was touched. A full localnet dry "
                   "run still needs the official subtensor localnet image "
                   "or a source build."),
    }


def check(network: str = "test", endpoint: str = None,
          timeout: float = 20.0) -> dict:
    endpoint = endpoint or ENDPOINTS[network]
    rpc = ChainRPC(endpoint, timeout=timeout)
    try:
        health = rpc.call("system_health")
        header = rpc.call("chain_getHeader")
    finally:
        rpc.close()
    return summarize(endpoint, network, health, header)


def render(result: dict) -> str:
    return "\n".join([
        f"network: {result['network']} ({result['endpoint']})",
        f"block height: {result['block_number']}",
        f"peers: {result['peers']}, syncing: {result['syncing']}",
        f"caveat: {result['caveat']}",
    ])
