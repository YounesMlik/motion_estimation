from collections.abc import AsyncGenerator, AsyncIterator, Iterable
from contextlib import aclosing
from itertools import islice
from pathlib import Path
from typing import Protocol

import cv2
import numpy as np
from cocotb.handle import LogicArrayObject, LogicObject
from cocotb.triggers import FallingEdge, RisingEdge
from numpy.typing import NDArray

from motion_estimation.types import (
    BGR2gray,
    BGRImage,
    GrayImage,
    gray2BGR,
    parse_NDArray,
    to_async,
)
from motion_estimation.video import (
    hstack_videos_async,
    read_video_from_jpeg_frames,
    show_video_async,
)


class AXIStreamVideoDUT(Protocol):
    i_clk: LogicObject
    i_aresetn: LogicObject

    s_axis_gray8_tvalid: LogicObject
    s_axis_gray8_tready: LogicObject
    s_axis_gray8_tdata: LogicArrayObject

    m_axis_gray8_tvalid: LogicObject
    m_axis_gray8_tready: LogicObject
    m_axis_gray8_tdata: LogicArrayObject


async def process_video(
    dut: AXIStreamVideoDUT,
    frames: Iterable[NDArray[np.uint8]],
) -> AsyncGenerator[NDArray[np.uint8], None]:

    for frame in frames:
        assert frame.dtype == np.uint8
        assert len(dut.s_axis_gray8_tdata) == frame.size * 8
        assert len(dut.m_axis_gray8_tdata) == frame.size * 8

        await FallingEdge(dut.i_clk)

        dut.s_axis_gray8_tdata.value = int.from_bytes(frame.tobytes(), "little")
        dut.s_axis_gray8_tvalid.value = 1
        dut.m_axis_gray8_tready.value = 1

        sent = False
        result = None

        while not sent or result is None:
            await RisingEdge(dut.i_clk)

            if not sent and dut.s_axis_gray8_tready.value == 1:
                sent = True

            if result is None and dut.m_axis_gray8_tvalid.value == 1:
                result = int(dut.m_axis_gray8_tdata.value)

            await FallingEdge(dut.i_clk)

            if sent:
                dut.s_axis_gray8_tvalid.value = 0

            if result is not None:
                dut.m_axis_gray8_tready.value = 0

        yield (
            np.frombuffer(
                result.to_bytes(frame.size, "little"),
                dtype=np.uint8,
            )
            .reshape(frame.shape)
            .copy()
        )


async def render(
    dut: AXIStreamVideoDUT,
    video: Iterable[BGRImage],
    *,
    skip: int = 100,
) -> AsyncIterator[BGRImage]:

    frames = (GrayImage(BGR2gray(frame)) for frame in islice(video, skip, None))

    async with aclosing(process_video(dut, frames)) as results:
        index = skip

        async for frame in results:
            index += 1
            print(f"Processed frame {index}", flush=True)
            yield gray2BGR(GrayImage(frame))


# async def render(
#     dut: AXIStreamVideoDUT,
#     folder_path: str | Path,
#     *,
#     fps: int = 30,
#     title: str = "Motion detection",
# ) -> None:
#     frames = map(BGR2gray, read_video_from_jpeg_frames(folder_path))

#     async with aclosing(process_video(dut, frames)) as results:
#         await show_video_async(
#             (gray2BGR(GrayImage(frame)) async for frame in results),
#             fps=fps,
#             title=title,
#         )
