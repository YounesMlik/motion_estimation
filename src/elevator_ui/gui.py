import dearpygui.dearpygui as dpg

from simulation_helpers.shared_channel import SharedChannel


class ElevatorUI:
    def __init__(
        self,
        inputs: SharedChannel,
        outputs: SharedChannel,
    ) -> None:
        self.inputs = inputs
        self.outputs = outputs

        self.buttons: dict[tuple[str, int], str] = {}

    def write_inputs(self) -> None:
        masks = {"up": 0, "down": 0, "cabin": 0}

        for (direction, floor), tag in self.buttons.items():
            if dpg.is_item_active(tag + "_btn"):
                masks[direction] |= 1 << floor

        self.inputs.write(
            [
                masks["up"],
                masks["down"],
                masks["cabin"],
            ]
        )

    def read_outputs(self) -> None:
        hall_up, hall_down, cabin = self.outputs.read()
        outputs = {"up": hall_up, "down": hall_down, "cabin": cabin}

        for (direction, floor), tag in self.buttons.items():
            dpg.set_value(tag + "_disp", bool(outputs[direction] & (1 << floor)))

        dpg.set_value("hall_up", f"{hall_up:04b}")
        dpg.set_value("hall_down", f"{hall_down:04b}")
        dpg.set_value("cabin", f"{cabin:04b}")

    def build(self) -> None:
        with dpg.window(label="Elevator Debugger", width=450, height=350):  # pyright: ignore[reportGeneralTypeIssues]
            dpg.add_text("FOUR-FLOOR ELEVATOR")
            dpg.add_separator()

            with dpg.table(header_row=True):  # pyright: ignore[reportGeneralTypeIssues]
                for column in ("Hall UP", "Floor", "Hall DOWN", "Cabin"):
                    dpg.add_table_column(label=column)

                for floor in reversed(range(4)):
                    with dpg.table_row():  # pyright: ignore[reportGeneralTypeIssues]
                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            dpg.add_text(f"FLOOR {floor}")

                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            if floor < 3:
                                tag = f"up_{floor}"
                                self.buttons[("up", floor)] = tag

                                with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
                                    dpg.add_checkbox(
                                        tag=tag + "_disp",
                                        default_value=False,
                                        enabled=False,
                                    )
                                    dpg.add_button(label="UP", tag=tag + "_btn")

                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            if floor > 0:
                                tag = f"down_{floor}"
                                self.buttons[("down", floor)] = tag
                                with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
                                    dpg.add_checkbox(
                                        tag=tag + "_disp",
                                        default_value=False,
                                        enabled=False,
                                    )
                                    dpg.add_button(label="DOWN", tag=tag + "_btn")

                        with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                            tag = f"cabin_{floor}"
                            self.buttons[("cabin", floor)] = tag
                            with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
                                dpg.add_checkbox(
                                    tag=tag + "_disp",
                                    default_value=False,
                                    enabled=False,
                                )
                                dpg.add_button(label=f"F{floor}", tag=tag + "_btn")

            dpg.add_separator()
            dpg.add_text("REQUEST STATE")

            for key in ("hall_up", "hall_down", "cabin"):
                with dpg.group(horizontal=True):  # pyright: ignore[reportGeneralTypeIssues]
                    dpg.add_text(f"{key}:")
                    dpg.add_text("0000", tag=key)

    def run(self) -> None:
        dpg.create_context()

        try:
            self.build()

            dpg.create_viewport(
                title="Elevator Debugger",
                width=470,
                height=390,
            )

            dpg.setup_dearpygui()
            dpg.show_viewport()

            while dpg.is_dearpygui_running():
                dpg.render_dearpygui_frame()

                self.write_inputs()
                self.read_outputs()

        finally:
            dpg.destroy_context()
