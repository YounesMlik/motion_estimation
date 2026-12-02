import os

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, ReadOnly, RisingEdge

from simulation_helpers.shared_channel import SharedChannel


@cocotb.test()
async def test_elevator_top(dut):
    with (
        SharedChannel.attach(os.environ["ELEVATOR_INPUT_PATH"], 3) as inputs,
        SharedChannel.attach(os.environ["ELEVATOR_OUTPUT_PATH"], 3) as outputs,
        SharedChannel.attach(os.environ["ELEVATOR_STOP_PATH"], 1) as stop,
    ):
        dut.rst.value = 1
        dut.hall_up_raw.value = 0
        dut.hall_down_raw.value = 0
        dut.cabin_raw.value = 0

        clock = Clock(dut.clk, 10, unit="ns")
        clock.start()

        # Hold reset for two clock cycles.
        await RisingEdge(dut.clk)
        await RisingEdge(dut.clk)
        await FallingEdge(dut.clk)

        dut.rst.value = 0

        while not stop.read()[0]:
            # Read GUI inputs and drive VHDL before the next rising edge.

            await FallingEdge(dut.clk)

            hall_up, hall_down, cabin = inputs.read()

            dut.hall_up_raw.value = hall_up
            dut.hall_down_raw.value = hall_down
            dut.cabin_raw.value = cabin

            # Let VHDL process the inputs.
            await RisingEdge(dut.clk)
            await ReadOnly()

            outputs.write(
                [
                    int(dut.hall_up_requests.value),
                    int(dut.hall_down_requests.value),
                    int(dut.cabin_requests.value),
                ]
            )
