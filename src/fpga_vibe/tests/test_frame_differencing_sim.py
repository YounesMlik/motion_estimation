from itertools import islice
from pathlib import Path

import cocotb
import cv2
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, Timer

from fpga_vibe.process_video import AXIStreamVideoDUT, render
from motion_estimation.types import to_async
from motion_estimation.video import (
    hstack_videos_async,
    read_video,
    read_video_from_jpeg_frames,
    resize_video,
    resize_video_async,
    show_video_async,
)


@cocotb.test()
async def test_motion_detection(dut: AXIStreamVideoDUT):
    dut.i_aresetn.value = 0
    dut.s_axis_gray8_tvalid.value = 0
    dut.m_axis_gray8_tready.value = 0

    cocotb.start_soon(Clock(dut.i_clk, 1, unit="ns", impl="gpi").start())

    await ClockCycles(dut.i_clk, 5)
    await FallingEdge(dut.i_clk)

    dut.i_aresetn.value = 1

    
    # await ClockCycles(dut.i_clk, 100_000)

    await Timer(1_000_000, unit="ns")

    # for _ in range(100_000):
    #     await RisingEdge(dut.i_clk)


    # video = read_video_from_jpeg_frames("../../../data/sofa/input")
    # # video = read_video("../../../data/Sintel_360_10s_1MB.mp4")
    # video = islice(video, 100, None)
    # video = resize_video(video, 100, 100)

    # await show_video_async(
    #     resize_video_async(
    #         hstack_videos_async(
    #             to_async(video),
    #             render(dut, video),
    #         ),
    #         800,
    #         400,
    #     ),
    #     fps=None,
    #     title="FPGA Motion Detection",
    # )
