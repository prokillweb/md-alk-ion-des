import MDAnalysis as mda
import MDAnalysis.analysis.msd as msd
from MDAnalysis.transformations import NoJump
from scipy.stats import linregress


def calc_diffusion(
    topology_path: str, source_path: str, start_frac: int, end_frac: int,
    temperature: float, volume: float, select_residue: str
) -> dict:
    """
    Calculates Diffusion Coefficient via Einstein Relation.
    Parameters:
    - topology_path(str): Path to the topology file (e.g., .psf, .prmtop, .pdb)
    - source_path(str): Path to the trajectory file (e.g., .dcd)
    - start_frac(int): Starting fraction for analysis
    - end_frac(int): Ending fraction for analysis
    - temperature(float): Temperature of the system in Kelvin
    - volume(float): Volume of the simulation box in cubic meters
    - select_residue: Residue name or index to select for diffusion calculation
    Returns:
    - dict: A dictionary containing the diffusion coefficient in m^2/s and the
    R-squared value of the linear fit
    """
    univ = mda.Universe(topology_path, source_path)
    univ.trajectory.add_transformations(NoJump(univ))
    selected = univ.select_atoms(f"resname {select_residue}")
    MSD = msd.EinsteinMSD(selected)
    MSD.run()
    msd_val = MSD.results.timeseries
    real_lag_times = MSD.results.times
    start_idx = int(len(real_lag_times) * start_frac)
    end_idx = int(len(real_lag_times) * end_frac)
    linear_model = linregress(
        real_lag_times[start_idx:end_idx],
        msd_val[start_idx:end_idx]
    )
    slope = linear_model.slope
    D_A2_ps = slope / 6
    D_m2_s = D_A2_ps * 1e-8
    r_squared = linear_model.rvalue**2
    return {
        'D_m2_s': D_m2_s,
        'R2': r_squared,
    }
