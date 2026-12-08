import os
from dataclasses import dataclass, replace
from typing import Any, Protocol, Self

import cocotb
from cocotb.clock import Clock
from cocotb.handle import LogicObject
from cocotb.triggers import ClockCycles, FallingEdge, ReadOnly

from elevator_ui.elevator_protocol import Direction, ElevatorInputs, ElevatorOutputs
from simulation_helpers.shared_channel import SharedChannel

FLOORS = 4
SUB_TICKS_PER_TICK = 1_000


class ElevatorDUT(Protocol):
    clk: LogicObject
    rst: LogicObject
    hall_up_raw: LogicObject
    hall_down_raw: LogicObject
    cabin_raw: LogicObject
    hall_up_requests: LogicObject
    hall_down_requests: LogicObject
    cabin_requests: LogicObject
    current_floor: LogicObject
    target_floor: LogicObject
    trip_direction: LogicObject
    trip_distance: LogicObject


@dataclass(slots=True, frozen=True)
class DUTState:
    hall_up_raw: int
    hall_down_raw: int
    cabin_raw: int
    hall_up_requests: int
    hall_down_requests: int
    cabin_requests: int
    current_floor: int
    target_floor: int
    trip_direction: Direction
    trip_distance: int

    @classmethod
    def from_dut(cls, dut: ElevatorDUT) -> Self:
        return cls(
            hall_up_raw=reverse_bits(int(dut.hall_up_raw.value)),
            hall_down_raw=reverse_bits(int(dut.hall_down_raw.value)),
            cabin_raw=reverse_bits(int(dut.cabin_raw.value)),
            hall_up_requests=reverse_bits(int(dut.hall_up_requests.value)),
            hall_down_requests=reverse_bits(int(dut.hall_down_requests.value)),
            cabin_requests=reverse_bits(int(dut.cabin_requests.value)),
            current_floor=int(dut.current_floor.value),
            target_floor=int(dut.target_floor.value),
            trip_direction=Direction(int(dut.trip_direction.value)),
            trip_distance=int(dut.trip_distance.value),
        )

    def set_dut(self, dut: ElevatorDUT) -> None:
        dut.hall_up_raw.value = reverse_bits(self.hall_up_raw)
        dut.hall_down_raw.value = reverse_bits(self.hall_down_raw)
        dut.cabin_raw.value = reverse_bits(self.cabin_raw)

        dut.current_floor.value = self.current_floor

    def replace(self, **changes: Any) -> Self:
        return replace(self, **changes)


@cocotb.test()
async def test_elevator_top(dut: ElevatorDUT):
    with (
        SharedChannel.attach(
            os.environ["ELEVATOR_INPUT_PATH"], ElevatorInputs
        ) as input_channel,
        SharedChannel.attach(
            os.environ["ELEVATOR_OUTPUT_PATH"], ElevatorOutputs
        ) as output_channel,
    ):
        plant = ElevatorPlant()

        dut.rst.value = 1
        dut.hall_up_raw.value = 0
        dut.hall_down_raw.value = 0
        dut.cabin_raw.value = 0

        clock = Clock(dut.clk, 10, unit="us")
        clock.start()

        await ClockCycles(dut.clk, 2)

        dut.rst.value = 0

        while True:
            input_state = input_channel.read()
            if input_state.simulation_stop:
                break

            await simulation_step(dut, input_state, output_channel, plant)


@dataclass
class ElevatorPlant:
    current_floor: int = 0

    def drive(self, dut_state: DUTState) -> DUTState:
        return dut_state.replace(
            current_floor=self.current_floor,
        )

    def update(self, dut_state: DUTState) -> None:
        match dut_state.trip_direction:
            case Direction.UP:
                self.current_floor = self.current_floor + dut_state.trip_distance
            case Direction.DOWN:
                self.current_floor = self.current_floor - dut_state.trip_distance


async def simulation_step(
    dut: ElevatorDUT,
    input_state: ElevatorInputs,
    output_channel: SharedChannel[ElevatorOutputs],
    plant: ElevatorPlant,
):
    await FallingEdge(dut.clk)

    dut_state = DUTState.from_dut(dut)

    dut_state = drive_from_inputs(dut_state, input_state)

    dut_state = plant.drive(dut_state)

    dut_state.set_dut(dut)

    await ClockCycles(dut.clk, SUB_TICKS_PER_TICK, rising=True)
    await ReadOnly()

    dut_state = DUTState.from_dut(dut)

    plant.update(dut_state)

    old_output_state = output_channel.read()
    new_output_state = collect_outputs(dut_state, old_output_state, plant)

    output_channel.write(new_output_state)


def collect_outputs(
    dut_state: DUTState,
    old_output_state: ElevatorOutputs,
    plant: ElevatorPlant,
) -> ElevatorOutputs:
    return ElevatorOutputs(
        simulation_step_counter=old_output_state.simulation_step_counter
        + SUB_TICKS_PER_TICK,
        hall_up_requests=dut_state.hall_up_requests,
        hall_down_requests=dut_state.hall_down_requests,
        cabin_requests=dut_state.cabin_requests,
        target_floor=dut_state.target_floor,
        current_floor=plant.current_floor,
    )


def drive_from_inputs(dut_state: DUTState, inputs: ElevatorInputs) -> DUTState:
    return dut_state.replace(
        hall_up_raw=inputs.hall_up_raw,
        hall_down_raw=inputs.hall_down_raw,
        cabin_raw=inputs.cabin_raw,
    )


def reverse_bits(value: int, length: int = FLOORS) -> int:
    result = 0
    for _ in range(length):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result
