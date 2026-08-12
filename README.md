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
- 🎮 [CLI Commands Reference](#-cli-commands-reference)
- 📖 [Flags Glossary](#-flags-glossary)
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

## 🚀 Quick start
**Note**: The following commands are for the anhydrous (dry) DMA-LiTFSI system.

You can replace the `mixtures/dma/dry/li_config.json` path with any other system configuration file to run simulations for different DES systems.

> 🌐 **Note on language** 
> By default, the CLI uses english language. You can pass `--lang kk` to toggle the full terminal interface, interactive prompt steps, and help menus into kazakh language.
> 
> ```bash
> python main.py --lang kk --help
> python main.py run_all --lang kk --help
> ```

To run the full pipeline (preparation → simulation → analysis → plotting), execute the following command:

```bash
python main.py run_all --config mixtures/dma/dry/li_config.json --prep_count 1 --sim_count 1
```
To run the stages separately, you can use the following commands:
```bash
# Preparation stage
python main.py prepare --config mixtures/dma/dry/li_config.json --prep_count 1
```
```bash
# Simulation stage
python main.py simulate --config mixtures/dma/dry/li_config.json --sim_count 1
```
```bash
# Analysis stage
python main.py analyse --config mixtures/dma/dry/li_config.json
```
```bash
# Plotting stage
python main.py plot --config mixtures/dma/dry/li_config.json
```
After 4 stages, to obtain the final properties, you can run the following command:
```bash
# Finalisation stage
python main.py finalise --config mixtures/dma/dry/li_config.json
```
Additionally, if you want to run the same system with different parameters (e.g., temperature), you can use the `sweep` command. Mentioned command skips the `prepare` stage and runs the `simulate`, `analyse`, and `plot` stages at once.
```bash
# Skip preparation stage and run simulation, analysis, and plotting stages at once at 328K
python main.py sweep --config mixtures/dma/dry/li_config.json --sim_count 1 --temp 328
```
Finally, if you want to visualise the system using PyMOL GUI, you can run the following command:
```bash
# Visualisation stage
python main.py visualise --config mixtures/dma/dry/li_config.json --style spheres --bg_colour white
```

## 🎮 CLI Commands Reference 
Every command requires the `--config` argument to specify the system configuration file, but each command has its own specific parameters and flags.

<details>
<summary><b>View Subcommands and Flags (Click to expand)</b></summary>

*   **`run_all`**: Runs the full pipeline sequentially.
    *   *Required:* `--config`, `--prep_count`, `--sim_count`
    *   *Optional:* All Simulation Override Flags
*   **`sweep`**: Runs the simulation, analysis, and plotting steps with different simulation parameters (e.g., temperature, pressure, etc.)
    *   *Required:* `--config`, `--sim_count`
    *   *Optional:* All Simulation Override Flags
*   **`prepare`**: Prepares the system by creating and packing molecules.
    *   *Required:* `--config`, `--prep_count`
*   **`simulate`**: Runs MD simulations (NPT and NVT).
    *   *Required:* `--config`, `--sim_count`
    *   *Optional:* All Simulation Override Flags
*   **`analyse` / `plot`**: Post-simulation analysis and plotting.
    *   *Required:* `--config`
    *   *Optional:* `--rdf_pair`
*   **`finalise`**: Acquires final properties
    *   *Required:* `--config`
*   **`visualise`**: Visualises the system using PyMOL (Open-source) GUI.
    *   *Required:* `--config`
    *   *Optional:* `--style`, `--bg_colour`

</details>

## 📖 Flags Glossary
<details>
<summary><b>View Flag Descriptions (Click to expand)</b></summary>

### Core Flags

| Flag | Type | Description | Default |
| --- | --- | --- | --- |
| `--config` | `str` | Path to the JSON configuration file for the system. | Must be explicitly specified |
| `--lang` | `str` | CLI language ('en' or 'kk') | 'en' |

### Preparation Flags
*(Valid for `run_all` and `prepare`)*

| Flag | Type | Description |
| --- | --- | --- |
| `--prep_count` | `int` | Number of preparation run for packmol random seed. |

### Simulation Override Flags
*(Valid for `run_all`, `sweep`, and `simulate`)*

| Flag | Type | Description | Default |
| --- | --- | --- | --- |
| `--npt_steps` | `int` | Number of NPT simulation steps | 1.0 * 1e6 |
| `--nvt_steps` | `int` | Number of NVT simulation steps | 2.5 * 1e7 |
| `--temp` | `float` | Simulation temperature [K] | 298.15 |
| `--pres` | `float` | Simulation pressure [bar] | 1.0 |
| `--data_freq` | `int` | Frequency of data collection | 10 |
| `--dt` | `float` | Simulation time step [ps] | 0.002 |
| `--fric` | `float` | Friction coefficient / Collision frequency [ps⁻¹] | 1.0 |
| `--sim_count` | `int` | Number of simulation runs for NPT random seed. | Must be explicitly specified |

### Analysis & Plotting Flags
*(Valid for `analyse` and `plot`)*

| Flag | Type | Description | Default |
| --- | --- | --- | --- |
| `--rdf_pair` | `str` | Specify the atom pair for RDF calculation (e.g., `--rdf_pair LIT TFS:N1`) | None |

### Visualisation Flags
*(Valid for `visualise`)*

| Flag | Type | Description | Default |
| --- | --- | --- | --- |
| `--style` | `str` | Specify the 3D view style (e.g., `--style spheres`) | 'ball-and-stick' |
| `--bg_colour` | `str` | Specify the background colour (e.g., `--bg_colour white`) | 'black' |
| `--rdf_pair` | `str` | Specify the atom pair for selective rendering (e.g., `--rdf_pair LIT TFS:N1`) | None |

</details>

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

### 🏁 5. Finalisation
Define window for stress tensor ACF and ionic current ACF to calculate viscosity and conductivity, respectively. The final properties are then saved in a CSV file.

### 📽️ 6. Visualisation
Use PyMOL to visualise the molecular structures and trajectories of the DES systems, with options for different rendering styles and background colours.

## 🔬 Systems studied

 | DES | $Li^+$ ion compositions | $Na^+$ ion compositions |
 | --- | --- | --- |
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
├── src/    # The core logic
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
├── locales.py    # Language dictionary (EN, KK)
├── config_builder.py   # JSON configuration builder
├── environment.yml    # Conda/Micromamba environment
├── .gitignore
├── LICENCE    # MIT Licence
├── theory.md    # Theoretical background and equations (english)
├── README.md    # README (english)
├── theory.kk.md    # Theoretical background and equations (kazakh)
└── README.kk.md    # README (kazakh)
```

## 🧩 Generating new configurations

If you want to add a new system configuration, you can use the `config_builder.py` script to generate the JSON configuration file.
To proceed, run the following command:

```python
python config_builder.py
```

To use kazakh version, run the following command:

```python
python config_builder.py --lang kk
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


