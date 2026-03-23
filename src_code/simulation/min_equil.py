"""The script for the NPT/NVT and equilibration of simulation and system"""
from openff.interchange import Interchange
from openmm import LangevinIntegrator, MonteCarloBarostat, Vec3, Platform
from openmm.app import StateDataReporter, DCDReporter
import numpy as np
import pandas as pd
from src_code.utils.units import nm


def run_npt(
    interchange: Interchange,
    positions,
    temperature=298.15,
    pressure=1,
    fric=1,
    dt=0.002,
    npt_steps=10000
):
    """
    Run the NPT equilibration
    (K)(bar)(ps^-1)(ps)
    Return the masses and final positions after NPT equilibration
    """
    data_freq = 100
    plat = Platform.getPlatformByName('CUDA')
    propers = {'Precision': 'mixed'}
    integrator_npt = LangevinIntegrator(temperature, fric, dt)
    sim_npt = interchange.to_openmm_simulation(integrator_npt, platform=plat,
                                               properties=propers)
    syst = sim_npt.system
    barostat = MonteCarloBarostat(pressure, temperature)
    syst.addForce(barostat)
    sim_npt.context.reinitialize(preserveState=True)
    sim_npt.context.setPositions(positions)
    sim_npt.minimizeEnergy()
    sim_npt.context.setVelocitiesToTemperature(temperature)
    state_reporter = StateDataReporter(
        "results/data.csv",
        data_freq,
        step=True,
        potentialEnergy=True,
        temperature=True,
        volume=True
    )
    sim_npt.reporters.append(state_reporter)
    sim_npt.step(npt_steps)
    masses = np.array(
        [syst.getParticleMass(i)
         for i in range(syst.getNumParticles())]
    )
    final_state = sim_npt.context.getState(positions=True)
    final_positions = final_state.getPositions(asNumpy=True)
    return masses, final_positions


def run_nvt(
    csv_file: str,
    interchange: Interchange,
    npt_positions,
    masses_atoms,
    temperature=298.15,
    fric=1,
    dt=0.002,
    nvt_steps=50000
):
    """
    Run the NVT equilibration
    (K)(ps^-1)(ps)
    """
    data = pd.read_csv(csv_file, usecols=['Box Volume (nm^3)'])
    volumes = data.tail(int(len(data) * 0.25)).to_numpy()
    mean_len = (np.mean(volumes)) ** (1/3)
    a = Vec3(mean_len, 0, 0) * nm
    b = Vec3(0, mean_len, 0) * nm
    c = Vec3(0, 0, mean_len) * nm
    data_freq = 1000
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
        "results/traj.dcd",
        data_freq,
    )
    sim_nvt.reporters.append(dcd_reporter)
    sim_nvt.step(nvt_steps)
    return sim_nvt, masses_atoms
