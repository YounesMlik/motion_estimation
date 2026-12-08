from multiprocessing import Process

from elevator_ui.elevator_protocol import ElevatorInputs, ElevatorOutputs
from simulation_helpers.run import simulate
from simulation_helpers.shared_channel import SharedChannel

from .plant import ElevatorPlant


def run_simulation(input_path: str, output_path: str) -> None:
    inputs = SharedChannel.attach(input_path, ElevatorInputs)
    outputs = SharedChannel.attach(output_path, ElevatorOutputs)

    plant = ElevatorPlant(inputs, outputs)
    plant.run()


def main() -> None:
    inputs = SharedChannel.create(ElevatorInputs)
    outputs = SharedChannel.create(ElevatorOutputs)

    simulation_process = Process(
        target=run_simulation,
        args=(
            inputs.path,
            outputs.path,
        ),
    )

    simulation_process.start()

    try:
        simulate(
            top_level="elevator_top",
            sources=[
                "src/fpga_elevator/rtl/request_clear_generator.vhd",
                "src/fpga_elevator/rtl/closest_scheduler.vhd",
                "src/fpga_elevator/rtl/button_conditioner.vhd",
                "src/fpga_elevator/rtl/input_manager.vhd",
                "src/fpga_elevator/rtl/request_manager.vhd",
                "src/fpga_elevator/rtl/closest_scheduler.vhd",
                # "src/fpga_elevator/rtl/collective_scheduler.vhd",
                "src/fpga_elevator/rtl/trip_planner.vhd",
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
        if simulation_process.is_alive():
            simulation_process.terminate()

        simulation_process.join()

        inputs.close()
        outputs.close()


if __name__ == "__main__":
    main()
