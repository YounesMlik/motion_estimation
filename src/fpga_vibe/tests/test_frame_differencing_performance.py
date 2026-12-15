from contextlib import aclosing
from itertools import islice
from pathlib import Path
from time import perf_counter

import cocotb
import cv2
import numpy as np
from cocotb.clock import Clock
from cocotb.triggers import ClockCycles, FallingEdge, RisingEdge, Timer

from fpga_vibe.process_video import AXIStreamVideoDUT, process_video, render
from motion_estimation.types import BGR2gray, to_async
from motion_estimation.video import (
    hstack_videos_async,
    read_video,
    read_video_from_jpeg_frames,
    resize_video,
    resize_video_async,
    show_video_async,
)


@cocotb.test()
async def test_frame_differencing_performance(
    dut: AXIStreamVideoDUT,
):
    frames = list(
        map(
            BGR2gray,
            islice(
                resize_video(
                    read_video_from_jpeg_frames("../../../data/sofa/input"),
                    320,
                    240,
                ),
                100,
                128,
            ),
        )
    )

    dut.i_aresetn.value = 0
    dut.s_axis_gray8_tvalid.value = 0
    dut.m_axis_gray8_tready.value = 0

    cocotb.start_soon(
        Clock(
            dut.i_clk,
            1,
            unit="ns",
            impl="gpi",
        ).start()
    )

    await ClockCycles(dut.i_clk, 5)
    await FallingEdge(dut.i_clk)

    dut.i_aresetn.value = 1

    start = perf_counter()
    count = 0
    pixels = 0

    async with aclosing(process_video(dut, frames)) as results:
        async for frame in results:
            count += 1
            pixels += frame.size

    elapsed = perf_counter() - start

    print(f"Frames:       {count}")
    print(f"Pixels:       {pixels:,}")
    print(f"Elapsed:      {elapsed:.3f} s")
    print(f"FPS:          {count / elapsed:.3f}")
    print(f"Pixels/s:     {pixels / elapsed:,.0f}")
    print(f"Time/frame:   {elapsed / count:.3f} s")
