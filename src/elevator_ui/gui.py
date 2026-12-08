import dearpygui.dearpygui as dpg
from cocotb.types import Array, Range

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs

FLOORS = 4


class dearpyguiUI:
    def destroy(self) -> None:
        dpg.destroy_context()

    def is_running(self) -> bool:
        return dpg.is_dearpygui_running()


class ElevatorUI(dearpyguiUI):
    def __init__(self) -> None:
        self.buttons: dict[tuple[str, int], str] = {}

    def get_inputs(self) -> ElevatorInputs:
        masks = {"up": 0, "down": 0, "cabin": 0}

        for (direction, floor), tag in self.buttons.items():
            if dpg.is_item_active(tag + "_btn"):
                masks[direction] = set_request(masks[direction], floor)

        return ElevatorInputs(
            hall_up_raw=masks["up"],
            hall_down_raw=masks["down"],
            cabin_raw=masks["cabin"],
        )

    def update_display(
        self, input_state: ElevatorInputs, output_state: ElevatorOutputs
    ) -> None:
        dpg.set_value("current_floor", f"{output_state.current_floor}")

        outputs = {
            "up": output_state.hall_up_requests,
            "down": output_state.hall_down_requests,
            "cabin": output_state.cabin_requests,
        }

        for (direction, floor), tag in self.buttons.items():
            dpg.set_value(tag + "_disp", is_requested(outputs[direction], floor))

        dpg.set_value("hall_up", f"{output_state.hall_up_requests:04b}")
        dpg.set_value("hall_down", f"{output_state.hall_down_requests:04b}")
        dpg.set_value("cabin", f"{output_state.cabin_requests:04b}")

        dpg.set_value("target_floor", f"{output_state.target_floor}")

        dpg.set_value(
            "simulation_step_counter",
            str(output_state.simulation_step_counter),
        )

    def build(self) -> None:
        with dpg.window(label="Elevator Debugger", width=450, height=350):  # pyright: ignore[reportGeneralTypeIssues]
            dpg.add_text("ELEVATOR SIMULATION")
            dpg.add_separator()

            with dpg.table(header_row=True):  # pyright: ignore[reportGeneralTypeIssues]
                for column in ("Hall UP", "Floor", "Hall DOWN", "Cabin"):
                    dpg.add_table_column(label=column)

                for floor in reversed(range(FLOORS)):
                    with dpg.table_row():  # pyright: ignore[reportGeneralTypeIssues]
                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            dpg.add_text(f"FLOOR {floor}")

                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            if floor < 3:
                                self.add_request_button("up", floor, "UP")

                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            if floor > 0:
                                self.add_request_button("down", floor, "DOWN")

                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            self.add_request_button("cabin", floor, f"F{floor}")

            dpg.add_separator()
            dpg.add_text("REQUEST STATE")

            for key in ("hall_up", "hall_down", "cabin"):
                with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
                    dpg.add_text(f"{key}:")
                    dpg.add_text("0000", tag=key)

            with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
                dpg.add_text("target floor: ")
                dpg.add_text("0", tag="target_floor")

            with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
                dpg.add_text("current floor: ")
                dpg.add_text("0", tag="current_floor")

            dpg.add_text("SIMULATION CONTROLS")

            dpg.add_text("0", tag="simulation_step_counter")

    def add_request_button(self, direction: str, floor: int, label: str) -> None:
        tag = f"{direction}_{floor}"
        self.buttons[(direction, floor)] = tag

        with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
            dpg.add_checkbox(
                tag=tag + "_disp",
                default_value=False,
                enabled=False,
            )
            dpg.add_button(label=label, tag=tag + "_btn")

    def setup(self) -> None:
        dpg.create_context()
        self.build()

        dpg.create_viewport(
            title="Elevator Debugger",
            width=470,
            height=390,
        )

        dpg.setup_dearpygui()
        dpg.show_viewport()

    def render(
        self,
        input_state: ElevatorInputs,
        output_state: ElevatorOutputs,
    ) -> None:
        self.update_display(input_state, output_state)
        dpg.render_dearpygui_frame()


def is_requested(requests: int, floor: int) -> bool:
    return bool(requests & (1 << floor))


def set_request(requests: int, floor: int) -> int:
    return requests | (1 << floor)


def clear_request(requests: int, floor: int) -> int:
    return requests & ~(1 << floor)
