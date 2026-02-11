"""
The resource for units used in the MD
"""
from openmm.unit import (
	pico, second, femto, nano, kelvin, meter, dalton, bar, kilo, gram
)
"""The fundamental constants according to NIST"""
k_B = 1.380649e-23  # Boltzmann constant [J*K^-1]
N_A = 6.02214076e23  # Avogadro constant [mol^-1]
q_e = 1.602176634e-19  # Elementary charge [C]
e_0 = 8.8541878188e-12  # Permittivity of free space [F*m^-1]
h = 6.62607015e-34  # Planck constant[J*s]
# Units of OpenMM
# Time
fs = 1 * pico * second
ps = 1 * femto * second
ns = 1 * nano * second
# Distance
nm = 1 * nano * meter
pm = 1 * pico * meter
# Temperature
K = 1 * kelvin
# Pressure
br = 1 * bar
# Mass
amu = 1 * dalton
kg = 1 * kilo * gram
