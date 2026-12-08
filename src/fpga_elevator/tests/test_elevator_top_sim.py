import os
from dataclasses import dataclass
from typing import Protocol

import cocotb
from cocotb.clock import Clock
from cocotb.handle import LogicObject
from cocotb.triggers import ClockCycles, FallingEdge, ReadOnly

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs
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


@dataclass(slots=True)
class DUTState:
    hall_up_raw: int
    hall_down_raw: int
    cabin_raw: int
    hall_up_requests: int
    hall_down_requests: int
    cabin_requests: int
    current_floor: int
    target_floor: int

    def __init__(self, dut: ElevatorDUT) -> None:
        self.hall_up_raw = reverse_bits(int(dut.hall_up_raw.value))
        self.hall_down_raw = reverse_bits(int(dut.hall_down_raw.value))
        self.cabin_raw = reverse_bits(int(dut.cabin_raw.value))

        self.hall_up_requests = reverse_bits(int(dut.hall_up_requests.value))
        self.hall_down_requests = reverse_bits(int(dut.hall_down_requests.value))
        self.cabin_requests = reverse_bits(int(dut.cabin_requests.value))

        self.current_floor = int(dut.current_floor)
        self.target_floor = int(dut.target_floor.value)

    def set_dut(self, dut: ElevatorDUT) -> None:
        dut.hall_up_raw.value = reverse_bits(self.hall_up_raw)
        dut.hall_down_raw.value = reverse_bits(self.hall_down_raw)
        dut.cabin_raw.value = reverse_bits(self.cabin_raw)

        dut.hall_up_requests.value = reverse_bits(self.hall_up_requests)
        dut.hall_down_requests.value = reverse_bits(self.hall_down_requests)
        dut.cabin_requests.value = reverse_bits(self.cabin_requests)

        dut.current_floor.value = self.current_floor
        dut.target_floor.value = self.target_floor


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

        clock = Clock(dut.clk, 10, unit="ns")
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

    def drive(self, dut: ElevatorDUT) -> None:
        dut.current_floor.value = self.current_floor

    def update(self, target_floor: int) -> None:
        self.current_floor = target_floor


async def simulation_step(
    dut: ElevatorDUT,
    input_state: ElevatorInputs,
    output_channel: SharedChannel[ElevatorOutputs],
    plant: ElevatorPlant,
):
    await FallingEdge(dut.clk)

    drive_from_inputs(dut, input_state)

    plant.drive(dut)

    await ClockCycles(dut.clk, SUB_TICKS_PER_TICK, rising=True)
    await ReadOnly()

    plant.update(int(dut.target_floor.value))

    old_output_state = output_channel.read()
    new_output_state = collect_outputs(dut, old_output_state, plant)

    output_channel.write(new_output_state)


def collect_outputs(
    dut: ElevatorDUT,
    old_output_state: ElevatorOutputs,
    plant: ElevatorPlant,
) -> ElevatorOutputs:
    return ElevatorOutputs(
        simulation_step_counter=old_output_state.simulation_step_counter
        + SUB_TICKS_PER_TICK,
        hall_up_requests=reverse_bits(int(dut.hall_up_requests.value)),
        hall_down_requests=reverse_bits(int(dut.hall_down_requests.value)),
        cabin_requests=reverse_bits(int(dut.cabin_requests.value)),
        target_floor=int(dut.target_floor.value),
        current_floor=int(plant.current_floor),
    )


def drive_from_inputs(dut: ElevatorDUT, inputs: ElevatorInputs) -> None:
    dut.hall_up_raw.value = reverse_bits(inputs.hall_up_raw)
    dut.hall_down_raw.value = reverse_bits(inputs.hall_down_raw)
    dut.cabin_raw.value = reverse_bits(inputs.cabin_raw)


def reverse_bits(value: int, length: int = FLOORS) -> int:
    result = 0
    for _ in range(length):
        result = (result << 1) | (value & 1)
        value >>= 1
    return result
