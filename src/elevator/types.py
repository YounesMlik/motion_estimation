from typing import Protocol

FLOORS = 4
FLOOR_HEIGHT_TOLERANCE = 0.1
DOOR_OPENING_TOLERANCE = 0.1


class RequestManager(Protocol):
    def step(
        self,
        hall_up_inputs: list[bool],
        hall_down_inputs: list[bool],
        cabin_inputs: list[bool],
        floor_sensor: float,
        is_at_floor: bool,
    ) -> tuple[list[bool], list[bool], list[bool]]: ...


class Scheduler(Protocol):
    def step(
        self,
        hall_up_requests: list[bool],
        hall_down_requests: list[bool],
        cabin_requests: list[bool],
        current_floor: int,
    ) -> int: ...


class DoorController(Protocol):
    def step(self, door_sensor: float): ...


class DriveController(Protocol):
    def step(self): ...
