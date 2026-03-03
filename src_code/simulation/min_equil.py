"""The script for the minimisation and equilibration of simulation and system"""
from openff.interchange import Interchange
from openmm import LangevinIntegrator, MonteCarloBarostat
from openmm.app import StateDataReporter
import numpy as np
# import pandas as pd


def run_npt(
    interchange: Interchange,
    temperature: float,
    pressure: float,
    fric: float,
    dt: float,
    positions,
    npt_steps=50000
):
    """Run the NPT equilibration"""
    data_freq = 100
    integrator = LangevinIntegrator(temperature, fric, dt)
    simulation = interchange.to_openmm_simulation(integrator)
    syst = simulation.system
    barostat = MonteCarloBarostat(pressure, temperature)
    syst.addForce(barostat)
    simulation.context.reinitialize(preserveState=True)
    simulation.context.setPositions(positions)
    simulation.minimizeEnergy()
    simulation.context.setVelocitiesToTemperature(temperature)
    state_reporter = StateDataReporter(
        "results/data.csv",
        data_freq,
        step=True,
        potentialEnergy=True,
        temperature=True,
        volume=True
    )
    simulation.reporters.append(state_reporter)
    simulation.step(npt_steps)
    barostat.setFrequency(0)
    masses = np.array(
        [syst.getParticleMass(i)
         for i in range(syst.getNumParticles())]
    )
    return simulation, masses


def run_nvt(csv_file: str):
    """Run the NVT equilibration"""
    # data = pd.read_csv(csv_file, usecols='Box Volume (nm^3)')
    # volumes = data.tail(int(len(data) * 0.25)).to_numpy()
    # mean_vol = np.mean(volumes)
    pass
