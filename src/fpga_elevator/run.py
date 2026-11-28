
from collections.abc import Sequence
from pathlib import Path

from cocotb_tools.runner import get_runner

ROOT = Path(__file__).resolve().parent
TEST_DIR = ROOT / "tests"
BUILD_DIR = ROOT / "build"


def simulate(
    top_level: str,
    sources: Sequence[str | Path],
    test_module: str,
) -> None:
    build_dir = BUILD_DIR / top_level
    runner = get_runner("ghdl")

    runner.build(
        sources=[ROOT / Path(source) for source in sources],
        hdl_toplevel=top_level,
        build_dir=build_dir,
        build_args=["--std=08"],
    )

    runner.test(
        test_module=test_module,
        hdl_toplevel=top_level,
        build_dir=build_dir,
        test_dir=TEST_DIR,
        test_args=[
            "--std=08",
            f"--workdir={build_dir}",
        ],
    )
