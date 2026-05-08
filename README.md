## What is this project about?
This project investigates the properties of Deep Eutectic Solvents (DES) as the electrolytes for the Li ion batteries using Molecular Dynamics (MD) along with GPU acceleration.

## Systems studied

 | DES | Composition |
 | --- | ----------- |
 | DMA | LiTFSI : N,N-Dimethylacetamide = 1:4 |
 | DMPU | LiTFSI : N,N′-Dimethylpropyleneurea = 1:4 |
 | FNMA | LiTFSI : N-methyl trifluoroacetamide = 1:4 |
 | TMU | LiTFSI : N,N,N′,N′-tetramethylurea = 1:4 |

Each system is studied in two states: 
- dry/ - Anhydrous (0% water content)
- wet/ - Hydrated (~5-10% water)

Furthermore, each system has its own default JSON configuration file.
## The project structure
```
├── data/    # The PDB and SDF
│   ├── separate/    # PDB and SDF of individual molecules
│   └── mix/    # Mixture PDB and packmol input file
├── src_code/    # The core logic
│   ├── preparation/    # Create & pack molecules
│   ├── simulation/    # MD simulations (NPT/NVT)
│   ├── analysis/    # Calculate properties 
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
│   ├── dmpu/
│   ├── fnma/ 
│   └── tmu/ 
├── environment.yml    # Conda/Micromamba 
├── requirements.txt    # pip
├── .gitignore
├── LICENCE    # MIT Licence
└── README.md
```

## The theoretical overview
### Cauchy stress tensor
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

#### The kinetic contribution
$$
\boldsymbol{\sigma}_{\mathrm{kinetic}}
=
\frac{1}{V}
\sum_i
m_i \,
\mathbf{v}_i \otimes \mathbf{v}_i
$$

where:

- $V$ is the system volume
- $m_i$ is the mass of particle $i$
- $\mathbf{v}_i$ is the velocity of particle $i$

#### The virial contribution
$$
\boldsymbol{\sigma}_{\mathrm{virial}}
=
\frac{1}{V}
\sum_i
\mathbf{r}_i \otimes \mathbf{F}_i
$$

where:

- $\mathbf{r}_i$ is the position vector of particle $i$
- $\mathbf{F}_i$ is the net force acting on particle $i$

#### Use case
Calculation of viscosity using the Green-Kubo method.
