from pathlib import Path
import pymol


def run_pymol(pdb_file: str, dcd_file: str) -> None:
    """
    Run the PyMOL (GUI window)
    Parameters:
    - pdb_file: The path to PDB file of the system
    - dcd_file: The path to DCD file of the system
    """
    if not Path(pdb_file).is_file() or not Path(dcd_file).is_file():
        raise FileNotFoundError("PDB or DCD (or both) not found")
    pymol.finish_launching(['pymol', '-q'])
    from pymol import cmd
    cmd.load(pdb_file, "something")
    cmd.load_traj(dcd_file, "something")
    cmd.show_as("cartoon", "something")
    cmd.zoom("something")
    while True:
        import time
        time.sleep(1)
