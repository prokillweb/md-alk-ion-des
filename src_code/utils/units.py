"""The units and constants for molecular simulations."""
from openmm.unit import (
    femto, pico, nano, joule, milli, kilo, second, kelvin, angstrom,
    gram, bar, atmosphere, dalton, pascal, newton, kilojoule_per_mole,
    ampere, volt, meter, elementary_charge
)
# Reference:  https://physics.nist.gov/cuu/Constants/index.html
k_B = 1.380649e-23  # Boltzmann constant [J*K^-1]
N_A = 6.02214076e23  # Avogadro constant [mol^-1]
q_e = 1.602176634e-19  # Elementary charge [C]
e_0 = 8.8541878188e-12  # Permittivity of free space [F*m^-1]
h = 6.62607015e-34  # Planck constant[J*s]
c = 2.99792458e8  # Speed of light in vacuum [m*s^-1]
m_e = 9.1093837139e-31  # Mass of electron [kg]
amu = 1.66053906892e-27  # The atomic mass unit [kg]
# Time
s = second
fs = femto * second
ps = pico * second
ns = nano * second
ms = milli * second
# Length
A = angstrom
m = meter
pm = pico * meter
nm = nano * meter
# Mass
g = gram
kg = kilo * gram
Da = dalton
# Temperature
K = kelvin
# Pressure
br = bar
atm = atmosphere
Pa = pascal
kPa = kilo * pascal
# Force
N = newton
kJ_mol_nm = kilojoule_per_mole / nm
# Energy
J = joule
kJ_mol = kilojoule_per_mole
# Viscosity
Pa_s = pascal * second
cP = milli * pascal * second
# Electrical Conductivity and charge
S_m = ampere / (volt * meter)
C = ampere * second
e = elementary_charge
