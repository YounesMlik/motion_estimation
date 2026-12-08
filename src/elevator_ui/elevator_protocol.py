import ctypes
from copy import copy
from enum import IntEnum
from typing import TYPE_CHECKING, Any, Never, Self, dataclass_transform


class _StrictStructure:
    if TYPE_CHECKING:

        def __getattr__(self, name: Never) -> Never: ...


@dataclass_transform(frozen_default=False)
class StrictStructure(_StrictStructure, ctypes.Structure):
    def replace(self, **changes: Any) -> Self:
        return replace(self, **changes)


class ElevatorInputs(StrictStructure):
    simulation_stop: bool = False

    hall_up_raw: int = 0
    hall_down_raw: int = 0
    cabin_raw: int = 0

    _fields_ = [
        ("simulation_stop", ctypes.c_bool),
        ("hall_up_raw", ctypes.c_uint8),
        ("hall_down_raw", ctypes.c_uint8),
        ("cabin_raw", ctypes.c_uint8),
    ]


class ElevatorOutputs(StrictStructure):
    simulation_step_counter: int = 0

    current_floor: int = 0

    hall_up_requests: int = 0
    hall_down_requests: int = 0
    cabin_requests: int = 0
    target_floor: int = 0

    _fields_ = [
        ("simulation_step_counter", ctypes.c_uint64),
        ("current_floor", ctypes.c_uint8),
        ("hall_up_requests", ctypes.c_uint8),
        ("hall_down_requests", ctypes.c_uint8),
        ("cabin_requests", ctypes.c_uint8),
        ("target_floor", ctypes.c_uint8),
    ]


class Direction(IntEnum):
    IDLE = 0
    UP = 1
    DOWN = 2


def replace[T](obj: T, **changes: Any) -> T:
    result = copy(obj)

    for name, value in changes.items():
        setattr(result, name, value)

    return result
