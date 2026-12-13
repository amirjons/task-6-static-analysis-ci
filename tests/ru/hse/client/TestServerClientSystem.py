import os
import shutil
import time
import socket
import pytest
import subprocess
import requests
from pathlib import Path
from uuid import uuid4

from ru.hse.client.Client import Client


def _wait_for_server(host: str, port: int, timeout_s: float = 10.0) -> None:
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        try:
            response = requests.get(f"http://{host}:{port}/", timeout=0.3)
            if response.ok and response.text.startswith("Server is online."):
                return
        except requests.RequestException:
            time.sleep(0.1)
    raise RuntimeError(f"Server did not start on {host}:{port} within {timeout_s}s")


def _reserve_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


class TestServerClientSystem:
    @pytest.fixture(scope="class", autouse=True)
    def server_for_tests(self, request):
        server_url = os.getenv("SERVER_URL")
        if server_url:
            request.cls.server_url = server_url
            yield server_url
            return

        project_root = Path(__file__).resolve().parents[4]
        server_dir = project_root / "server"
        jar_path = server_dir / "HomeTask04Java.jar"

        java = shutil.which("java")
        if java is None:
            raise RuntimeError("Java runtime was not found on PATH")
        port = _reserve_port()
        request.cls.server_url = f"http://127.0.0.1:{port}"
        process = subprocess.Popen(
            [java, "-jar", jar_path.name, str(port)],
            cwd=str(server_dir),
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            text=True,
        )

        try:
            _wait_for_server("127.0.0.1", port, timeout_s=12)
            yield request.cls.server_url
        finally:
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=3)

    def setup_method(self):
        self.client = Client(self.server_url, None)

    def test_client_register_success(self):
        #arrange
        rand_value = uuid4().hex[:8]
        login = f"loginRegisterCorrect_{rand_value}"

        #act
        account = self.client.register(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)

    def test_client_login_success(self):
        #arrange
        rand_value = uuid4().hex[:8]
        login = f"loginCorrectForRelogin_{rand_value}"
        account = self.client.register(login, "somePassword")
        self.client.logout(account)

        #act
        account = self.client.login(login, "somePassword")

        #assert
        assert account is not None
        assert account.active_session is not None

        self.client.logout(account)
