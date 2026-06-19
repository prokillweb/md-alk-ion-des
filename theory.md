# The theoretical overview

[English](theory.md) | [Qazaqşa](theory.kk.md)

## Stress tensor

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

$$\boldsymbol{\sigma}_{\mathrm{kinetic}} = \frac{1}{V}\sum_{i=1}^{N} m_i \mathbf{v}_i \otimes \mathbf{v}_i$$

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

## Mean Squared Displacement and Self-Diffusion Coefficient

$$\mathrm{MSD}(t) = \left\langle\frac{1}{N}\sum_{i=1}^{N}\left|\mathbf{r}_i(t)-\mathbf{r}_i(t_0)\right|^2\right\rangle$$

where:
- $N$ is the number of particles to be averaged
- $\mathbf{r}_i(t)$ is the position vector of particle $i$ at time $t$
- $\mathbf{r}_i(t_0)$ is the position vector of particle $i$ at $t_0$

$$D = \frac{1}{2d}\lim_{t \to \infty}\frac{d}{dt}\mathrm{MSD}(t)$$

where:
- $D$ is the self-diffusion coefficient
- $d$ is the dimensionality of the system (e.g., $d=3$ for a three-dimensional system)

### Note: 

Before calculating the MSD, the trajectory should be **unwrapped** to account for periodic boundary conditions, ensuring that the true displacement of particles is measured.

### Use case

Calculation of self-diffusion coefficients for Nernst-Einstein ionic conductivity.

## Ionic conductivity and Haven ratio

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

In practice, the Green-Kubo integral is evaluated over a finite correlation time window.

### Haven ratio

The Haven ratio provides information about ion-ion correlations and deviations from ideal independent ionic motion.

$$H_r = \frac{\sigma_{\mathrm{NE}}}{\sigma_{\mathrm{GK}}}$$

where:

- $\sigma_{\mathrm{GK}}$ is the ionic conductivity calculated using the Green-Kubo method
- $\sigma_{\mathrm{NE}}$ is the ionic conductivity calculated using the Nernst-Einstein method	

## Viscosity

### Green-Kubo viscosity

$$\eta = \frac{V}{k_B T}\int_0^\infty\left\langle P_{\alpha\beta}(t) P_{\alpha\beta}(0)\right\rangle dt$$

where:

- $V$ is the system volume
- $k_B$ is the Boltzmann constant
- $T$ is the temperature
- $P_{\alpha\beta}(t)$ is the off-diagonal component of the stress tensor at time $t$ (e.g., $P_{xy}(t)$, $P_{xz}(t)$, or $P_{yz}(t)$)

The off-diagonal stress tensor components $P_{\alpha\beta}$ correspond to the shear components of the stress tensor $\boldsymbol{\sigma}$.

In practice, the Green-Kubo integral is evaluated over a finite correlation time window.

### Use case

Calculation of viscosity using the Green-Kubo method by integrating the autocorrelation function of the off-diagonal stress tensor components.

## Coordination number

$$\mathrm{CN} = \int_0^{r_c} 4\pi r^2 g(r) \rho dr$$

where:

- $r_c$ is the distance of the first minimum in the radial distribution function $g(r)$
- $g(r)$ is the radial distribution function, which describes how density varies as a function of distance from a reference particle compared to the average density.
- $\rho$ is the number density of particles in the system (defined as $N/V$, where $N$ is the number of particles and $V$ is the system volume)

### Use case

Calculation of the coordination number for lithium and sodium ions with respect to solvent molecules to understand solvation structure and ion pairing in the DES electrolytes.

## Transference number

### Nernst-Einstein transference number

$$t_i = \frac{{z_i}^2 D_i N_i}{\sum_{j=1}^{M} {z_j}^2 D_j N_j}$$

where:

- $t_i$ is the transference number of ion species $i$
- $z_i$ is the charge number of ion species $i$
- $D_i$ is the self-diffusion coefficient of ion species $i$
- $N_i$ is the number of ions of species $i$ in the system
- $M$ is the total number of ion species in the system

### Green-Kubo transference number

## The Wiener-Khinchin theorem

The Wiener-Khinchin theorem states that the power spectral density (PSD) of a stationary random process is the Fourier transform of its autocorrelation function. Mathematically, this can be expressed as:

$$S(\omega) = \int_{-\infty}^{\infty} R(\tau) e^{-i \omega \tau} d\tau$$

where:

- $S(\omega)$ is the power spectral density at angular frequency $\omega$
- $R(\tau)$ is the autocorrelation function at time lag $\tau$

In practice, for a stationary process, the power spectral density can be estimated as the squared magnitude of the Fourier transform of a finite time series. Mathematically, this can be expressed as:

$$S(\omega) = |\mathcal{F}\{x(t)\}|^2$$

where:

- $x(t)$ is the original time series data
- $\mathcal{F}\{x(t)\}$ is the Fourier transform of $x(t)$

This allows one to compute the autocorrelation function by performing an inverse Fourier transform on the power spectral density, which can be efficiently calculated using Fast Fourier Transform (FFT) algorithms. Mathematically, this can be expressed as:

$$R(\tau) = \mathcal{F}^{-1}\{S(\omega)\}$$

where:

- $R(\tau)$ is the autocorrelation function at time lag $\tau$
- $\mathcal{F}^{-1}\{S(\omega)\}$ is the inverse Fourier transform of the power spectral density $S(\omega)$

## Use case

Efficient calculation of autocorrelation functions for stress tensor components and ionic current using the Wiener-Khinchin theorem, which allows for faster computation of viscosity and conductivity using the Green-Kubo method.