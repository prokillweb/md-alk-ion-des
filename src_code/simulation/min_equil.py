"""The script for the NPT/NVT and equilibration of simulation and system"""
from openff.interchange import Interchange
from openmm import LangevinIntegrator, MonteCarloBarostat, Vec3, Platform, System, State
from openmm.app import StateDataReporter, DCDReporter
import numpy as np
import pandas as pd
from src_code.utils.units import nm, kg
from src_code.simulation.tensor_pressure import find_stress_tensor


def run_npt(
    name_of_mixture: str,
    interchange: Interchange,
    positions,
    csv_freq=100,
    temperature=298.15,
    pressure=1.0,
    fric=1.0,
    dt=0.002,
    npt_steps=10000
):
    """
    Run the NPT equilibration
    (K)(bar)(ps^-1)(ps)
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
    state_reporter = StateDataReporter(
        f"results/{name_of_mixture}_NPT.csv",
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
    name_of_mixture: str,
    csv_file: str,
    interchange: Interchange,
    npt_positions,
    masses,
    calc_stress_tensor=False,
    data_freq=100,
    temperature=298.15,
    fric=1.0,
    dt=0.002,
    nvt_steps=50000
):
    """
    Run the NVT equilibration
    (K)(ps^-1)(ps)
    """
    npt_data = pd.read_csv(csv_file, usecols=['Box Volume (nm^3)'])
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
    dcd_reporter = DCDReporter(
            f"results/{name_of_mixture}_NVTtraj.dcd",
            data_freq,
    )
    sim_nvt.reporters.append(dcd_reporter)
    if calc_stress_tensor:
        n_frames = nvt_steps // data_freq
        npz_stress = np.zeros((n_frames, 3, 3))
        for frame in range(n_frames):
            sim_nvt.step(data_freq)
            current_state = sim_nvt.context.getState(positions=True, velocities=True, forces=True, enforcePeriodicBox=True)
            current_tensor = find_stress_tensor(current_state, ((mean_len * 1e-9) ** 3), masses)
            npz_stress[frame] = current_tensor
        np.savez(f"results/{name_of_mixture}_stress.npz", stress=npz_stress, time=np.arange(n_frames)*data_freq*dt)
    else:
        sim_nvt.step(nvt_steps)
    return sim_nvt
