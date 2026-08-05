from pathlib import Path
import pymol
import MDAnalysis as mda
from typing import Literal
import time


atoms_colours_rgb = {
    "metals": {
        "Li": [204, 128, 255], "Be": [194, 255, 0], "Na": [171, 92, 242],
        "Mg": [138, 255, 0], "Al": [191, 166, 166], "K": [143, 64, 212],
        "Ca": [61, 255, 0], "Fe": [224, 102, 51], "Co": [240, 144, 160],
        "Ni": [80, 208, 80], "Cu": [200, 128, 51], "Zn": [125, 128, 176],
    },
    "non-metals": {
        "H": [255, 255, 255], "B": [255, 181, 181], "C": [144, 144, 144],
        "N": [48, 80, 248], "O": [255, 13, 13], "F": [144, 224, 80],
        "Si": [240, 200, 160], "P": [255, 128, 0], "S": [255, 255, 48],
        "Cl": [31, 240, 31], "Br": [166, 41, 41], "I": [148, 0, 148],
    },
}


def run_pymol(
    pdb_file: str, dcd_file: str, bg_colour: Literal['white', 'black'] = "black",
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
    obj_name = Path(pdb_file).stem
    univ = mda.Universe(pdb_file, dcd_file)
    n_frames = len(univ.trajectory)
    stride = 1
    if n_frames > 5000:
        stride = 10
    elif n_frames > 1000:
        stride = 5
    pymol.finish_launching(['pymol', '-q'])
    from pymol import cmd
    cmd.load(pdb_file, obj_name)
    cmd.load_traj(
        dcd_file, obj_name, state=1,
        start=1, stop=-1, interval=stride
    )
    cmd.zoom(obj_name)
    cmd.bg_color(bg_colour)
    for group, elements in atoms_colours_rgb.items():
        for name, rgb_code in elements.items():
            colour_name = f"cpk_{name.lower()}"
            normalised_rgb = [c / 255.0 for c in rgb_code]
            cmd.set_colour(colour_name, normalised_rgb)
            cmd.colour(colour_name, f"{obj_name} and elem {name}")
    cmd.set("stick_ball", "off")
    if style == "ball-and-stick":
        cmd.set("stick_ball", "on")
        cmd.set("stick_ball_ratio", 4.0)
        cmd.set("stick_radius", 0.10)
        cmd.set("stick_quality", 15)
        cmd.show_as("sticks", obj_name)
    else:
        cmd.show_as(style, obj_name)
    if style != "spheres":
        for metal in atoms_colours_rgb["metals"].keys():
            metal_sel = f"{obj_name} and elem {metal}"
            cmd.hide("spheres", metal_sel)
            if style == "ball-and-stick":
                cmd.show("nb_spheres", metal_sel)
            cmd.set("nb_spheres_size", 0.4, metal_sel)
    try:
        while True:
            if not getattr(pymol, "glutThread", True):
                break
            if not cmd.get_setting_boolean("keep_alive"):
                break
            time.sleep(0.1)
    except (KeyboardInterrupt, Exception):
        print("\nThe process was interrupted by the user.")
    finally:
        print("PyMOL GUI closed")
