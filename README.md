# IonDES 🧪

[English](README.md) | [Qazaqşa](README.kk.md)

The molecular dynamics workflow for investigating Deep Eutectic Solvents (DES) as electrolytes for lithium-ion and sodium-ion batteries using OpenMM/OpenFF and GPU-acceleration.

## Table of contents

- 🧬 [About](#about)
- ✨ [Features](#features)
- 🚧 [Project status](#project-status)
- 🛠️ [Prerequisites](#prerequisites)
- 📥 [Installation](#installation)
- 🚀 [Quick start](#quick-start)
- 🔄 [The pipeline](#the-pipeline)
- 🔬 [Systems studied](#systems-studied)
- 📁 [Project structure](#project-structure)
- ⚙️ [Configuration files](#configuration-files)
- 📄 [File formats](#file-formats)
- 🧠 [Simulation methodology](#simulation-methodology)
- ⚖️ [Licence](#licence)

## 🧬 About
This project investigates the properties of Deep Eutectic Solvents (DES) as electrolytes for lithium-ion and sodium-ion batteries using Molecular Dynamics (MD) simulations with GPU acceleration.

## ✨ Features

- GPU-accelerated MD simulations using CUDA
- Support for Li⁺ and Na⁺ DES electrolyte systems
- Automated preparation → simulation → analysis → plotting workflow
- NPT and NVT ensembles
- RDF, MSD, conductivity, and viscosity analysis
- JSON-based configurable systems
- OpenMM/OpenFF integration

## 🚧 Project status
This project is currently under active development.
APIs, file formats, and workflows are subject to change.

## 🛠️ Prerequisites

- WSL2 (for Windows users)
- Micromamba/Conda for environment management
- Packmol for structure preparation
- Python libraries: OpenMM, OpenFF, NumPy, Pandas, Matplotlib, etc. (see `environment.yml` and `requirements.txt` for full list)

## 📥 Installation

This project requires WSL2 (for Windows users) and Micromamba/Conda for environment management.
1. Clone the repository:

```bash
git clone https://github.com/prokillweb/md-alk-ion-des.git
cd md-alk-ion-des
```

2. Create and activate the environment using Micromamba:

```bash
micromamba env create -f environment.yml
micromamba activate md-env
```
## 🚀 Quick start

Note: The following example is for the anhydrous DMA-LiTFSI system. You can replace the configuration file with the corresponding one for other systems (e.g., `dma/wet/na_config.json` for the hydrated DMA-NaTFSI system).

To run the full pipeline for all systems, use the following command:

```bash
python main.py run_all --config mixtures/dma/dry/li_config.json
```

Instead of `run_all`, you can also run each step separately using `prepare`, `simulate`, `analyse`, and `plot` commands.

```bash
# Preparation step
python main.py prepare --config mixtures/dma/dry/li_config.json
```

```bash
# Simulation step
python main.py simulate --config mixtures/dma/dry/li_config.json
```

```bash
# Analysis step
python main.py analyse --config mixtures/dma/dry/li_config.json
```

```bash
# Plotting step
python main.py plot --config mixtures/dma/dry/li_config.json
```

Furthermore, if you want to run the same system with different parameters (e.g., temperature), you might also use the `sweep` command which is equivalent to the `simulate`, `analyse`, and `plot` stages called sequentially while skipping `prepare` stage for efficiency.

```bash
# Skip preparation and run simulation, analysis, and plotting at once
python main.py sweep --config mixtures/dma/dry/li_config.json
```

## 🔄 The pipeline

### 🧩 1. Preparation
Create molecular structures for the DES components and ions, and pack them into a simulation box using Packmol.

### ⚡ 2. Simulation 
Run MD simulations in both NPT (constant pressure and temperature) and NVT (constant volume and temperature) ensembles to equilibrate the system and collect trajectory, stress tensor, and ionic current data optionally

### 📊 3. Analysis 
Calculate various properties from the NPT/NVT simulations, including:
   - Stress tensor components for viscosity calculations
   - Mean squared displacement (MSD) for self-diffusion coefficients
   - Ionic current for conductivity calculations
   - Radial distribution functions (RDF) for coordination number analysis

### 📈 4. Plotting 
Generate plots to visualise the results, such as:
   - MSD vs. time for diffusion analysis
   - Stress tensor autocorrelation functions for viscosity analysis
   - Ionic current autocorrelation functions for conductivity analysis
   - RDF plots for coordination number analysis

## 🔬 Systems studied

 | DES | $Li^+$ ion compositions | $Na^+$ ion compositions |
 | --- | ----------- | ---------- |
 | DMA | $LiTFSI$ : $N,N-Dimethylacetamide$ = 1:4 | $NaTFSI$ : $N,N-Dimethylacetamide$ = 1:4 |
 | DMPU | $LiTFSI$ : $N,N′-Dimethylpropyleneurea$ = 1:4 | $NaTFSI$ : $N,N′-Dimethylpropyleneurea$ = 1:4 |
 | FNMA | $LiTFSI$ : $N-methyl trifluoroacetamide$ = 1:4 | $NaTFSI$ : $N-methyl trifluoroacetamide$ = 1:4 |
 | TMU | $LiTFSI$ : $N,N,N′,N′-tetramethylurea$ = 1:4 |	$NaTFSI$ : $N,N,N′,N′-tetramethylurea$ = 1:4 |

Each system is studied in two states: 
- `dry/` - Anhydrous (0% water content)
- `wet/` - Hydrated (x% water content)

Furthermore, each system has its own default JSON configuration file.

## 📁 Project structure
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
├── theory.md    # Theoretical background and equations (english)
├── README.md    # README (english)
├── theory.qz.md    # Theoretical background and equations (kazakh)
└── README.qz.md    # README (kazakh)
```

## ⚙️ Configuration files

Each system contains a JSON configuration file defining:
- molecular composition,
- simulation parameters,
- output paths,
- preparation settings.

### Example

```json
{
    "system_name": "li_dma_dry",
    "molecules": [
        {
            "smiles": "[Li+]",
            "mol_name": "li",
            "number": 100,
            "charge": 1
        },
        {
            "smiles": "C(F)(F)(F)S(=O)(=O)[N-]S(=O)(=O)C(F)(F)F",
            "mol_name": "tfsi",
            "number": 100,
            "charge": -1
        },
        {
            "smiles": "CN(C)C(C)=O",
            "mol_name": "dma",
            "number": 400,
            "charge": 0
        }
    ],

    "simulation": {
        "temperature_K": 298.15,
        "pressure_bar": 1.0,
        "dt_ps": 0.002,
        "friction_inv_ps": 1.0,
        "npt_steps": 100000,
        "nvt_steps": 100000
    }
}
```

## 📄 File formats

### Input files
- `config.json` ── System configuration and simulation parameters
- `*.pdb` ── Molecular Structure (PDB format, for mixture)
- `*.sdf` ── Molecular Structure (SDF format, for explicit bond orders)

### Output files
- `*.csv` ── Thermodynamic data from NPT simulations (potential energy, temperature, volume) and the analysis results (diffusion, conductivity, viscosity, etc.)
- `*.dcd` ── Trajectory files (Atom coordinates at each frame)
- `*.npz` ── Stress tensor / Ionic current density at each frame
- `*.png` ── Plots (MSD, RDF, etc.)

## 🧠 Simulation methodology

- Molecular dynamics simulations are performed using OpenMM/OpenFF.
- Periodic boundary conditions (PBC) are applied 
- NPT simulation uses a `LangevinIntegrator` together with a `MonteCarloBarostat` for density equilibration.
- NVT simulation uses a `LangevinIntegrator` for production data collection.
- NPT simulation is used to equilibrate the system density and obtain the equilibrium simulation volume.
- NVT simulation is subsequently performed at the equilibrated volume to collect trajectory, stress tensor, and ionic current data for transport-property analysis.
- GPU acceleration is supported through CUDA.

## ⚖️ Licence
This project is licensed under the MIT Licence. See the [LICENCE](LICENCE) file for details.