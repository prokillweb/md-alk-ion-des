"""This file should serve as a generator of an OpenMM system based on composition"""
from src_code.utils.units import ps, K, br
from src_code.preparation.molecule_init import Molec
from openff.toolkit import ForceField, Topology
from openff.interchange import Interchange
from openmm import LangevinIntegrator, MonteCarloBarostat
from openmm.app import StateDataReporter
from sys import stdout
import time
"""
Components format
[{'name': '', 'smiles': '', 'path': '', 'number': X}...]
"""


def construct_sim_mixture(
    pdb_file: str, components: list, temperature: float,
    pressure: float, num_steps=10000
):
    """Construct the simulation"""
    start_time = time.perf_counter()
    all_mols = []
    for comp in components:
        mol = Molec(comp['smiles'], comp['name'])
        all_mols.append(mol * comp['number'])
    tplg = Topology.from_pdb(
        pdb_file,
        unique_molecules=[set(all_mols)]
    )
    ff = ForceField('openff-2.2.0.offxml')
    intcng = Interchange.from_smirnoff(force_field=ff, topology=tplg)
    temp = temperature * K
    pres = pressure * br
    friction = 1 / ps
    time_step = 0.002 * ps
    integrator = LangevinIntegrator(temp, friction, time_step)
    system = intcng.to_openmm_system()
    system.addForce(MonteCarloBarostat(pres, temp))
    simulation = intcng.to_openmm_simulation(integrator)
    simulation.minimizeEnergy()
    simulation.context.setVelocitiesToTemperature(temp)
    simulation.reporters.append(
        StateDataReporter(
            stdout, 1000, step=True, potentialEnergy=True,
            temperature=True
        )
    )
    simulation.step(num_steps)
    end_time = time.perf_counter()
    print(f'Elapsed time: {end_time - start_time:.2f} s')
