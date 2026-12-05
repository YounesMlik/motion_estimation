import ctypes
from typing import Never

class _StrictStructure:
    def __getattr__(self, name: Never) -> Never: ...

class ElevatorInputs(_StrictStructure, ctypes.Structure):
    simulation_stop: bool

    hall_up_raw: int
    hall_down_raw: int
    cabin_raw: int
    current_floor: int

    def __init__(
        self,
        simulation_stop: bool = False,
        hall_up_raw: int = 0,
        hall_down_raw: int = 0,
        cabin_raw: int = 0,
        current_floor: int = 0,
    ) -> None: ...

class ElevatorOutputs(_StrictStructure, ctypes.Structure):
    simulation_step_counter: int

    hall_up_requests: int
    hall_down_requests: int
    cabin_requests: int
    target_floor: int

    def __init__(
        self,
        simulation_step_counter: int = 0,
        hall_up_requests: int = 0,
        hall_down_requests: int = 0,
        cabin_requests: int = 0,
        target_floor: int = 0,
    ) -> None: ...
