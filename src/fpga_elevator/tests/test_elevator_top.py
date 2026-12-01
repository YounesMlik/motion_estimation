import math

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge

FLOORS = 4
DEBOUNCE_CYCLES = 50 + 1


def encode_requests(*floors: int) -> int:
    """Encode zero-based floor indices into a 4-bit request vector."""

    value = 0
    for floor in floors:
        value |= 1 << floor
    return value


def read_requests(signal) -> int:
    return int(signal.value)


async def wait_cycles(clk, cycles: int) -> None:
    for _ in range(cycles):
        await RisingEdge(clk)


async def press_button(dut, signal, floor: int) -> None:
    """Hold a button until its debounced event has been generated."""
    value = int(signal.value)
    signal.value = value | (1 << floor)
    await wait_cycles(dut.clk, DEBOUNCE_CYCLES + 3)


async def release_button(dut, signal, floor: int) -> None:
    value = int(signal.value)
    signal.value = value & ~(1 << floor)
    await wait_cycles(dut.clk, DEBOUNCE_CYCLES + 3)


@cocotb.test()
async def test_elevator_top(dut):
    dut.hall_up_raw.value = 0
    dut.hall_down_raw.value = 0
    dut.cabin_raw.value = 0
    dut.rst.value = 1

    clock = Clock(dut.clk, 10, unit="ns")
    cocotb.start_soon(clock.start())

    await wait_cycles(dut.clk, 2)
    dut.rst.value = 0
    await wait_cycles(dut.clk, 2)

    # Reset should clear every request.
    assert read_requests(dut.hall_up_requests) == 0
    assert read_requests(dut.hall_down_requests) == 0
    assert read_requests(dut.cabin_requests) == 0

    # Press UP at floor 1 (index 0).
    await press_button(dut, dut.hall_up_raw, 0)

    print(encode_requests(0))

    assert read_requests(dut.hall_up_requests) == encode_requests(0)
    assert read_requests(dut.hall_down_requests) == 0
    assert read_requests(dut.cabin_requests) == 0

    # Releasing the button must not clear the latched request.
    await release_button(dut, dut.hall_up_raw, 0)

    assert read_requests(dut.hall_up_requests) == encode_requests(0)

    # Press DOWN at floor 3 (index 2).
    await press_button(dut, dut.hall_down_raw, 2)

    assert read_requests(dut.hall_up_requests) == encode_requests(0)
    assert read_requests(dut.hall_down_requests) == encode_requests(2)

    # Press cabin button at floor 4 (index 3).
    await press_button(dut, dut.cabin_raw, 3)

    assert read_requests(dut.hall_up_requests) == encode_requests(0)
    assert read_requests(dut.hall_down_requests) == encode_requests(2)
    assert read_requests(dut.cabin_requests) == encode_requests(3)

    # Multiple requests of the same type must coexist.
    await press_button(dut, dut.hall_up_raw, 1)

    assert read_requests(dut.hall_up_requests) == encode_requests(0, 1)

    # Reset should clear all latched requests.
    dut.rst.value = 1
    await wait_cycles(dut.clk, 2)
    dut.rst.value = 0
    await wait_cycles(dut.clk, 2)

    assert read_requests(dut.hall_up_requests) == 0
    assert read_requests(dut.hall_down_requests) == 0
    assert read_requests(dut.cabin_requests) == 0
