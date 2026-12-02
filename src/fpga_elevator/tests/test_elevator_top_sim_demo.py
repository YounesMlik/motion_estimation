import os
import time

import cocotb
from cocotb.triggers import Timer

from elevator_ui.input_manager import InputManager
from simulation_helpers.shared_channel import SharedChannel


@cocotb.test()
async def test_elevator_top(dut):
    with (
        SharedChannel.attach(os.environ["ELEVATOR_INPUT_PATH"], 3) as inputs,
        SharedChannel.attach(os.environ["ELEVATOR_OUTPUT_PATH"], 3) as outputs,
        SharedChannel.attach(os.environ["ELEVATOR_STOP_PATH"], 1) as stop,
    ):
        manager = InputManager(inputs, outputs)

        while not stop.read()[0]:
            manager.update()

            # Advance simulator time, then yield real CPU time
            # to the GUI process.
            await Timer(1, unit="ns")
            time.sleep(0.01)
