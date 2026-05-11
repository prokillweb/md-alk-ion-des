# What is this project about?
This project investigates the properties of Deep Eutectic Solvents (DES) as electrolytes for lithium-ion and sodium-ion batteries using Molecular Dynamics (MD) simulations with GPU acceleration.

# The pipeline
## 1. Preparation
Create molecular structures for the DES components and ions, and pack them into a simulation box using Packmol.
## 2. Simulation
Run MD simulations in both NPT (constant pressure and temperature) and NVT (constant volume and temperature) ensembles to equilibrate the system and collect trajectory data and stress tensor/ionic current data optionally.
## 3. Analysis
Calculate various properties from the NPT/NVT simulations, including:
   - Stress tensor components for viscosity calculations
   - Mean squared displacement (MSD) for self-diffusion coefficients
   - Ionic current density for conductivity calculations
   - Radial distribution functions (RDF) for coordination number analysis
## 4. Graphing
Generate plots to visualise the results, such as:
   - MSD vs. time for diffusion analysis
   - Stress tensor autocorrelation functions for viscosity analysis
   - Ionic current autocorrelation functions for conductivity analysis
   - RDF plots for coordination number analysis

# Systems studied

 | DES | Li ion compositions | Na ion compositions |
 | --- | ----------- | ---------- |
 | DMA | LiTFSI : N,N-Dimethylacetamide = 1:4 | NaTFSI : N,N-Dimethylacetamide = 1:4 |
 | DMPU | LiTFSI : N,N′-Dimethylpropyleneurea = 1:4 | NaTFSI : N,N′-Dimethylpropyleneurea = 1:4 |
 | FNMA | LiTFSI : N-methyl trifluoroacetamide = 1:4 | NaTFSI : N-methyl trifluoroacetamide = 1:4 |
 | TMU | LiTFSI : N,N,N′,N′-tetramethylurea = 1:4 |	 NaTFSI : N,N,N′,N′-tetramethylurea = 1:4 |

Each system is studied in two states: 
- dry/ - Anhydrous (0% water content)
- wet/ - Hydrated (~5-10% water)

Furthermore, each system has its own default JSON configuration file.
# The project structure
```
├── data/    # The PDB and SDF
│   ├── separate/    # PDB and SDF of individual molecules
│   └── mix/    # Mixture PDB and packmol input file
├── src_code/    # The core logic
│   ├── preparation/    # Create & pack molecules
│   ├── simulation/    # MD simulations (NPT/NVT)
│   ├── analysis/    # Calculate properties 
│   ├── graphing/    # Plotting functions
│   └── utils/    # Validation, units, plots
├── mixtures/    # System configurations
│   ├── dma/
│   │   ├── dry/    # Anhydrous
│   │   └── wet/    # Hydrated
│   ├── dmpu/
│   │   ├── dry/    # Anhydrous
│   │   └── wet/    # Hydrated
│   ├── fnma/
│   │   ├── dry/    # Anhydrous
│   │   └── wet/    # Hydrated
│   └── tmu/
│       ├── dry/    # Anhydrous
│       └── wet/    # Hydrated
├── tests/    # Unit tests (pytest)
├── results/    # Output data (CSV, DCD, NPZ, plots)
│   ├── dma/ 
│   │   ├── dry/   
│   │   └── wet/                
│   ├── dmpu/
│   │   ├── dry/   
│   │   └── wet/   
│   ├── fnma/ 
│   │   ├── dry/    
│   │   └── wet/    
│   └── tmu/ 
│       ├── dry/   
│       └── wet/    
├── environment.yml    # Conda/Micromamba environment
├── requirements.txt    # Pip dependencies
├── .gitignore
├── LICENCE    # MIT Licence
└── README.md   
```
# File formats
## Input files
- `config.json` ── System configuration and simulation parameters
- `*.pdb` ── Molecular Structure (PDB format, for mixture)
- `*.sdf` ── Molecular Structure (SDF format, for explicit bond orders)
## Output files
- `*.csv` ── Thermodynamic data from NPT simulations (potential energy, temperature, volume)
- `*.dcd` ── Trajectory files (Atom coordinates at each frame)
- `*.npz` ── Stress tensor / Ionic current density at each frame
# The theoretical overview
## The stress tensor
$$
\boldsymbol{\sigma} =
\begin{bmatrix}
\sigma_{xx} & \sigma_{xy} & \sigma_{xz} \\
\sigma_{yx} & \sigma_{yy} & \sigma_{yz} \\
\sigma_{zx} & \sigma_{zy} & \sigma_{zz}
\end{bmatrix}
$$

where:

- $\sigma_{xx}, \sigma_{yy}, \sigma_{zz}$ are the **normal stress components**
- $\sigma_{xy}, \sigma_{xz}, \sigma_{yz}, \sigma_{yx}, \sigma_{zx}, \sigma_{zy}$ are the **shear stress components**

### The kinetic contribution
$$\boldsymbol{\sigma}_{\mathrm{kinetic}} = \frac{1}{V}\sum_{i=1}^{N} m_i \,\mathbf{v}_i \otimes \mathbf{v}_i$$

where:

- $V$ is the system volume
- $m_i$ is the mass of particle $i$
- $\mathbf{v}_i$ is the velocity of particle $i$

### The virial contribution
$$\boldsymbol{\sigma}_{\mathrm{virial}} = \frac{1}{V}\sum_{i=1}^{N}\mathbf{r}_i \otimes \mathbf{F}_i$$

where:

- $\mathbf{r}_i$ is the position vector of particle $i$
- $\mathbf{F}_i$ is the net force acting on particle $i$

### Use case
Calculation of viscosity using the Green-Kubo method.
## The mean squared displacement and self-diffusion coefficient
$$\mathrm{MSD}(t) = \left\langle\frac{1}{N}\sum_{i=1}^{N}\left|\mathbf{r}_i(t)-\mathbf{r}_i(t_0)\right|^2\right\rangle$$

where:
- $N$ is the number of particles to be averaged
- $\mathbf{r}_i(t)$ is the position vector of particle $i$ at time $t$
- $\mathbf{r}_i(t_0)$ is the position vector of particle $i$ at $t_0$

$$D = \frac{1}{2d}\lim_{t \to \infty}\frac{d}{dt}\mathrm{MSD}(t)$$

where:
- $D$ is the self-diffusion coefficient
- $d$ is the dimensionality of the system (e.g., $d=3$ for a three-dimensional system)

### Use case
Calculation of self-diffusion coefficients for Nernst-Einstein ionic conductivity.
## The ionic conductivity and Haven ratio
### Nernst-Einstein conductivity
$$\sigma_{\mathrm{NE}} = \frac{e^2}{V k_B T}\sum_{i=1}^{N} z_i^2 D_i N_i$$

where:
- $e$ is the elementary charge
- $V$ is the system volume
- $k_B$ is the Boltzmann constant
- $T$ is the temperature
- $z_i$ is the charge number of ion species $i$ (in proton charges)
- $D_i$ is the self-diffusion coefficient of ion species $i$
- $N_i$ is the number of ions of species $i$ in the system

### Green-Kubo conductivity
$$\sigma_{\mathrm{GK}} = \frac{1}{3 V k_B T}\int_0^\infty\left\langle\mathbf{J}(t) \cdot \mathbf{J}(0)\right\rangle dt$$

where:
- $\mathbf{J}(t)$ is the total ionic current at time $t$, defined as:

$$\mathbf{J}(t) = \sum_{i=1}^{N} q_i \mathbf{v}_i(t)$$

where:
- $q_i$ is the charge of ion species $i$ (in Coulombs)
- $\mathbf{v}_i(t)$ is the velocity of ion $i$ at time $t$

### Haven ratio
$$H_r = \frac{\sigma_{\mathrm{NE}}}{\sigma_{\mathrm{GK}}}$$

where:
- $\sigma_{\mathrm{GK}}$ is the ionic conductivity calculated using the Green-Kubo method
- $\sigma_{\mathrm{NE}}$ is the ionic conductivity calculated using the Nernst-Einstein method

### Use case
Calculation of ionic conductivity using both Nernst-Einstein and Green-Kubo methods for comparison
## The viscosity
### Green-Kubo viscosity
$$\eta = \frac{V}{k_B T}\int_0^\infty\left\langle P_{\alpha\beta}(t) P_{\alpha\beta}(0)\right\rangle dt$$

where:
- $V$ is the system volume
- $k_B$ is the Boltzmann constant
- $T$ is the temperature
- $P_{\alpha\beta}(t)$ is the off-diagonal component of the stress tensor at time $t$ (e.g., $P_{xy}(t)$, $P_{xz}(t)$, or $P_{yz}(t)$)

### Use case
Calculation of viscosity using the Green-Kubo method by integrating the autocorrelation function of the off-diagonal stress tensor components.

## The Coordination number
$$\mathrm{CN} = \int_0^{r_c} 4\pi r^2 g(r) \rho dr$$

where:
- $r_c$ is the distance of the first minimum in the radial distribution function $g(r)$
- $g(r)$ is the radial distribution function, which describes how particle density varies as a function of distance from a reference particle
- $\rho$ is the number density of particles in the system (defined as $N/V$, where $N$ is the number of particles and $V$ is the system volume)
### Use case
Calculation of the coordination number for lithium and sodium ions with respect to solvent molecules to understand solvation structure and ion pairing in the DES electrolytes.


# Licence
This project is licensed under the MIT Licence. See the [LICENCE](LICENCE) file for details.

