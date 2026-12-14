
from pathlib import Path

import cocotb
import cv2
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge

from fpga_vibe.process_video import AXIStreamVideoDUT, render
from motion_estimation.types import to_async
from motion_estimation.video import (
    hstack_videos_async,
    read_video,
    read_video_from_jpeg_frames,
    resize_video,
    show_video_async,
)

# @cocotb.test(timeout_time=10, timeout_unit="us")
# async def test_frame_differencing(dut):
#     dut.i_aresetn.value = 0
#     dut.s_axis_gray8_tvalid.value = 0
#     dut.m_axis_gray8_tready.value = 0

#     cocotb.start_soon(Clock(dut.i_clk, 10, unit="ns").start())

#     await ClockCycles(dut.i_clk, 5)
#     await FallingEdge(dut.i_clk)
#     dut.i_aresetn.value = 1

#     frames = [
#         np.full((5, 5), 10, dtype=np.uint8),
#         np.full((5, 5), 30, dtype=np.uint8),
#         np.full((5, 5), 15, dtype=np.uint8),
#     ]

#     expected = iter([
#         np.zeros_like(frames[0]),
#         np.full((5, 5), 20, dtype=np.uint8),
#         np.full((5, 5), 15, dtype=np.uint8),
#     ])

#     async for result in process_video(dut, frames):
#         np.testing.assert_array_equal(result, next(expected))

#     assert next(expected, None) is None


@cocotb.test()
async def test_motion_detection(dut: AXIStreamVideoDUT):
    dut.i_aresetn.value = 0
    dut.s_axis_gray8_tvalid.value = 0
    dut.m_axis_gray8_tready.value = 0

    cocotb.start_soon(Clock(dut.i_clk, 10, unit="ns").start())

    await ClockCycles(dut.i_clk, 5)
    await FallingEdge(dut.i_clk)

    dut.i_aresetn.value = 1

    print(Path("../../../data/sofa/input").resolve())

    video = read_video_from_jpeg_frames("../../../data/sofa/input")
    # video = read_video("../../../data/Sintel_360_10s_1MB.mp4")
    video = resize_video(video, 50, 50)

    await show_video_async(
        hstack_videos_async(
            to_async(video),
            render(
                dut,
                video,
                skip=100,
            ),
        ),
        fps=30,
        title="FPGA Motion Detection",
    )
