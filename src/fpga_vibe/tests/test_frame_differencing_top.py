import cocotb
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

from fpga_vibe.process_video import process_video


@cocotb.test(timeout_time=10, timeout_unit="us")
async def test_frame_differencing(dut):
    dut.i_aresetn.value = 0
    dut.s_axis_gray8_tvalid.value = 0
    dut.m_axis_gray8_tready.value = 0

    cocotb.start_soon(Clock(dut.i_clk, 10, unit="ns").start())

    await ClockCycles(dut.i_clk, 5)
    await FallingEdge(dut.i_clk)
    dut.i_aresetn.value = 1

    frames = [
        np.full((5, 5), 10, dtype=np.uint8),
        np.full((5, 5), 30, dtype=np.uint8),
        np.full((5, 5), 15, dtype=np.uint8),
    ]

    expected = iter([
        np.zeros_like(frames[0]),
        np.full((5, 5), 20, dtype=np.uint8),
        np.full((5, 5), 15, dtype=np.uint8),
    ])

    async for result in process_video(dut, frames):
        np.testing.assert_array_equal(result, next(expected))

    assert next(expected, None) is None

