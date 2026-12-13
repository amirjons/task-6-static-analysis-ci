from __future__ import annotations

import socket
import struct
from typing import Any

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str) -> None:
        self.connection_uri = url.rstrip("/")

    def _post(self, path: str, payload: dict[str, Any]) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}{path}", json=payload, timeout=10
            )
            response.raise_for_status()
            return OperationResponse.from_string(response.text)
        except (requests.ConnectionError, requests.Timeout) as error:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(error))
        except requests.RequestException as error:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(error))

    def withdraw(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post(
            "/account/withdraw",
            {"login": login, "session": session, "amount": amount},
        )

    def deposit(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post(
            "/account/deposit",
            {"login": login, "session": session, "amount": amount},
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("/account/balance", {"login": login, "session": session})

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("/register", {"login": login, "password": password})

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("/login", {"login": login, "password": password})

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post(
            "/account/logout", {"login": login, "session": active_session}
        )

    @staticmethod
    def _checksum(packet: bytes) -> int:
        if len(packet) % 2:
            packet += b"\x00"
        total = sum(struct.unpack(f"!{len(packet) // 2}H", packet))
        total = (total & 0xFFFF) + (total >> 16)
        total = (total & 0xFFFF) + (total >> 16)
        return (~total) & 0xFFFF

    @classmethod
    def _send_ping(cls, host: str, sequence: int) -> bool:
        try:
            address = socket.gethostbyname(host)
            identifier = id(host) & 0xFFFF
            header = struct.pack("!BBHHH", 8, 0, 0, identifier, sequence)
            payload = struct.pack("!d", 0.0)
            checksum = cls._checksum(header + payload)
            packet = struct.pack("!BBHHH", 8, 0, checksum, identifier, sequence)
            with socket.socket(
                socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_ICMP
            ) as sock:
                sock.settimeout(1.0)
                sock.sendto(packet + payload, (address, 1))
                reply, _ = sock.recvfrom(1024)
            return len(reply) >= 8 and reply[0] == 0
        except (OSError, socket.gaierror):
            return False

    def ping(self, host: str, retry_count: int) -> bool:
        if not host:
            return False
        return any(
            self._send_ping(host, sequence) for sequence in range(max(1, retry_count))
        )
