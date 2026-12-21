# -*- coding: utf-8 -*-
# Minimal client for the local WebSocket that Logitech G HUB's agent
# (lghub_agent.exe) serves on 127.0.0.1:9010. Standard library only.

import base64
import json
import os
import socket
import struct

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 9010


class GHubError(Exception):
	"""Any failure talking to G HUB."""


class GHubNotRunning(GHubError):
	"""G HUB's agent could not be reached."""


class GHubPathError(GHubError):
	"""G HUB answered, but not with SUCCESS."""

	def __init__(self, path, code, what=""):
		super().__init__("%s: %s %s" % (path, code, what))
		self.path = path
		self.code = code


class GHubClient:
	def __init__(self, host=DEFAULT_HOST, port=DEFAULT_PORT, timeout=3.0):
		self.host = host
		self.port = port
		self.timeout = timeout
		self._sock = None
		self._buf = b""
		self._nextId = 0

	def __enter__(self):
		self.connect()
		return self

	def __exit__(self, *exc):
		self.close()

	def connect(self):
		try:
			self._sock = socket.create_connection((self.host, self.port), self.timeout)
		except OSError as e:
			raise GHubNotRunning(str(e))
		self._sock.settimeout(self.timeout)
		key = base64.b64encode(os.urandom(16)).decode("ascii")
		req = (
			"GET / HTTP/1.1\r\n"
			"Host: %s:%d\r\n"
			"Upgrade: websocket\r\n"
			"Connection: Upgrade\r\n"
			"Sec-WebSocket-Key: %s\r\n"
			"Sec-WebSocket-Version: 13\r\n"
			"Sec-WebSocket-Protocol: json\r\n"
			"Origin: file://\r\n"
			"\r\n"
		) % (self.host, self.port, key)
		try:
			self._sock.sendall(req.encode("ascii"))
			while b"\r\n\r\n" not in self._buf:
				chunk = self._sock.recv(4096)
				if not chunk:
					raise GHubNotRunning("connection closed during handshake")
				self._buf += chunk
		except socket.timeout:
			raise GHubNotRunning("handshake timed out")
		except OSError as e:
			raise GHubNotRunning(str(e))
		head, self._buf = self._buf.split(b"\r\n\r\n", 1)
		status = head.split(b"\r\n", 1)[0]
		if b" 101" not in status:
			raise GHubError("handshake refused: %r" % status)

	def close(self):
		if self._sock is not None:
			try:
				self._sendFrame(0x8, b"")
			except Exception:
				pass
			try:
				self._sock.close()
			except Exception:
				pass
			self._sock = None

	# --- framing ---

	def _recvExact(self, n):
		while len(self._buf) < n:
			try:
				chunk = self._sock.recv(65536)
			except socket.timeout:
				raise GHubError("timed out waiting for G HUB")
			except OSError as e:
				raise GHubError(str(e))
			if not chunk:
				raise GHubError("G HUB closed the connection")
			self._buf += chunk
		data, self._buf = self._buf[:n], self._buf[n:]
		return data

	def _sendFrame(self, opcode, payload):
		header = bytearray([0x80 | opcode])
		n = len(payload)
		if n < 126:
			header.append(0x80 | n)
		elif n < 65536:
			header.append(0x80 | 126)
			header += struct.pack(">H", n)
		else:
			header.append(0x80 | 127)
			header += struct.pack(">Q", n)
		mask = os.urandom(4)
		masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
		self._sock.sendall(bytes(header) + mask + masked)

	def _recvMessage(self):
		parts = []
		while True:
			b1, b2 = self._recvExact(2)
			fin = b1 & 0x80
			opcode = b1 & 0x0F
			n = b2 & 0x7F
			if n == 126:
				n = struct.unpack(">H", self._recvExact(2))[0]
			elif n == 127:
				n = struct.unpack(">Q", self._recvExact(8))[0]
			mask = self._recvExact(4) if b2 & 0x80 else None
			data = self._recvExact(n) if n else b""
			if mask:
				data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
			if opcode == 0x8:
				raise GHubError("G HUB closed the connection")
			if opcode == 0x9:
				self._sendFrame(0xA, data)
				continue
			if opcode == 0xA:
				continue
			parts.append(data)
			if fin:
				return b"".join(parts).decode("utf-8", "replace")

	# --- requests ---

	def request(self, verb, path, payload=None):
		self._nextId += 1
		msgId = "nvda%d" % self._nextId
		msg = {"msgId": msgId, "verb": verb, "path": path}
		if payload is not None:
			msg["payload"] = payload
		self._sendFrame(0x1, json.dumps(msg).encode("utf-8"))
		while True:
			try:
				resp = json.loads(self._recvMessage())
			except ValueError:
				continue
			if resp.get("msgId") == msgId:
				return resp

	def get(self, path):
		resp = self.request("GET", path)
		result = resp.get("result") or {}
		code = result.get("code", "")
		if code != "SUCCESS":
			raise GHubPathError(path, code, result.get("what", ""))
		return resp.get("payload") or {}


def findKey(obj, key):
	"""Return the first value for key anywhere in nested dicts/lists, or None."""
	if isinstance(obj, dict):
		if key in obj:
			return obj[key]
		for v in obj.values():
			r = findKey(v, key)
			if r is not None:
				return r
	elif isinstance(obj, list):
		for v in obj:
			r = findKey(v, key)
			if r is not None:
				return r
	return None


def getBatteryDevices(client):
	"""Active top-level devices that report a battery, headsets first."""
	infos = client.get("/devices/list").get("deviceInfos") or []
	devs = [
		d for d in infos
		if not d.get("isSubdevice") and d.get("state") == "ACTIVE"
		and findKey(d.get("capabilities"), "hasBatteryStatus")
	]
	devs.sort(key=lambda d: d.get("deviceType") != "HEADSET")
	return devs


def deviceName(dev):
	return dev.get("givenName") or dev.get("displayName") or dev.get("extendedDisplayName") or dev.get("id", "")
