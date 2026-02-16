from __future__ import annotations
from dataclasses import dataclass
from typing import Optional, Callable
import time


class SafetyViolation(Exception):
    """Raised when a safety rule is violated."""
    pass


@dataclass
class SafetyState:
    enabled: bool = True
    e_stopped: bool = False
    last_heartbeat_ts: float = 0.0
    reason: Optional[str] = None


class RoboSafety:
    """
    Minimal safety supervisor (MVP):
    - Software E-Stop
    - Heartbeat watchdog
    """

    def __init__(
        self,
        heartbeat_timeout_s: float = 1.0,
        on_stop: Optional[Callable[[str], None]] = None,
    ) -> None:
        self.heartbeat_timeout_s = float(heartbeat_timeout_s)
        self.on_stop = on_stop
        self.state = SafetyState(last_heartbeat_ts=time.time())

    def heartbeat(self) -> None:
        self.state.last_heartbeat_ts = time.time()

    def estop(self, reason: str = "E-STOP") -> None:
        self.state.e_stopped = True
        self.state.reason = reason
        if self.on_stop:
            self.on_stop(reason)

    def reset_estop(self) -> None:
        self.state.e_stopped = False
        self.state.reason = None
        self.heartbeat()

    def check(self) -> None:
        """
        Call this frequently inside robot control loop.
        Raises SafetyViolation if unsafe.
        """
        if not self.state.enabled:
            return

        if self.state.e_stopped:
            raise SafetyViolation(self.state.reason or "E-STOP")

        now = time.time()
        if (now - self.state.last_heartbeat_ts) > self.heartbeat_timeout_s:
            self.estop("WATCHDOG_TIMEOUT")
            raise SafetyViolation("WATCHDOG_TIMEOUT")
