---
title: Upsampling of Aligned Bright Field
short_title: Upsampling of Aligned BF
label: upsampling_page
---

### Subpixel Upsampling

As alluded to in previous sections, one of the strengths of tcBF-STEM is the fact that its resolution is not limited by the scan sampling, but rather controlled by the subpixel accuracy of the measured cross-correlation vector shifts, and ultimately limited by twice the convergence semi-angle {cite:p}`varnavides2023iterative,yu2024dose`.
In order to extract this additional resolution, we need to upsample our aligned virtual BF images stack using the following `py4DSTEM` snippet:

```python
parallax = parallax.subpixel_alignment(
    kde_upsample_factor=4,
    plot_upsampled_BF_comparison=False,
    plot_upsampled_FFT_comparison=False,
)
```

:::{figure} #app:py4dstem_parallax_subpixel
:name: py4dstem_parallax_subpixel
:placeholder: ./static/py4dstem_parallax_subpixel.png
**Subpixel upsampling using kernel density estimation.**
:::

Note this does not simply perform Fourier upsampling, as can be seen from the additional Thon ring-like oscillations beyond the Nyquist scan-sampling limit.
Instead, the sub-pixel accurate cross-correlation vector shifts are used to interpolate the virtual BF images stack using [kernel density estimation](wiki:Kernel_density_estimation) (KDE) interpolation [@ophus2016correcting].
Each pixel of every virtual BF image is placed at its shifted position on a grid that is finer than the scan by the upsampling factor, and its intensity is distributed to the four nearest grid points using bilinear weights.
The weights are accumulated in a second array, both arrays are smoothed with a Gaussian kernel, and the upsampled image is their ratio.
Play around with the slider above to get a sense of how much additional resolution can be gained using KDE interpolation.
