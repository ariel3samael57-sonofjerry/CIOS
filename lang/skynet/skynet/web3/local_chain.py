"""Minimal in-process mock local chain for Skynet unit tests."""

from __future__ import annotations

import itertools
import threading
from typing import Any, Callable, Dict

_address_counter = itertools.count(1)


class LocalChain:
    """Mock local EVM-compatible chain used by unit tests."""

    def __init__(self) -> None:
        self._running = False
        self._contracts: Dict[str, Dict[str, Callable[..., Any]]] = {}
        self._lock = threading.Lock()

    def start(self) -> None:
        with self._lock:
            self._running = True

    def stop(self) -> None:
        with self._lock:
            self._running = False
            self._contracts.clear()

    @property
    def is_running(self) -> bool:
        with self._lock:
            return self._running

    def deploy_contract(self, functions: Dict[str, Callable[..., Any]]) -> str:
        with self._lock:
            if not self._running:
                raise RuntimeError("local chain is not running")
            address = "0x" + format(next(_address_counter), "040x")
            self._contracts[address] = dict(functions)
            return address

    def call(self, address: str, func_name: str, *args: Any, **kwargs: Any) -> Any:
        with self._lock:
            if not self._running:
                raise RuntimeError("local chain is not running")
            functions = self._contracts.get(address)
            if functions is None:
                raise KeyError(f"unknown contract: {address}")
            func = functions.get(func_name)
            if func is None:
                raise KeyError(f"unknown function: {func_name}")
        return func(*args, **kwargs)

    def deploy_and_call(
        self,
        functions: Dict[str, Callable[..., Any]],
        func_name: str,
        *args: Any,
        **kwargs: Any,
    ) -> Any:
        address = self.deploy_contract(functions)
        return self.call(address, func_name, *args, **kwargs)
