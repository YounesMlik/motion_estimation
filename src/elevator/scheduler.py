from enum import Enum, auto


class Direction(Enum):
    DOWN = auto()
    UP = auto()


class LoopingScheduler:
    def __init__(self) -> None:
        self.direction = Direction.UP

    def step(
        self,
        hall_up_requests: list[bool],
        hall_down_requests: list[bool],
        cabin_requests: list[bool],
        current_floor: int,
    ) -> int:
        requests = [
            up | down | cabin
            for up, down, cabin in zip(
                hall_up_requests, hall_down_requests, cabin_requests
            )
        ]

        floors = [floor for floor, requested in enumerate(requests) if requested]

        if self.direction == Direction.UP:
            requests_ahead = [floor for floor in floors if floor > current_floor]

            if requests_ahead != []:
                target_floor = min(requests_ahead)
            else:
                self.direction = Direction.DOWN
                target_floor = max(floors, default=current_floor)

        else:
            requests_ahead = [floor for floor in floors if floor < current_floor]

            if requests_ahead != []:
                target_floor = max(requests_ahead)
            else:
                self.direction = Direction.UP
                target_floor = min(floors, default=current_floor)

        return target_floor


class ClosestScheduler:
    def __init__(self) -> None:
        pass

    def step(
        self,
        hall_up_requests: list[bool],
        hall_down_requests: list[bool],
        cabin_requests: list[bool],
        current_floor: int,
    ) -> int:
        requests = [
            a | b | c
            for a, b, c in zip(hall_up_requests, hall_down_requests, cabin_requests)
        ]

        target_floor = min(
            (floor + 1 for floor, requested in enumerate(requests) if requested),
            key=lambda floor: abs(floor - current_floor),
            default=current_floor,
        )

        return target_floor
