"""Fail-closed destination-network guard for empirical URL processing."""

import socket
from collections.abc import Iterator
from contextlib import contextmanager
from typing import NoReturn
from unittest.mock import patch


class DestinationNetworkBlocked(RuntimeError):
    """Raised when research code attempts destination contact."""


def _blocked(*_args: object, **_kwargs: object) -> NoReturn:
    raise DestinationNetworkBlocked("Destination-network access is blocked")


@contextmanager
def block_destination_network() -> Iterator[None]:
    """Block common Python socket creation, DNS, and connection entry points."""

    targets = (
        "socket.create_connection",
        "socket.getaddrinfo",
        "socket.gethostbyname",
        "socket.gethostbyname_ex",
        "socket.gethostbyaddr",
        "socket.socket.connect",
        "socket.socket.connect_ex",
        "socket.socket.sendto",
    )
    patchers = [patch(target, new=_blocked) for target in targets]
    try:
        for patcher in patchers:
            patcher.start()
        yield
    finally:
        for patcher in reversed(patchers):
            patcher.stop()


def assert_network_guard_operates() -> None:
    """Verify the current process denies both DNS and direct socket connections."""

    with block_destination_network():
        for operation in (
            lambda: socket.getaddrinfo("example.com", 443),
            lambda: socket.create_connection(("192.0.2.1", 443)),
        ):
            try:
                operation()
            except DestinationNetworkBlocked:
                continue
            raise DestinationNetworkBlocked("Network guard did not deny an operation")
