import os

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, ReadOnly, RisingEdge

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs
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

        input_state = inputs.read()
        while not input_state.simulation_stop:
            # Read GUI inputs and drive VHDL before the next rising edge.

            await FallingEdge(dut.clk)

            input_state = inputs.read()

            dut.hall_up_raw.value = input_state.hall_up_raw
            dut.hall_down_raw.value = input_state.hall_down_raw
            dut.cabin_raw.value = input_state.cabin_raw

            # Let VHDL process the inputs.
            await RisingEdge(dut.clk)
            await ReadOnly()

            outputs.write(
                ElevatorOutputs(
                    simulation_step_counter=outputs.read().simulation_step_counter + 1,
                    hall_up_requests=int(dut.hall_up_requests.value),
                    hall_down_requests=int(dut.hall_down_requests.value),
                    cabin_requests=int(dut.cabin_requests.value),
                )
            )
