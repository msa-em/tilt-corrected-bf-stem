---
title: Aberration Fitting
short_title: Aberration Fitting
label: aberration_fitting_page
---

## Aberration Surface Gradients

The cross-correlation vector shifts $\vec{w}(\vec{k})$ we computed in [](#cross_correlation_page) are given by the gradient of the aberration surface $\chi(\vec{k})$ [@lupini2016rapid]

```{math}
:label: aberration_surface_gradient_eq
\vec{w}(\vec{k}) = \frac{1}{2\pi} \nabla_{\vec{k}} \chi(\vec{k}),
```

where $\vec{k}$ is the 2D Fourier space coordinate (spatial frequency), and the factor of $1/(2\pi)$ converts the phase gradient into a real-space distance.
For pure defocus, $\chi(\vec{k}) = -\pi \lambda \Delta f |\vec{k}|^2$, and the shift has magnitude $\Delta f \lambda |\vec{k}|$, the geometric shift we saw in [](#virtual_bf_page).
Using the azimuthal angle $\phi_{\vec{k}} = \mathrm{atan2}(k_y, k_x)$, the aberration surface can be expressed using the following expansion [@ophus2016automatic]

```{math}
:label: chi_expansion_eq
\begin{aligned}
  \chi(\vec{k}) = \frac{2\pi}{\lambda} \sum_{m,n} \frac{\left(\lambda \; |\vec{k}| \right)^{m+1}}{m+1} \Big( & C_{m,n}^x \cos{\left(n \phi_{\vec{k}} \right)}  + \Big. \\ 
    \Big. & C_{m,n}^y \sin{\left(n \phi_{\vec{k}} \right)}\Big),
\end{aligned}
```
where $\lambda$ is the (relativistically-corrected) electron wavelength, $C_{m,n}^{x/y}$ are the Cartesian aberration coefficients of radial order $m+1$ and angular order $n$ in units of ångströms.

[](#py4dstem_parallax_shifts_interactive) investigates the effect of common aberrations and microscope geometry variations, away from the ground-truth values (relative rotation angle = 15°, defocus = 1.5 μm, and two-fold astigmatism = 300 nm at 30°), on the apparent image shifts of virtual BF images and the aligned virtual BF stack.
The sliders start without astigmatism, and adding the ground-truth astigmatism reduces the root-mean-square difference between the slider and measured shifts from 0.77 to 0.03 scan pixels, and sharpens the aligned stack.
Note that the coma and spherical aberration sliders extend to values much larger than those of a typical microscope, because at this 4 mrad convergence semiangle, 1 μm of coma or 1 mm of spherical aberration shifts the virtual BF images at the edge of the BF disk by only 0.015 or 0.06 scan pixels.

The relative rotation angle between the scan and detector coordinates arises because electrons follow helical paths through the magnetic lenses between the sample and the detector, which rotates the diffraction pattern by an angle that depends on the lens excitations, while the scan coils define the real-space directions independently [@varnavides2023iterative].
The detector axes can also be flipped (transposed), depending on the readout direction of the detector and the scan direction [@varnavides2023iterative].
The same rotation and flip must be calibrated for differential phase contrast (DPC) and integrated center of mass (iCoM) imaging, where the center-of-mass shift of the diffraction pattern is the gradient of the projected potential and therefore curl-free, and a wrong rotation adds a curl and distorts the integrated image [@close2015towards; @lazic2016phase].
A common calibration is therefore to choose the rotation that minimizes this curl [@savitzky2021py4dstem].

:::{figure} #app:py4dstem_parallax_shifts_interactive
:name: py4dstem_parallax_shifts_interactive
:placeholder: ./static/py4dstem_parallax_shifts_interactive.png
**Common aberrations and microscope geometry effects on tcBF-STEM.** 
Measured (red) and slider (blue) BF shifts, the aberration surface calculated from the sliders, and the BF stack aligned with the slider shifts.
Notice the relative robustness of the aligned BF stack when the rotation angle and defocus sliders are moved slightly away from their ground-truth values. 
Other aberrations, such as astigmatism and coma, introduce more pronounced effects.
:::

## Aberration Fitting

Equations [](#aberration_surface_gradient_eq) and [](#chi_expansion_eq) form a linear system of equations suggesting that, given the measured vector shifts $\vec{w}(\vec{k})$, the aberration coefficients $C_{m,n}^{x/y}$, and hence $\chi(\vec{k})$, can be estimated.

Specifically, we perform the following steps: [@varnavides2023iterative]

1. Estimate a 2x2 [affine transformation](wiki:Affine_transformation), $H\equiv\hat{H}(\vec{k},\vec{k}')$, which maps the initial BF pixel positions, $V\equiv\vec{v}(\vec{k}')$, to the measured vector shifts, $W\equiv\vec{w}(\vec{k})$:

```{math}
:label: affine_transformation_eq
H = \left( V^T V\right)^{-1} V^T W.
```

Each row of $V$ is the scattering angle of one BF pixel and each row of $W$ is its measured shift, and because the shifts from defocus and two-fold astigmatism are linear in $\vec{k}$, $H$ describes them exactly.

2. Decompose the affine transform into radial, $P$, and rotational, $U$, components using the [polar decomposition](wiki:Polar_decomposition), from which the passive rotation $\theta$ can be estimated:

```{math}
:label: polar_decomposition_eq
\begin{aligned}
  H &= U P, \\
  U &= \begin{bmatrix}
        \cos(\theta) & \sin(\theta) \\
        -\sin(\theta) & \cos(\theta) 
        \end{bmatrix}.
\end{aligned}
```

The symmetric matrix $P$ contains the defocus and two-fold astigmatism: the mean of its diagonal elements is $C_{1,0}$, and half the difference of its diagonal elements and its off-diagonal element give $C_{1,2}^x$ and $C_{1,2}^y$.

3. Passively-rotate the Fourier coordinate system:
```{math}
:label: rotated_coordinate_system_eq
\vec{k}'\equiv \left(k_x,k_y\right) \to \left(k_x \cos(\theta) + k_y \sin(\theta), k_y \cos(\theta) - k_x \sin(\theta)\right).
```

4. Evaluate the linear system given by Equations [](#aberration_surface_gradient_eq) and [](#chi_expansion_eq) on $\vec{k}'$ to estimate aberration coefficients $C_{m,n}^{x/y}$ up to specified radial and angular orders {cite:p}`cowley1979coherent,lupini2010aberration,lupini2016rapid`

[](#py4dstem_parallax_fitting_bf) performs the least-squares fit for various radial and angular orders, and plots a comparison between the measured and predicted vector shifts using the following `py4DSTEM` snippet:

```python
parallax = parallax.aberration_fit(
    max_radial_order=2,
    max_angular_order=2,
)
```

:::{figure} #app:py4dstem_parallax_fitting_bf
:name: py4dstem_parallax_fitting_bf
:placeholder: ./static/py4dstem_parallax_fitting_bf.png
**Least-squares tcBF-STEM aberration fitting.** 
With a maximum angular order of 0, the fit includes only defocus and leaves a residual of 0.77 scan pixels, while angular order 2 adds two-fold astigmatism and recovers 297 nm at 30.1° (ground truth 300 nm at 30°) with a residual of 0.007 pixels.
Higher orders barely change the residual, and the additional coefficients fit the noise.
:::

## Aberration Correction

Notice how the aligned virtual BF images we have investigated so far all have BF CTEM-like contrast.
To account for this, and obtain contrast similar to that of the projected potential, we can use the estimated aberration coefficients to perform contrast transfer function (CTF) correction.

This correction can take many forms, but in `py4DSTEM` we choose to flip the sign of the spatial frequencies transferred with negative contrast by the even aberrations (phase flipping [@downing2008restoration]) and correct the asymmetry introduced by odd aberration coefficients using the following Fourier-space filter {cite:p}`lupini2016rapid,varnavides2023iterative`

```{math}
:label: aberration_correction_eq
\xi(\boldsymbol{k}) =  \mathrm{sign} \left[ \sin\left(\chi^{\mathrm{even}}(\boldsymbol{k})\right) \right] \times \exp \left[-\mathrm{i} \chi^{\mathrm{odd}}(\boldsymbol{k}) \right]
```

:::{figure} #app:py4dstem_parallax_correction
:name: py4dstem_parallax_correction
**Aberration correction of the aligned BF image.**
:::

[](#py4dstem_parallax_correction) plots the aberration-corrected image, which can be achieved using the following `py4DSTEM` snippet:

```python
parallax = parallax.aberration_correct(
    upsampled=False,
    figsize=(7,3.5),
    cmap='gray',
)
```
