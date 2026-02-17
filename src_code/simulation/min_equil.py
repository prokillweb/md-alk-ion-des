"""The script for the minimisation and equilibration of simulation and system"""
from openff.interchange import Interchange
from openmm import LangevinIntegrator, MonteCarloBarostat
from openmm.app import StateDataReporter
from src_code.utils.units import nm
import numpy as np


def min_equilibrate(
    interchange: Interchange,
    temperature: float,
    pressure: float,
    fric: float,
    dt: float,
    positions,
    num_steps=1000
):
    """temperature (K), pressure (bar), friction (ps^-1), dt (ps), positions (np arr i guess?)"""
    data_freq = 100
    integrator = LangevinIntegrator(temperature, fric, dt)
    simulation = interchange.to_openmm_simulation(integrator)
    syst = simulation.system
    syst.addForce(MonteCarloBarostat(pressure, temperature))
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
    simulation.step(num_steps)
    state = simulation.context.getState(
        positions=True,
        enforcePeriodicBox=True
    )
    box_vectors = state.getPeriodicBoxVectors()
    a = box_vectors[0].value_in_unit(nm)
    b = box_vectors[1].value_in_unit(nm)
    c = box_vectors[2].value_in_unit(nm)
    volume = np.dot(a, np.cross(b, c))
    print(f'Final volume: {volume}')
    return simulation, volume
