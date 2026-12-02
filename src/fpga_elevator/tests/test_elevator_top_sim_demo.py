import os
import time

import cocotb
from cocotb.triggers import Timer

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs
from elevator_ui.input_manager import InputManager
from simulation_helpers.shared_channel import SharedChannel


@cocotb.test()
async def test_elevator_top(dut):
    with (
        SharedChannel.attach(
            os.environ["ELEVATOR_INPUT_PATH"], ElevatorInputs
        ) as inputs,
        SharedChannel.attach(
            os.environ["ELEVATOR_OUTPUT_PATH"], ElevatorOutputs
        ) as outputs,
    ):
        manager = InputManager(inputs, outputs)

        while True:
            manager.update()

            # Advance simulator time, then yield real CPU time
            # to the GUI process.
            await Timer(1, unit="ns")
            time.sleep(0.01)
