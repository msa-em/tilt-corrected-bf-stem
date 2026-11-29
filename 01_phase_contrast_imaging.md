---
title: Phase Contrast Imaging
label: phase_contrast_imaging_page
---

### Introduction

One of the most powerful operating modes for [transmission electron microscopy](wiki:Transmission_electron_microscopy) (TEM) is [phase contrast imaging](wiki:Phase-contrast_imaging) (PCI) where imaging optics or detector configurations are used to convert phase modulations of the electron beam into intensity variations [@thust2016focal, Sects. 9.2 and 9.3; @kirkland2020advanced, Sect. 3.1].
The simplest method to produce phase contrast in plane wave TEM imaging is to apply under- or over-focus to the electron wave after it interacts with the sample, shown in [](#phase_contrast_imaging).
The protein sample shown here is [apoferritin](https://www.rcsb.org/structure/8RQB), which produces very weak diffraction of the electron beam.
To produce usable contrast from defocus, we must either apply a large defocus or increase the electron fluence, colloquially referred to as the electron dose [@egerton2021dose]. 


```{figure} #app:phase_contrast_imaging
:label: phase_contrast_imaging
:placeholder: ./static/phase_contrast_imaging.png
**{abbr}`Plane wave HRTEM imaging simulation of apoferritin (Press the button on the upper right to get an interactive figure - try changing the defocus, electron dose, or zooming in!)`.**
When the defocus is zero, this weakly-scattering sample produces only a small amount of amplitude contrast.
By defocusing the scattered electron wave or introducing a Zernike phase plate (plotted with the sign convention as the sample potential), we can increase the contrast.
This produces measurable intensity variations even for very low electron fluence.
The bottom panel plots the phase contrast transfer functions of the two images.
We simulated the exit wave with abTEM [@madsen2021abtem] for 300 kV electrons with a 4 mrad objective aperture, and defocus is measured from the mid-plane of the sample.
```

Conventional TEM experiments cannot directly measure phase.
Our detectors measure only the intensity (squared amplitude) $I(\vec{r})$  of the electron [wavefunction](wiki:Wave_function) $\psi(\vec{r})$
```{math}
:label: eq:intensity_detector

\begin{align} 
	I(\vec{r}) = |\psi(\vec{r})|^2
\end{align}.
```

### Imaging with Defocus


Defocusing an electron wavefunction $\psi_0(\vec{r})$ by a distance $\Delta f$ to produce the output wave $\psi(\vec{r})$ can be modeled mathematically using the expression
```{math}
:label: eq:defocus_real

\psi(\vec{r}) = \psi_0(\vec{r})
	\circledast \frac{i}{\lambda \Delta f}
	\exp \left( -\frac{i \pi |\vec{r}|^2}{\lambda \Delta f} \right)
```
where $\lambda$ is the (relativistically-corrected) electron wavelength, $i$ is the imaginary constant, $\circledast$ is the 2D convolution operator, and positive values of $\Delta f$ correspond to underfocus.
This expression is not practical for numerical calculations, and so we use the [convolution theorem](wiki:Convolution_theorem) to defocus the wave using 2D [fast Fourier transforms](wiki:Fast_Fourier_transform) (FFT), given by the expression 
```{math}
:label: eq:defocus_fft
\Psi(\vec{k}) = \Psi_0(\vec{k})
	\exp \left( i \pi \lambda \Delta f |\vec{k}|^2 \right)
```
where $\Psi(\vec{k})= \mathscr{F}_{r \rightarrow k}\{\psi(\vec{r})\}$ is the 2D [Fourier transform](wiki:Fourier_transform) between the real space coordinates $\vec{r}$ and Fourier space coordinates $\vec{k}$.
For a thin sample, the electron wavefunction after interacting with the sample can be written as
```{math}
:label: eq:thin_specimen
\psi_0(\vec{r}) = A(\vec{r}) \exp \left[ i \phi(\vec{r}) \right],
```
where $A(\vec{r})$ is the amplitude and $\phi(\vec{r})$ is the phase shift imparted by the sample.
For a weakly-scattering sample we can set $A(\vec{r}) = 1$, and if the phase shift is small, $|\phi(\vec{r})| \ll 1$, we can expand the exponential to first order, which gives the weak phase object approximation [@vulovic2014use]
```{math}
:label: eq:weak_phase_object
\psi_0(\vec{r}) \approx 1 + i \phi(\vec{r}).
```
Without defocus, the measured intensity of this wave is $I(\vec{r}) = |1 + i \phi(\vec{r})|^2 = 1 + \phi(\vec{r})^2$, which contains no term proportional to $\phi(\vec{r})$.
A weak phase object therefore produces no first-order contrast in an ideal in-focus image (and a pure phase object $\exp[i\phi(\vec{r})]$ produces none at all), because the scattered wave $i\phi(\vec{r})$ is $\pi/2$ out of phase with the unscattered wave.
To produce contrast, we must shift the phase of the scattered wave relative to the unscattered wave, which both defocus and phase plates do.

The small amount of contrast visible at zero defocus and high dose in [](#phase_contrast_imaging) comes from two effects not included in [](#eq:weak_phase_object).
The objective aperture removes electrons scattered to angles larger than 4 mrad, which produces a small amount of amplitude contrast, and the 12.8 nm thick sample has its top and bottom surfaces defocused by $\pm 6.4$ nm when we focus on its mid-plane.
In the noise-free simulation, the image contrast (standard deviation divided by the mean) at zero defocus is 4.0% with the aperture and 2.8% without it, compared to 16% at 1.5 μm underfocus.

Combining equations [](#eq:defocus_fft)
 and [](#eq:weak_phase_object), we can derive the measured intensity for a weak phase object to be
```{math}
:label: eq:intensity_wpo_defocus
I(\vec{r}) = 
	1 - 2 \phi(\vec{r}) 
	\circledast 
	\mathscr{F}_{k \rightarrow r}\{  
		\sin \left( \pi \lambda \Delta f |\vec{k}|^2 \right)
	\}
```

In a real microscope, the objective aperture function $\mathcal{A}(\vec{k})$, equal to 1 inside the aperture and 0 outside, and the spherical aberration coefficient $C_s$ also modify the image, and [](#eq:intensity_wpo_defocus) becomes
```{math}
:label: eq:intensity_wpo_ctf
I(\vec{r}) = 1 + 2 \phi(\vec{r}) \circledast \mathscr{F}_{k \rightarrow r}\left\{ \mathcal{A}(\vec{k}) \sin \left[ \chi(\vec{k}) \right] \right\},
\qquad
\chi(\vec{k}) = -\pi \lambda \Delta f |\vec{k}|^2 + \frac{\pi}{2} C_s \lambda^3 |\vec{k}|^4.
```
The phase contrast transfer function $\mathcal{A}(\vec{k}) \sin[\chi(\vec{k})]$, plotted in the bottom panel of [](#phase_contrast_imaging), oscillates with spatial frequency, which produces the Thon rings seen in the Fourier transform of a defocused image [@thon1966defokussierungsabhangigkeit].
Scherzer showed that a suitable underfocus partially compensates $C_s$, and transfers a broad band of spatial frequencies with the same sign [@scherzer1949theoretical].
For the 4 mrad aperture used here, the $C_s$ term is small (approximately 0.2 rad at the aperture edge for $C_s = 1$ mm), and we set $C_s = 0$.

### Imaging with a Phase Plate

An alternative PCI method for plane wave TEM is to use a post-specimen phase plate which advances the phase of the unscattered zero beam with respect to the scattered electrons, or vice versa.
These phase plates have various designs, including a Zernike phase plate {cite:p}`zernike1942phase`, Boersch phase plate {cite:p}`boersch1947kontraste`, Volta phase plate {cite:p}`danev2014volta`, or the recently developed laser phase plates {cite:p}`schwartz2017near`.
An ideal phase plate can be modeled in diffraction space using the expression
```{math}
:label: eq:phase_plate
\Psi(\vec{k}) = \Psi_0(\vec{k}) (1 - \delta(\vec{k})) + i \delta(\vec{k})
```
where $\delta(\vec{k})$ is the [Dirac delta function](wiki:Dirac_delta_function).
This ideal phase plate multiplies the unscattered beam by $i$, a $\pi/2$ (quarter-wave) phase shift, which changes the weak phase exit wave $1 + i\phi(\vec{r})$ into $i[1 + \phi(\vec{r})]$, so that the scattered and unscattered waves are in phase.
[](#phase_contrast_imaging) shows how (idealized) phase plate PCI compares to defocusing the sample. The sample intensity for a weak phase object is given by the expression
```{math}
:label: eq:intensity_wpo_phase_plate
I(\vec{r}) = 
	1 + 2 \phi(\vec{r}) 
```

We note however that practical implementations of phase plates remain challenging, and typically do not perform as well as the ideal case shown above [@nagayama2011another].

Both defocus and phase plates act on the electron wave after it has passed through the sample.
In the next section, we describe how phase contrast can also be produced in scanning TEM (STEM), where the probe-forming optics come before the sample.

