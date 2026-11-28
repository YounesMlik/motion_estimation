import dearpygui.dearpygui as dpg

FLOORS = 4

requests = {
    "hall_up": [False] * FLOORS,
    "hall_down": [False] * FLOORS,
    "cabin": [False] * FLOORS,
}


def update_button(kind: str, floor: int) -> None:
    active = requests[kind][floor]
    direction = {
        "hall_up": "UP",
        "hall_down": "DOWN",
        "cabin": "CABIN",
    }[kind]

    dpg.configure_item(
        f"{kind}_{floor}",
        label=f"{direction} {'[ON]' if active else '[OFF]'}",
    )


def toggle_request(sender, app_data, user_data) -> None:
    kind, floor = user_data
    requests[kind][floor] = not requests[kind][floor]
    update_button(kind, floor)


def reset_requests() -> None:
    for kind in requests:  # noqa: PLC0206
        for floor in range(FLOORS):
            requests[kind][floor] = False
            update_button(kind, floor)


def get_inputs() -> dict[str, list[bool]]:
    return {kind: values.copy() for kind, values in requests.items()}


def build_ui() -> None:
    with dpg.window(label="Elevator Inputs", width=520, height=370):  # pyright: ignore[reportGeneralTypeIssues]
        dpg.add_text("FOUR-FLOOR ELEVATOR")
        dpg.add_separator()

        with dpg.table(  # pyright: ignore[reportGeneralTypeIssues]
            header_row=True,
            borders_innerH=True,
            borders_innerV=True,
            borders_outerH=True,
            borders_outerV=True,
        ):
            dpg.add_table_column(label="Hall UP")
            dpg.add_table_column(label="Floor")
            dpg.add_table_column(label="Hall DOWN")
            dpg.add_table_column(label="Cabin")

            for floor in reversed(range(FLOORS)):
                with dpg.table_row():  # pyright: ignore[reportGeneralTypeIssues]
                    # Hall UP
                    with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                        if floor < FLOORS - 1:
                            dpg.add_button(
                                label="UP [OFF]",
                                tag=f"hall_up_{floor}",
                                width=-1,
                                callback=toggle_request,
                                user_data=("hall_up", floor),
                            )
                        else:
                            dpg.add_text("-")

                    # Floor label
                    with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                        dpg.add_text(f"FLOOR {floor}")

                    # Hall DOWN
                    with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                        if floor > 0:
                            dpg.add_button(
                                label="DOWN [OFF]",
                                tag=f"hall_down_{floor}",
                                width=-1,
                                callback=toggle_request,
                                user_data=("hall_down", floor),
                            )
                        else:
                            dpg.add_text("-")

                    # Cabin
                    with dpg.table_cell():  # pyright: ignore[reportGeneralTypeIssues]
                        dpg.add_button(
                            label="CABIN [OFF]",
                            tag=f"cabin_{floor}",
                            width=-1,
                            callback=toggle_request,
                            user_data=("cabin", floor),
                        )

        dpg.add_separator()

        dpg.add_button(
            label="RESET ALL REQUESTS",
            callback=reset_requests,
            width=-1,
        )


def run() -> None:

    dpg.create_context()

    try:
        build_ui()

        dpg.create_viewport(
            title="Elevator Debugger",
            width=540,
            height=410,
        )

        dpg.setup_dearpygui()
        dpg.show_viewport()


        while dpg.is_dearpygui_running():
            dpg.render_dearpygui_frame()

    finally:
        dpg.destroy_context()
