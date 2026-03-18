# io_helpers.py
from contextlib import contextmanager, redirect_stdout, redirect_stderr
from pathlib import Path
import sys, os

@contextmanager
def scenario_run_folder(base: Path, scenario_idx: int, run_idx: int):
    """
    Crea (si no existe)  Results/Scenario{scenario_idx}/{run_idx}/  y
    redirige stdout + stderr a console.txt dentro de esa carpeta.
    """
    run_dir = base / f"Scenario{scenario_idx}" / f"{run_idx}"
    run_dir.mkdir(parents=True, exist_ok=True)

    logfile = run_dir / "console.txt"
    with logfile.open("w") as fh, \
         redirect_stdout(fh), \
         redirect_stderr(fh):
        # export path for plot helpers
        os.environ["QUANTUM_RUN_DIR"] = str(run_dir)
        try:
            yield run_dir        # permite:  with scenario_run_folder(...) as dir:
        finally:
            fh.flush()
            del os.environ["QUANTUM_RUN_DIR"]
