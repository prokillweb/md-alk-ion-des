"""The script for the NPT/NVT and equilibration of simulation and system"""
from openff.interchange import Interchange
from openmm import LangevinIntegrator, MonteCarloBarostat, Vec3, Platform, System, State
import numpy as np
import pandas as pd
from src_code.utils.units import nm, kg
from src_code.simulation.tensor_pressure import find_stress_tensor
from src_code.simulation.reporters import TqdmReporterNPT, TqdmReporterNVT


def run_npt(
    csv_path: str, interchange: Interchange, positions, csv_freq: int, 
    temperature: float, pressure: float, fric: float, dt: float,
    npt_steps: float
):
    """
    Run the NPT simulation for the given system and return the final positions and masses.
    Parameters: 
    csv_path (str): The path to the CSV file where the NPT simulation data will be saved.
    interchange (Interchange): The OpenFF Interchange object containing the system and force field information.
    positions: The initial positions of the system particles (in nm).
    csv_freq (int): The frequency (in steps) at which the NPT simulation data will be recorded in the CSV file.
    temperature (float): The temperature at which the NPT simulation will be run (in Kelvin).
    pressure (float): The pressure at which the NPT simulation will be run (in bar).
    fric (float): The friction coefficient for the Langevin integrator (in 1/ps).
    dt (float): The time step for the Langevin integrator (in ps).
    npt_steps (float): The total number of steps for the NPT simulation.
    Returns:
    masses (np.ndarray): The masses of the particles in the system (in kg).
    final_positions (np.ndarray): The final positions of the system particles after the NPT simulation (in nm).
    """
    plat = Platform.getPlatformByName('CUDA')
    propers = {'Precision': 'mixed'}
    integrator_npt = LangevinIntegrator(temperature, fric, dt)
    sim_npt = interchange.to_openmm_simulation(integrator_npt, platform=plat,
                                               properties=propers)
    syst : System = sim_npt.system
    barostat = MonteCarloBarostat(pressure, temperature)
    syst.addForce(barostat)
    sim_npt.context.reinitialize(preserveState=True)
    sim_npt.context.setPositions(positions)
    sim_npt.minimizeEnergy()
    sim_npt.context.setVelocitiesToTemperature(temperature)
    state_reporter = TqdmReporterNPT(
        csv_path,
        csv_freq,
        step=True,
        potentialEnergy=True,
        temperature=True,
        volume=True
    )
    sim_npt.reporters.append(state_reporter)
    sim_npt.step(npt_steps)
    masses = np.array(
        [syst.getParticleMass(i).value_in_unit(kg)
         for i in range(syst.getNumParticles())]
    )
    final_state : State = sim_npt.context.getState(positions=True, velocities=True, forces=True)
    final_positions = final_state.getPositions(asNumpy=True)
    return masses, final_positions


def run_nvt(
    dcd_path: str, csv_path: str, interchange: Interchange, npt_positions,
    masses, data_freq: int, temperature: float, fric: float, dt: float,
    nvt_steps: float, calc_stress_tensor=False, stress_path=None
):
    """
    Run the NVT simulation for the given system and return the final positions and masses.
    Parameters:
    dcd_path (str): The path to the DCD file where the NVT simulation trajectory will be saved.
    csv_path (str): The path to the CSV file where the NVT simulation data will be saved.
    interchange (Interchange): The OpenFF Interchange object containing the system and force field information.
    npt_positions: The positions of the system particles after the NPT simulation (in nm).
    masses: The masses of the particles in the system (in kg).
    data_freq (int): The frequency (in steps) at which the NVT simulation data will be recorded in the CSV file.
    temperature (float): The temperature at which the NVT simulation will be run (in Kelvin).
    fric (float): The friction coefficient for the Langevin integrator (in 1/ps).
    dt (float): The time step for the Langevin integrator (in ps).
    nvt_steps (float): The number of steps for the NVT simulation.
    calc_stress_tensor (bool): Whether to calculate the stress tensor.
    stress_path (str): The path to the NPZ file where the stress tensor will be saved.
    Returns:
    Simulation: The OpenMM simulation object for the NVT simulation.
    """
    npt_data = pd.read_csv(csv_path, usecols=['Box Volume (nm^3)'])
    volumes = npt_data.tail(int(len(npt_data) * 0.25)).to_numpy()
    mean_len = (np.mean(volumes)) ** (1/3) # this is in nm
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
    dcd_reporter = TqdmReporterNVT(
            dcd_path,
            data_freq,
    )
    sim_nvt.reporters.append(dcd_reporter)
    if calc_stress_tensor and stress_path:
        n_frames = nvt_steps // data_freq
        p_xy = np.zeros(n_frames)
        p_xz = np.zeros(n_frames)
        p_yz = np.zeros(n_frames)
        time_axis = np.zeros(n_frames)
        for frame in range(n_frames):
            sim_nvt.step(data_freq)
            current_state = sim_nvt.context.getState(positions=True, velocities=True, forces=True, enforcePeriodicBox=True)
            current_tensor = find_stress_tensor(current_state, ((mean_len * 1e-9) ** 3), masses)
            p_xy[frame] = current_tensor[0, 1]
            p_xz[frame] = current_tensor[0, 2]
            p_yz[frame] = current_tensor[1, 2]
            time_axis[frame] = frame * data_freq * dt
        np.savez(stress_path, P_xy=p_xy, P_xz=p_xz, P_yz=p_yz, time=time_axis)
    else:
        sim_nvt.step(nvt_steps)
    return sim_nvt
