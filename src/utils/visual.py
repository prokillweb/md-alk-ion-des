from pathlib import Path
import pymol
import MDAnalysis as mda
from typing import Literal


def run_pymol(
    pdb_file: str, dcd_file: str,
    style: Literal['sticks', 'ball-and-stick', 'spheres', 'lines'] = "ball-and-stick"
) -> None:
    """
    Run the PyMOL (GUI window)
    Parameters:
    - pdb_file: The path to PDB file of the system
    - dcd_file: The path to DCD file of the system
    - style: The visualisation mode for 3D
    """
    valid_styles = ['sticks', 'ball-and-stick', 'spheres', 'lines']
    if style not in valid_styles:
        raise ValueError(f"Invalid style. Choose from: {valid_styles}")
    if not Path(pdb_file).is_file() or not Path(dcd_file).is_file():
        raise FileNotFoundError("PDB or DCD (or both) not found")
    univ = mda.Universe(pdb_file, dcd_file)
    n_frames = len(univ.trajectory)
    stride = 1
    if n_frames > 5000:
        stride = 10
    elif n_frames > 1000:
        stride = 5
    pymol.finish_launching(['pymol', '-q'])
    from pymol import cmd
    cmd.load(pdb_file, "something")
    cmd.load_traj(
        dcd_file, "something", state=1,
        start=1, stop=-1, max=2000, interval=stride
    )
    cmd.zoom("something")
    cmd.set("stick_ball", "off")
    if style == "ball-and-stick":
        cmd.set("stick_ball", "on")
        cmd.show_as("sticks", "something")
    else:
        cmd.show_as(style, "something")
    try:
        while "something" in cmd.get_names("objects"):
            import time
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nThe process was interrupted by the user.")
