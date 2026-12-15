from collections.abc import AsyncGenerator, AsyncIterator, Iterable
from contextlib import aclosing
from typing import Protocol

import cocotb
import cv2
import numpy as np
from cocotb.handle import LogicArrayObject, LogicObject
from cocotb.triggers import FallingEdge, RisingEdge
from cocotb.types import LogicArray
from numpy.typing import NDArray

from motion_estimation.types import (
    BGR2gray,
    BGRImage,
    GrayImage,
    gray2BGR,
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

    clk = dut.i_clk

    s_data = dut.s_axis_gray8_tdata
    s_valid = dut.s_axis_gray8_tvalid
    s_ready = dut.s_axis_gray8_tready

    m_data = dut.m_axis_gray8_tdata
    m_valid = dut.m_axis_gray8_tvalid
    m_ready = dut.m_axis_gray8_tready

    async def send(frame: NDArray[np.uint8]) -> None:
        data = LogicArray.from_bytes(
            frame.tobytes(),
            byteorder="little",
        )

        await FallingEdge(clk)

        s_data.value = data
        s_valid.value = 1

        while True:
            if s_ready.value != 1:
                await RisingEdge(s_ready)

            await RisingEdge(clk)

            if s_ready.value == 1:
                break

        await FallingEdge(clk)
        s_valid.value = 0

    async def receive() -> bytes:
        await FallingEdge(clk)

        m_ready.value = 1

        while True:
            if m_valid.value != 1:
                await RisingEdge(m_valid)

            await RisingEdge(clk)

            if m_valid.value == 1:
                break

        result = m_data.value.to_bytes(
            byteorder="little",
        )

        await FallingEdge(clk)
        m_ready.value = 0

        return result

    for frame in frames:
        assert frame.dtype == np.uint8
        assert len(s_data) == frame.size * 8
        assert len(m_data) == frame.size * 8

        sender = cocotb.start_soon(send(frame))
        receiver = cocotb.start_soon(receive())

        await sender
        result = await receiver

        yield np.frombuffer(
            result,
            dtype=np.uint8,
        ).reshape(frame.shape)


async def render(
    dut: AXIStreamVideoDUT,
    video: Iterable[BGRImage],
) -> AsyncIterator[BGRImage]:

    frames = (GrayImage(BGR2gray(frame)) for frame in video)

    async with aclosing(process_video(dut, frames)) as results:
        index = 0

        async for frame in results:
            index += 1
            print(f"Processed frame {index}", flush=True)
            yield gray2BGR(GrayImage(frame))
