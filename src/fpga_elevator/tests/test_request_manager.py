from cocotb import test
from cocotb.clock import Clock
from cocotb.handle import LogicArrayObject
from cocotb.triggers import FallingEdge, RisingEdge, Timer

FLOORS = 4


def set_array(signal: LogicArrayObject, values: list[int]) -> None:
    signal.value = "".join(str(value) for value in values)


def read_array(signal: LogicArrayObject) -> list[int]:
    return [int(bit) for bit in signal.value]


def set_inputs(
    dut,
    *,
    hall_up_events=None,
    hall_down_events=None,
    cabin_events=None,
    hall_up_clear=None,
    hall_down_clear=None,
    cabin_clear=None,
) -> None:
    set_array(dut.hall_up_events, hall_up_events or [0] * FLOORS)
    set_array(dut.hall_down_events, hall_down_events or [0] * FLOORS)
    set_array(dut.cabin_events, cabin_events or [0] * FLOORS)

    set_array(dut.hall_up_clear, hall_up_clear or [0] * FLOORS)
    set_array(dut.hall_down_clear, hall_down_clear or [0] * FLOORS)
    set_array(dut.cabin_clear, cabin_clear or [0] * FLOORS)


def check_requests(
    dut,
    *,
    hall_up=None,
    hall_down=None,
    cabin=None,
) -> None:
    assert read_array(dut.hall_up_requests) == (
        hall_up if hall_up is not None else [0] * FLOORS
    )

    assert read_array(dut.hall_down_requests) == (
        hall_down if hall_down is not None else [0] * FLOORS
    )

    assert read_array(dut.cabin_requests) == (
        cabin if cabin is not None else [0] * FLOORS
    )


async def cycle(dut) -> None:
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")


@test(timeout_time=100000, timeout_unit="ns")
async def test_request_manager(dut):
    dut.rst.value = 1
    dut.clk.value = 0

    set_inputs(dut)

    clock = Clock(dut.clk, 10, unit="ns")
    clock.start()

    await Timer(1, unit="ns")
    check_requests(dut)

    await FallingEdge(dut.clk)
    dut.rst.value = 0

    # 1. Events set requests.
    set_inputs(
        dut,
        hall_up_events=[1, 0, 0, 0],
        hall_down_events=[0, 1, 0, 0],
        cabin_events=[0, 0, 1, 0],
    )

    await cycle(dut)

    check_requests(
        dut,
        hall_up=[1, 0, 0, 0],
        hall_down=[0, 1, 0, 0],
        cabin=[0, 0, 1, 0],
    )

    # 2. Requests persist without new events.
    set_inputs(dut)
    await cycle(dut)

    check_requests(
        dut,
        hall_up=[1, 0, 0, 0],
        hall_down=[0, 1, 0, 0],
        cabin=[0, 0, 1, 0],
    )

    # 3. Clear only the selected requests.
    set_inputs(
        dut,
        hall_up_clear=[1, 0, 0, 0],
        cabin_clear=[0, 0, 1, 0],
    )
    await cycle(dut)

    check_requests(
        dut,
        hall_up=[0, 0, 0, 0],
        hall_down=[0, 1, 0, 0],
        cabin=[0, 0, 0, 0],
    )

    # 4. An event takes priority over a simultaneous clear.
    set_inputs(
        dut,
        hall_down_events=[0, 1, 0, 0],
        hall_down_clear=[0, 1, 0, 0],
    )
    await cycle(dut)

    check_requests(
        dut,
        hall_up=[0, 0, 0, 0],
        hall_down=[0, 1, 0, 0],
        cabin=[0, 0, 0, 0],
    )

    # 5. Multiple requests can be set simultaneously.
    set_inputs(
        dut,
        hall_up_events=[0, 0, 1, 1],
        hall_down_events=[1, 0, 0, 0],
        cabin_events=[0, 1, 0, 1],
    )
    await cycle(dut)

    check_requests(
        dut,
        hall_up=[0, 0, 1, 1],
        hall_down=[1, 1, 0, 0],
        cabin=[0, 1, 0, 1],
    )

    # 6. Reset clears all pending requests.
    await FallingEdge(dut.clk)
    dut.rst.value = 1

    await Timer(1, unit="ns")

    check_requests(dut)

    clock.stop()
