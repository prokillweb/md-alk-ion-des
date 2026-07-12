# IonDES 🧪

[English](README.md) | [Qazaqşa](README.kk.md)

The molecular dynamics workflow for investigating Deep Eutectic Solvents (DES) as electrolytes for lithium-ion and sodium-ion batteries using OpenMM/OpenFF and GPU-acceleration.

## Table of contents

- 🧬 [About](#-about)
- ✨ [Features](#-features)
- 🚧 [Project status](#-project-status)
- 🛠️ [Prerequisites](#️-prerequisites)
- 📥 [Installation](#-installation)
- ☁️ [The Google Colab](#️-the-google-colab)
- 🚀 [Quick start](#-quick-start)
- 🔄 [The pipeline](#-the-pipeline)
- 🔬 [Systems studied](#-systems-studied)
- 📁 [Project structure](#-project-structure)
- 🧩 [Generating new configurations](#-generating-new-configurations)
- ⚙️ [Configuration files](#️-configuration-files)
- 📄 [File formats](#-file-formats)
- 🧠 [Simulation methodology](#-simulation-methodology)
- ⚖️ [Licence](#️-licence)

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

## ☁️ The Google Colab

If you do not have access to a local GPU, you can run this repository on Google Colab's free-tier T4 GPU.

There are two ways to proceed:

### Running via Google Drive (Recommended)
This approach mounts your Google Drive (`MyDrive`) so that all generated data is permanently saved.

#### 1. Configure the Runtime
* Open your Colab notebook
* Go to **Runtime** > **Change runtime type**
* Select **T4 GPU** under Hardware accelerator and click **Save**

#### 2. Verify GPU Acceleration
Run the following command to confirm that the CUDA driver is active:
```bash
!nvidia-smi
```

#### 3. Mount the Google Drive
Connect your virtual machine to your personal Google Drive storage:
```python
from google.colab import drive
drive.mount("/content/drive")
```

#### 4. Clone and Navigate to the repository
Clone the codebase directly into your Drive directory so your progress is preserved:
```bash
%cd /content/drive/MyDrive/
!git clone https://github.com/prokillweb/md-alk-ion-des.git
%cd md-alk-ion-des
```

#### 5. Initialise condacolab
Install Mamba and Conda management into the active Colab session:
```bash
!pip install -q condacolab
```
```python
import condacolab
condacolab.install()
```
*Note: The Colab will automatically restart after this step. This is normal and expected.*

#### 6. Set up the environment
```bash
!mamba env update -n base -f environment.yml
```

### Running via Temporary Storage (Faster setup, no saving)
Use this approach if you want to test the code quickly or run a short task. Any files generated will be permanently deleted when the Colab session ends.

#### 1. Configure the Runtime
* Open your Colab notebook.
* Go to **Runtime** > **Change runtime type**.
* Select **T4 GPU** under Hardware accelerator and click **Save**.

#### 2. Clone and Navigate to the Repository
Clone the codebase directly into Colab's temporary scratch space:
```bash
!git clone https://github.com/prokillweb/md-alk-ion-des.git
%cd md-alk-ion-des
```

#### 3. Initialise condacolab
```bash
!pip install -q condacolab
```
```python
import condacolab
condacolab.install()
```
*Note: The Colab will automatically restart after this step. This is normal and expected.*

#### 4. Set up the environment
```bash
!mamba env update -n base -f environment.yml
```

## 🚀 Quick start

### 📌 Crucial Step: Navigate to Working Directory
Because `condacolab` restarts the notebook kernel, Colab loses track of your active folder path. You **must** run the correct navigation command below based on your chosen setup method before executing any scripts:

**If you used Method 1 (Google Drive):**
```bash
%cd /content/drive/MyDrive/md-alk-ion-des
```

**If you used Method 2 (Temporary Storage):**
```bash
%cd /content/md-alk-ion-des
```

Note: The following example is for the anhydrous DMA-LiTFSI system. You can replace the configuration file with the corresponding one for other systems (e.g., `dma/wet/na_config.json` for the hydrated DMA-NaTFSI system).

To run the full pipeline for all systems, use the following command:

```bash
!python main.py run_all --config mixtures/dma/dry/li_config.json
```

Instead of `run_all`, you can also run each step separately using `prepare`, `simulate`, `analyse`, and `plot` commands.

```bash
# Preparation step
!python main.py prepare --config mixtures/dma/dry/li_config.json
```

```bash
# Simulation step
!python main.py simulate --config mixtures/dma/dry/li_config.json
```

```bash
# Analysis step
!python main.py analyse --config mixtures/dma/dry/li_config.json
```

```bash
# Plotting step
!python main.py plot --config mixtures/dma/dry/li_config.json
```

Furthermore, if you want to run the same system with different parameters (e.g., temperature), you might also use the `sweep` command which is equivalent to the `simulate`, `analyse`, and `plot` stages called sequentially while skipping `prepare` stage for efficiency.

```bash
# Skip preparation and run simulation, analysis, and plotting at once
!python main.py sweep --config mixtures/dma/dry/li_config.json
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
│   ├── plotting/    # Plotting functions
│   └── utils/    # Validation, units, plots
├── mixtures/    # System configurations
│   ├── dma/
│   │   ├── dry/    # Anhydrous
│   │   └── wet/    # Hydrated
│   ├── dmpu/
│   │   ├── dry/   
│   │   └── wet/   
│   ├── fnma/
│   │   ├── dry/    
│   │   └── wet/    
│   └── tmu/
│       ├── dry/   
│       └── wet/    
├── tests/    # Unit tests (pytest)
├── results/    # Output data (CSV, DCD, NPZ, PNG)
│   ├── dma/ 
│   │   ├── dry/
│   │   │   ├── files/    # NPZ, DCD, CSV files
│   │   │   └── plots/    # PNG plots
│   │   └── wet/  
│   │       ├── files/
│   │       └── plots/           
│   ├── dmpu/
│   │   ├── dry/  
│   │   │   ├── files/
│   │   │   └── plots/
│   │   └── wet/
│   │       ├── files/
│   │       └── plots/   
│   ├── fnma/ 
│   │   ├── dry/  
│   │   │   ├── files/
│   │   │   └── plots/  
│   │   └── wet/ 
│   │       ├── files/
│   │       └── plots/   
│   └── tmu/ 
│       ├── dry/  
│       │   ├── files/
│       │   └── plots/ 
│       └── wet/ 
│           ├── files/
│           └── plots/
├── main.py  
├── config_builder.py   # JSON configuration builder
├── environment.yml    # Conda/Micromamba environment
├── requirements.txt    # Pip dependencies
├── .gitignore
├── LICENCE    # MIT Licence
├── theory.md    # Theoretical background and equations (english)
├── README.md    # README (english)
├── theory.qz.md    # Theoretical background and equations (kazakh)
└── README.qz.md    # README (kazakh)
```

## 🧩 Generating new configurations

If you want to add a new system configuration, you can use the `config_builder.py` script to generate the JSON configuration file.
To proceed, run the following command:

```python
python config_builder.py
```

An interactive prompt will guide you through the process of specifying the molecular composition, while the default simulation parameters and output paths will be automatically set. You can also modify the generated JSON file with `simulate` subcommand to adjust simulation parameters as needed.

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
        "data_freq": 10,
        "dt_ps": 0.002,
        "friction_inv_ps": 1.0,
        "npt_steps": 1000000,
        "nvt_steps": 25000000
    }
}
```

## 📄 File formats

### Input files
- `*.json` ── System configuration and simulation parameters
- `*.pdb` ── Molecular Structure (PDB format, for mixture)
- `*.sdf` ── Molecular Structure (SDF format, for explicit bond orders)

### Output files
- `*.csv` ── Thermodynamic data from NPT simulations (potential energy, temperature, volume) and the analysis results (diffusion, conductivity, viscosity, etc.)
- `*.dcd` ── Trajectory files (Atom coordinates at each frame)
- `*.npz` ── Stress tensor / Ionic current density / MSD / RDF / etc. at each frame
- `*.png` ── Plots (MSD, RDF, ACFs, etc.)

## 🧠 Simulation methodology

- Molecular dynamics simulations are performed using OpenMM/OpenFF.
- Periodic boundary conditions (PBC) are applied 
- NPT simulation uses a `LangevinIntegrator` together with a `MonteCarloBarostat` for density equilibration.
- NVT simulation uses a `NoseHooverIntegrator` for production data collection.
- NPT simulation is used to equilibrate the system density and obtain the equilibrium simulation volume.
- NVT simulation is subsequently performed at the equilibrated volume to collect trajectory, stress tensor, and ionic current data for transport-property analysis.
- GPU acceleration is supported through CUDA.

## ⚖️ Licence
This project is licensed under the MIT Licence. See the [LICENCE](LICENCE) file for details.