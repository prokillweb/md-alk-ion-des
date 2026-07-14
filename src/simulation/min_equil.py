from openff.interchange import Interchange
from openmm import (
    LangevinIntegrator, MonteCarloBarostat, Vec3, System,
    State, NonbondedForce, NoseHooverIntegrator, Platform
)
from openmm.app import DCDReporter
import numpy as np
import tqdm.auto as tqdm
from pathlib import Path
from argparse import Namespace
from src.simulation.tensor_pressure import find_stress_tensor
from src.simulation.ionic_current import find_ionic_current
from src.simulation.reporter import TqdmReporterNPT
from src.utils.units import N_A, nm, amu, q_e, Da, kJ_mol_nm, ps, e


def get_platform():
    try:
        platform = Platform.getPlatformByName("CUDA")
        properties = {'Precision': 'mixed'}
        print("Using CUDA platform")
    except Exception:
        platform = Platform.getPlatformByName("CPU")
        properties = None
        print("CUDA unavailable, using CPU platform")
    return platform, properties


def run_npt(
    csv_path: str, interchange: Interchange, positions: np.ndarray,
    csv_freq: int, temperature: float, pressure: float, fric: float,
    dt: float, npt_steps: int, args: Namespace
) -> tuple:
    """
    Run the NPT simulation for the given system and return the
    final positions and masses
    Parameters:
    - csv_path: The path to the CSV file where the
    NPT simulation data will be saved
    - interchange: The OpenFF Interchange object containing
    the system and force field information
    - positions: The initial positions of the
    system particles (in nm)
    - csv_freq: The frequency (in steps) at which the
    NPT simulation data will be recorded in the CSV file
    - temperature: The temperature at which the
    NPT simulation will be run (in K)
    - pressure: The pressure at which the
    NPT simulation will be run (in bar)
    - fric: The friction coefficient for
    the Langevin integrator (in 1/ps)
    - dt: The time step for the Langevin integrator (in ps)
    - npt_steps: The total number of steps for the NPT simulation.
    - args: The CLI argument for simulation count for random seed
    Returns:
    - masses (np.ndarray): The masses of the particles in the system (in kg)
    - final_positions (np.ndarray): The final positions of the
    system particles after the NPT simulation (in nm)
    - final_velocities (np.ndarray): The final velocities of the system
    particles after the NPT simulation (in nm/ps)
    """
    plat, propers = get_platform()
    seed = 145 + (2 * args.sim_count) - 1
    barostat_npt = MonteCarloBarostat(pressure, temperature)
    barostat_npt.setRandomNumberSeed(seed)
    integrator_npt = LangevinIntegrator(temperature, fric, dt)
    integrator_npt.setRandomNumberSeed(seed)
    sim_npt = interchange.to_openmm_simulation(
        integrator_npt, additional_forces=[barostat_npt],
        platform=plat, platformProperties=propers
    )
    syst: System = sim_npt.system
    sim_npt.context.setPositions(positions)
    sim_npt.minimizeEnergy()
    sim_npt.context.setVelocitiesToTemperature(temperature, seed)
    state_reporter = TqdmReporterNPT(
        csv_path, csv_freq * 10, npt_steps,
        step=True, potentialEnergy=True,
        temperature=True, volume=True, speed=True
    )
    sim_npt.reporters.append(state_reporter)
    sim_npt.step(npt_steps)
    num_particles = syst.getNumParticles()
    masses_kg = np.array(
        [syst.getParticleMass(i).value_in_unit(Da)
         for i in range(num_particles)]
    ) * amu
    final_state: State = sim_npt.context.getState(
        positions=True, velocities=True
    )
    final_positions = final_state.getPositions(asNumpy=True) / nm
    final_velocities = final_state.getVelocities(asNumpy=True) / (nm / ps)
    return masses_kg, final_positions, final_velocities


def run_nvt(
    dcd_path: str, interchange: Interchange, npt_positions: np.ndarray,
    masses: np.ndarray, npt_velocities: np.ndarray, data_freq: int,
    temperature: float, fric: float, dt: float, nvt_steps: int,
    npt_mean_vol: float, stress_path=None, ionic_current_path=None,
    checkpoint_path=None, checkpoint_interval=50
) -> None:
    """
    Run the NVT simulation for the given system
    Parameters:
    - dcd_path: The path to the DCD file where the
    NVT simulation trajectory will be saved
    - interchange: The OpenFF Interchange object containing
    the system and force field information
    - npt_positions: The positions of the system particles
    after the NPT simulation (in nm)
    - masses: The masses of the particles in the system (in kg)
    - npt_velocities: The velocities of the system particles
    after the NPT simulation (in nm/ps)
    - data_freq: The frequency (in steps) at which the
    NVT simulation data will be recorded in the CSV file
    - temperature: The temperature at which the
    NVT simulation will be run (in K)
    - fric: The collision coefficient for the
    Nose-Hoover integrator (in 1/ps)
    - dt: The time step for the Nose-Hoover integrator (in ps)
    - nvt_steps: The number of steps for the NVT simulation
    - npt_mean_vol: The equilibrated volume from the NPT (in nm^3)
    - stress_path: The path to the NPZ file where the
    stress tensor will be saved
    - ionic_current_path: The path to the NPZ file where the
    ionic current will be saved
    - checkpoint_path: The path to the CHK file where
    the checkpoints will be saved
    - checkpoint_interval: The checkpoint interval in frames (default: 50)
    """
    mean_len = npt_mean_vol ** (1/3)  # this is in nm
    interchange.box = np.eye(3) * mean_len * nm
    plat, propers = get_platform()
    integrator_nvt = NoseHooverIntegrator(temperature, fric, dt)
    sim_nvt = interchange.to_openmm_simulation(
        integrator_nvt, platform=plat, platformProperties=propers
    )
    sim_nvt.context.setPeriodicBoxVectors(
        Vec3(mean_len, 0, 0) * nm,
        Vec3(0, mean_len, 0) * nm,
        Vec3(0, 0, mean_len) * nm
    )
    start_frame = 0
    is_resumed = False
    if checkpoint_path and Path(checkpoint_path).is_file():
        print(f"Loading Checkpoint from {checkpoint_path}")
        sim_nvt.loadCheckpoint(checkpoint_path)
        current_step = sim_nvt.context.getStepCount()
        start_frame = int(current_step // data_freq)
        is_resumed = True
    else:
        sim_nvt.context.setPositions(npt_positions)
        sim_nvt.context.setVelocities(npt_velocities)
    syst: System = sim_nvt.system
    num_particles = syst.getNumParticles()
    need_append_dcd = Path(dcd_path).is_file() and is_resumed
    dcd_reporter = DCDReporter(
        dcd_path, checkpoint_interval * data_freq * 20, append=need_append_dcd
    )
    sim_nvt.reporters.append(dcd_reporter)
    n_frames = int(nvt_steps // data_freq)
    time_axis = np.linspace(0, (n_frames - 1) * dt * data_freq, n_frames)
    if stress_path:
        p_xy = np.zeros(n_frames)
        p_xz = np.zeros(n_frames)
        p_yz = np.zeros(n_frames)
        offset = np.zeros((num_particles, 3))
        if Path(stress_path).is_file():
            archive_stress = np.load(stress_path)
            p_xy[:start_frame] = archive_stress['P_xy'][:start_frame]
            p_xz[:start_frame] = archive_stress['P_xz'][:start_frame]
            p_yz[:start_frame] = archive_stress['P_yz'][:start_frame]
            if "offset" in archive_stress:
                offset = archive_stress['offset']
    last_state: State = sim_nvt.context.getState(positions=True)
    prev_pos_nm = last_state.getPositions(asNumpy=True) / nm
    if ionic_current_path:
        j_x = np.zeros(n_frames)
        j_y = np.zeros(n_frames)
        j_z = np.zeros(n_frames)
        nb_forces = [f for f in syst.getForces()
                     if isinstance(f, NonbondedForce)][0]
        charges_arr = np.array([
            nb_forces.getParticleParameters(i)[0] / e
            for i in range(num_particles)
        ]) * q_e
        if Path(ionic_current_path).is_file():
            archive_current = np.load(ionic_current_path)
            j_x[:start_frame] = archive_current['J_x'][:start_frame]
            j_y[:start_frame] = archive_current['J_y'][:start_frame]
            j_z[:start_frame] = archive_current['J_z'][:start_frame]
    need_velocities = bool(ionic_current_path or stress_path)
    need_forces_pos = bool(stress_path)
    for frame in tqdm.tqdm(
        range(start_frame, n_frames), desc="NVT Progress", unit="frame",
        mininterval=5.0, maxinterval=60.0
    ):
        sim_nvt.step(data_freq)
        current_state: State = sim_nvt.context.getState(
            positions=need_forces_pos, velocities=need_velocities,
            forces=need_forces_pos, enforcePeriodicBox=True
        )
        if need_velocities:
            vels_m_s = (current_state.getVelocities(asNumpy=True) / (nm / ps)) * 1e3
        if stress_path:
            forces_N = (current_state.getForces(asNumpy=True) / kJ_mol_nm) * (1e12 / N_A)
            curr_pos_nm = current_state.getPositions(asNumpy=True) / nm
            delta_pos = curr_pos_nm - prev_pos_nm
            offset = offset - (np.round(delta_pos / mean_len) * mean_len)
            pos_unwrap_nm = curr_pos_nm + offset
            vol = npt_mean_vol * 1e-27
            current_tensor = find_stress_tensor(
                vels_m_s, forces_N, pos_unwrap_nm, vol, masses
            )
            prev_pos_nm = curr_pos_nm
            p_xy[frame] = current_tensor[0, 1]
            p_xz[frame] = current_tensor[0, 2]
            p_yz[frame] = current_tensor[1, 2]
        if ionic_current_path:
            current_j = find_ionic_current(vels_m_s, charges_arr)
            j_x[frame] = current_j[0]
            j_y[frame] = current_j[1]
            j_z[frame] = current_j[2]
        if checkpoint_path and (frame + 1) % checkpoint_interval == 0:
            sim_nvt.saveCheckpoint(checkpoint_path)
            if stress_path:
                np.savez(
                    stress_path, P_xy=p_xy[:frame + 1],
                    P_xz=p_xz[:frame + 1], P_yz=p_yz[:frame + 1],
                    time=time_axis[:frame + 1], offset=offset
                )
            if ionic_current_path:
                np.savez(
                    ionic_current_path, J_x=j_x[:frame + 1],
                    J_y=j_y[:frame + 1], J_z=j_z[:frame + 1],
                    time=time_axis[:frame + 1]
                )
    if stress_path:
        np.savez(stress_path, P_xy=p_xy, P_xz=p_xz, P_yz=p_yz, time=time_axis)
    if ionic_current_path:
        np.savez(ionic_current_path, J_x=j_x, J_y=j_y, J_z=j_z, time=time_axis)
    if checkpoint_path and Path(checkpoint_path).is_file():
        Path(checkpoint_path).unlink()
