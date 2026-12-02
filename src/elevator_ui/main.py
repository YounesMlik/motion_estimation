from multiprocessing import Process

from simulation_helpers.run import simulate
from simulation_helpers.shared_channel import SharedChannel

from .gui import ElevatorUI


def run_gui(input_path: str, output_path: str, stop_path: str) -> None:
    inputs = SharedChannel.attach(input_path, 3)
    outputs = SharedChannel.attach(output_path, 3)
    stop = SharedChannel.attach(stop_path, 1)

    try:
        ui = ElevatorUI(inputs, outputs)
        ui.run()
    finally:
        stop.write([1])
        inputs.close()
        outputs.close()
        stop.close()


def main() -> None:
    inputs = SharedChannel.create(3)
    outputs = SharedChannel.create(3)
    stop = SharedChannel.create(1)

    ui_process = Process(
        target=run_gui,
        args=(inputs.path, outputs.path, stop.path),
    )

    ui_process.start()

    try:
        simulate(
            top_level="elevator_top",
            sources=[
                "src/fpga_elevator/rtl/elevator_pkg.vhd",
                "src/fpga_elevator/rtl/button_conditioner.vhd",
                "src/fpga_elevator/rtl/input_manager.vhd",
                "src/fpga_elevator/rtl/request_manager.vhd",
                "src/fpga_elevator/rtl/elevator_top.vhd",
            ],
            test_module="test_elevator_top_sim_demo",
            test_dir="src/fpga_elevator/tests",
            build_dir="src/fpga_elevator/build/elevator_top",
            extra_env={
                "ELEVATOR_INPUT_PATH": inputs.path,
                "ELEVATOR_OUTPUT_PATH": outputs.path,
                "ELEVATOR_STOP_PATH": stop.path,
            },
        )
    finally:
        if ui_process.is_alive():
            ui_process.terminate()

        ui_process.join()

        inputs.close()
        outputs.close()
        stop.close()


if __name__ == "__main__":
    main()
