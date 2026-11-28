from elevator.scheduler import ClosestScheduler
from elevator.types import (
    DOOR_OPENING_TOLERANCE,
    FLOOR_HEIGHT_TOLERANCE,
    FLOORS,
    DoorController,
    DriveController,
    RequestManager,
    Scheduler,
)


class SimpleRequestManager:
    hall_up_requests: list[bool]
    hall_down_requests: list[bool]
    cabin_requests: list[bool]

    def __init__(self) -> None:
        self.hall_up_requests = [False] * FLOORS
        self.hall_down_requests = [False] * FLOORS
        self.cabin_requests = [False] * FLOORS

    def step(
        self,
        hall_up_inputs: list[bool],
        hall_down_inputs: list[bool],
        cabin_inputs: list[bool],
        floor_sensor: float,
        is_at_floor: bool,
    ) -> tuple[list[bool], list[bool], list[bool]]:
        # Clear requests at the currently served floor.
        if is_at_floor:
            current_floor = int(floor_sensor)

            if 0 <= current_floor < FLOORS:
                self.hall_up_requests[current_floor] = False
                self.hall_down_requests[current_floor] = False
                self.cabin_requests[current_floor] = False

        # Register new requests.
        for i in range(FLOORS):
            self.hall_up_requests[i] |= hall_up_inputs[i]
            self.hall_down_requests[i] |= hall_down_inputs[i]
            self.cabin_requests[i] |= cabin_inputs[i]

        return (
            self.hall_up_requests,
            self.hall_down_requests,
            self.cabin_requests,
        )


class SimpleDriveController:
    def step(self): ...


class ElevatorController:
    request_manager: RequestManager
    scheduler: Scheduler
    door_controller: DoorController
    drive_controller: DriveController

    def __init__(self, input_manager: RequestManager, scheduler: Scheduler) -> None:
        self.request_manager = (
            input_manager if input_manager is not None else SimpleRequestManager()
        )
        self.scheduler = scheduler if scheduler is not None else ClosestScheduler()

    def step(
        self,
        hall_up_inputs: list[bool],
        hall_down_inputs: list[bool],
        cabin_inputs: list[bool],
        floor_sensor: float,
        is_at_floor: bool,
        door_sensor: float,
        # is_emergency: bool,
    ):
        current_floor = int(floor_sensor)
        is_at_floor = abs(floor_sensor - current_floor) < FLOOR_HEIGHT_TOLERANCE
        door_is_open = abs(door_sensor - int(door_sensor)) < DOOR_OPENING_TOLERANCE

        # if is_emergency:  # if emergency, drop people as close as possible
        #     current_floor = int(floor_sensor)
        #     target_floor = current_floor
        #     return target_floor

        hall_up_requests, hall_down_requests, cabin_requests = self.request_manager.step(
            hall_up_inputs,
            hall_down_inputs,
            cabin_inputs,
            floor_sensor,
            is_at_floor,
        )

        target_floor = self.scheduler.step(
            hall_up_requests,
            hall_down_requests,
            cabin_requests,
            current_floor,
        )

        return target_floor
