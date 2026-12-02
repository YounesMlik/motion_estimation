from multiprocessing import Process

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs
from simulation_helpers.run import simulate
from simulation_helpers.shared_channel import SharedChannel

from .gui import ElevatorUI


def run_gui(input_path: str, output_path: str, stop_path: str = "") -> None:
    inputs = SharedChannel.attach(input_path, ElevatorInputs)
    outputs = SharedChannel.attach(output_path, ElevatorOutputs)

    try:
        ui = ElevatorUI(inputs, outputs)
        ui.run()
    finally:
        inputs.write(ElevatorInputs(stop_simulation=True))
        inputs.close()
        outputs.close()


def main() -> None:
    inputs = SharedChannel.create(ElevatorInputs)
    outputs = SharedChannel.create(ElevatorOutputs)

    ui_process = Process(
        target=run_gui,
        args=(
            inputs.path,
            outputs.path,
        ),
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
            test_module="test_elevator_top_sim",
            test_dir="src/fpga_elevator/tests",
            build_dir="src/fpga_elevator/build/elevator_top",
            extra_env={
                "ELEVATOR_INPUT_PATH": inputs.path,
                "ELEVATOR_OUTPUT_PATH": outputs.path,
            },
        )
    finally:
        if ui_process.is_alive():
            ui_process.terminate()

        ui_process.join()

        inputs.close()
        outputs.close()


if __name__ == "__main__":
    main()
