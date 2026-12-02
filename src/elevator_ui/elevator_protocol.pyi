import ctypes
from typing import Never

class _StrictStructure:
    def __getattr__(self, name: Never) -> Never: ...

class ElevatorInputs(_StrictStructure, ctypes.Structure):
    stop_simulation: bool
    hall_up_raw: int
    hall_down_raw: int
    cabin_raw: int

    def __init__(
        self,
        stop_simulation: bool = False,
        hall_up_raw: int = 0,
        hall_down_raw: int = 0,
        cabin_raw: int = 0,
    ) -> None: ...

class ElevatorOutputs(_StrictStructure, ctypes.Structure):
    hall_up_requests: int
    hall_down_requests: int
    cabin_requests: int

    def __init__(
        self,
        hall_up_requests: int = 0,
        hall_down_requests: int = 0,
        cabin_requests: int = 0,
    ) -> None: ...
