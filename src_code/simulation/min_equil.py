"""The script for the minimisation and equilibration of simulation and system"""
from openff.interchange import Interchange
from openmm import LangevinIntegrator, MonteCarloBarostat
from openmm.app import StateDataReporter
from src_code.utils.units import m
import numpy as np


def min_equilibrate(
    interchange: Interchange,
    temperature: float,
    pressure: float,
    fric: float,
    dt: float,
    positions,
    npt_steps=50000
):
    """(K)(bar)(ps^-1)(ps)(np arr i guess?)"""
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
    # RUN NPT AND TRACK VOLUME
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
    state = simulation.context.getState(
        velocities=True,
        positions=True,
        forces=True,
        enforcePeriodicBox=True
    )
    barostat.setFrequency(0)
    masses = np.array(
        [syst.getParticleMass(i)
         for i in range(syst.getNumParticles())]
    )
    box_vectors_m = state.getPeriodicBoxVectors()
    a = box_vectors_m[0].value_in_unit(m)
    b = box_vectors_m[1].value_in_unit(m)
    c = box_vectors_m[2].value_in_unit(m)
    volume = np.dot(a, np.cross(b, c))
    print(f'Final volume: {volume}')
    return simulation, volume, masses
