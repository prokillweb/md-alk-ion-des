"""The script for the NPT/NVT and equilibration of simulation and system"""
from openff.interchange import Interchange
from openmm import (
    LangevinIntegrator, MonteCarloBarostat, Vec3,
    Platform, System, State, NonbondedForce
)
import numpy as np
from src_code.utils.units import nm, amu, q_e
from src_code.simulation.tensor_pressure import find_stress_tensor
from src_code.simulation.ionic_current import find_ionic_current
from src_code.simulation.reporters import TqdmReporterNPT, TqdmReporterNVT
from src_code.utils.plot_and_vol import calc_vol_nm3


def run_npt(
    csv_path: str, interchange: Interchange, positions: np.ndarray,
    csv_freq: int, temperature: float, pressure: float, fric: float,
    dt: float, npt_steps: float, config_path: str
):
    """
    Run the NPT simulation for the given system and return the
    final positions and masses.
    Parameters:
    - csv_path (str): The path to the CSV file where the
    NPT simulation data will be saved.
    - interchange (Interchange): The OpenFF Interchange object containing
    the system and force field information.
    - positions (np.ndarray): The initial positions of the
    system particles (in nm).
    - csv_freq (int): The frequency (in steps) at which the
    NPT simulation data will be recorded in the CSV file.
    - temperature (float): The temperature at which the
    NPT simulation will be run (in Kelvin).
    - pressure (float): The pressure at which the
    NPT simulation will be run (in bar).
    - fric (float): The friction coefficient for
    the Langevin integrator (in 1/ps).
    - dt (float): The time step for the Langevin integrator (in ps).
    - npt_steps (float): The total number of steps for the NPT simulation.
    - config_path (str): The path to the JSON configuration file where
    the equilibration volume will be saved.
    Returns:
    - masses (np.ndarray): The masses of the particles in the system (in kg).
    - final_positions (np.ndarray): The final positions of the
    system particles after the NPT simulation (in nm).
    """
    plat = Platform.getPlatformByName('CUDA')
    propers = {'Precision': 'mixed'}
    integrator_npt = LangevinIntegrator(temperature, fric, dt)
    sim_npt = interchange.to_openmm_simulation(
        integrator_npt, platform=plat, properties=propers
    )
    sim_npt.context.setPositions(positions)
    syst: System = sim_npt.system
    barostat = MonteCarloBarostat(pressure, temperature)
    syst.addForce(barostat)
    sim_npt.context.reinitialize(preserveState=True)
    sim_npt.minimizeEnergy()
    sim_npt.context.setVelocitiesToTemperature(temperature)
    state_reporter = TqdmReporterNPT(
        csv_path,
        csv_freq,
        npt_steps,
        step=True,
        potentialEnergy=True,
        temperature=True,
        volume=True
    )
    sim_npt.reporters.append(state_reporter)
    sim_npt.step(npt_steps)
    masses = np.array(
        [syst.getParticleMass(i) * amu
         for i in range(syst.getNumParticles())]
    )
    final_state: State = sim_npt.context.getState(
        positions=True, velocities=True, forces=True
    )
    final_positions = final_state.getPositions(asNumpy=True)
    return masses, final_positions, config_path


def run_nvt(
    dcd_path: str, csv_path: str, interchange: Interchange,
    npt_positions: np.ndarray, masses: np.ndarray, data_freq: int,
    temperature: float, fric: float, dt: float, nvt_steps: float,
    config_path: str, calc_stress_tensor=False, stress_path=None,
    calc_ionic_current=False, ionic_current_path=None
):
    """
    Run the NVT simulation for the given system
    Parameters:
    - dcd_path (str): The path to the DCD file where the
    NVT simulation trajectory will be saved.
    - csv_path (str): The path to the CSV file where the
    NVT simulation data will be saved.
    - interchange (Interchange): The OpenFF Interchange object containing
    the system and force field information.
    - npt_positions (np.ndarray): The positions of the system particles
    after the NPT simulation (in nm).
    - masses (np.ndarray): The masses of the particles in the system (in kg).
    - data_freq (int): The frequency (in steps) at which the
    NVT simulation data will be recorded in the CSV file.
    - temperature (float): The temperature at which the
    NVT simulation will be run (in Kelvin).
    - fric (float): The friction coefficient for the
    Langevin integrator (in 1/ps).
    - dt (float): The time step for the Langevin integrator (in ps).
    - nvt_steps (float): The number of steps for the NVT simulation.
    - config_path (str): The path to the JSON configuration file where
    the equilibration volume will be saved.
    - calc_stress_tensor (bool): Whether to calculate the stress tensor.
    - stress_path (str): The path to the NPZ file where the
    stress tensor will be saved.
    - calc_ionic_current (bool): Whether to calculate the ionic current.
    - ionic_current_path (str): The path to the NPZ file where the
    ionic current will be saved.
    Returns:
    - Simulation: The OpenMM simulation object for the NVT simulation.
    """
    mean_len = calc_vol_nm3(csv_path, config_path) ** (1/3)  # this is in nm
    a = Vec3(mean_len, 0, 0) * nm
    b = Vec3(0, mean_len, 0) * nm
    c = Vec3(0, 0, mean_len) * nm
    plat = Platform.getPlatformByName('CUDA')
    propers = {'Precision': 'mixed'}
    integrator_nvt = LangevinIntegrator(temperature, fric, dt)
    sim_nvt = interchange.to_openmm_simulation(integrator_nvt, platform=plat,
                                               properties=propers)
    sim_nvt.context.reinitialize(preserveState=True)
    sim_nvt.context.setPeriodicBoxVectors(a, b, c)
    sim_nvt.context.setPositions(npt_positions)
    sim_nvt.context.setVelocitiesToTemperature(temperature)
    syst: System = sim_nvt.system
    dcd_reporter = TqdmReporterNVT(
            dcd_path,
            data_freq,
            nvt_steps
    )
    sim_nvt.reporters.append(dcd_reporter)
    last_state: State = sim_nvt.context.getState(positions=True)
    prev_pos_nm = last_state.getPositions(asNumpy=True)
    offset = np.zeros_like(prev_pos_nm)
    n_frames = nvt_steps // data_freq
    time_axis = np.zeros(n_frames)
    if calc_stress_tensor and stress_path:
        p_xy, p_xz, p_yz = np.zeros(n_frames), np.zeros(n_frames),
        np.zeros(n_frames)
    if calc_ionic_current and ionic_current_path:
        nb_forces = [f for f in syst.getForces()
                     if isinstance(f, NonbondedForce)][0]
        charges_arr = np.array([
            nb_forces.getParticleParameters(i)[0] * q_e
            for i in range(syst.getNumParticles())
        ])
        j_x, j_y, j_z = np.zeros(n_frames), np.zeros(n_frames),
        np.zeros(n_frames)
    for frame in range(n_frames):
        sim_nvt.step(data_freq)
        current_state: State = sim_nvt.context.getState(
            positions=True, velocities=True, forces=True,
            enforcePeriodicBox=True
        )
        if calc_stress_tensor and stress_path:
            curr_pos_nm = current_state.getPositions(asNumpy=True)
            delta_pos = curr_pos_nm - prev_pos_nm
            offset = offset - (np.round(delta_pos / mean_len) * mean_len)
            pos_unwrap_nm = curr_pos_nm + offset
            vol = (mean_len * 1e-9) ** 3
            current_tensor = find_stress_tensor(
                current_state, pos_unwrap_nm, vol, masses
            )
            prev_pos_nm = curr_pos_nm
            p_xy[frame] = current_tensor[0, 1]
            p_xz[frame] = current_tensor[0, 2]
            p_yz[frame] = current_tensor[1, 2]
        if calc_ionic_current and ionic_current_path:
            current_j = find_ionic_current(current_state, charges_arr)
            j_x[frame] = current_j[0]
            j_y[frame] = current_j[1]
            j_z[frame] = current_j[2]
        time_axis[frame] = frame * data_freq * dt
    if calc_stress_tensor and stress_path:
        np.savez(stress_path, P_xy=p_xy, P_xz=p_xz, P_yz=p_yz, time=time_axis)
    if calc_ionic_current and ionic_current_path:
        np.savez(ionic_current_path, J_x=j_x, J_y=j_y, J_z=j_z, time=time_axis)
    else:
        sim_nvt.step(nvt_steps)
    return sim_nvt
