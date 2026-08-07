from pathlib import Path
import pymol
import MDAnalysis as mda
from typing import Literal
import time
from contextlib import contextmanager
import os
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


@contextmanager
def mute_console():
    """
    The auxillary function to divert 'ObjectMolecule' spam into devnull
    """
    null_fd = os.open(os.devnull, os.O_WRONLY)
    id_stdout_fd = os.dup(1)
    id_stderr_fd = os.dup(2)
    try:
        # divert OS stdout and stderr to devnull
        os.dup2(null_fd, 1)
        os.dup2(null_fd, 2)
        yield
    finally:
        # revert back to normal
        os.dup2(id_stdout_fd, 1)
        os.dup2(id_stderr_fd, 2)
        os.close(null_fd)
        os.close(id_stdout_fd)
        os.close(id_stderr_fd)


def run_pymol(
    pdb_file: str, dcd_file: str, rdf_pair=None, bg_colour: Literal['white', 'black'] = "black",
    style: Literal['sticks', 'ball-and-stick', 'spheres', 'lines'] = "ball-and-stick"
) -> None:
    """
    Run the PyMOL (GUI window)
    Parameters:
    - pdb_file: The path to PDB file of the system
    - dcd_file: The path to DCD file of the system
    - rdf_pair: The atom selection to highlight in GUI
    - bg_colour: The background colour for 3D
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
    with mute_console():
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
    if rdf_pair:
        cmd.hide("everything", obj_name)
        query_pairs = []
        distance_pairs = []
        for res in rdf_pair:
            if isinstance(res, str):
                query_pairs.append(f"resn {res}")
                distance_pairs.append(f"resn {res}")
            else:
                atoms_str = '+'.join(res[1:])
                query_pairs.append(
                    f"byres (resn {res[0]} and name {atoms_str})"
                )
                distance_pairs.append(f"(resn {res[0]} and name {atoms_str})")
        target_render = f"{obj_name} and {' or '.join(query_pairs)}"
        cmd.distance(
            None, f"{obj_name} and {distance_pairs[0]}",
            f"{obj_name} and {distance_pairs[1]}", 2.0
        )
    else:
        target_render = obj_name
    cmd.set("stick_ball", "off")
    if style == "ball-and-stick":
        cmd.set("stick_ball", "on")
        cmd.set("stick_ball_ratio", 4.0)
        cmd.set("stick_radius", 0.10)
        cmd.set("stick_quality", 15)
        cmd.show_as("sticks", target_render)
    else:
        cmd.show_as(style, target_render)
    if style != "spheres":
        cmd.set("nb_spheres_size", 0.4)
        for metal in atoms_colours_rgb["metals"].keys():
            metal_sel = f"{target_render} and elem {metal}"
            cmd.hide("spheres", metal_sel)
            if style == "ball-and-stick" or style == "sticks":
                cmd.show("nb_spheres", metal_sel)
    cell_colour = 'white' if bg_colour == 'black' else 'black'
    cmd.set("cell_color", cell_colour)
    cmd.show("cell", obj_name)
    cmd.rebuild()
    try:
        while True:
            if not getattr(pymol, "glutThread", True):
                break
            if not cmd.get_setting_boolean("keep_alive"):
                break
            time.sleep(0.1)
    except KeyboardInterrupt:
        print("\nThe process was interrupted by keyboard.")
    except Exception as e:
        print(f"\nAn unexpected error occured: {e}")
