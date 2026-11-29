---
title: Conclusion
short_title: Conclusion
label: conclusion
---


Tilt-corrected bright-field STEM (tcBF-STEM), or parallax imaging, is a dose efficient and accurate 4D-STEM phase contrast imaging technique. 
By leveraging the principle of reciprocity between tilted TEM and off-axis BF-STEM images, tcBF-STEM enables accurate aberration measurement and correction, improving the imaging of weakly-scattering samples. 
We have demonstrated the practical application of tcBF-STEM using an iterative cross-correlation and alignment process on a simulated dataset of a protein sample, implemented in our open source `py4DSTEM` toolkit.
We also show how the aligned BF images can be upsampled to produce images with resolution limited by the STEM probe convergence aperture, rather than the STEM probe sampling limit.
tcBF-STEM promises to be a valuable tool for material science and biological TEM research. 
Future work will focus on refining the tcBF-STEM reconstruction algorithms and exploring real-world applications.

### Limitations

tcBF-STEM assumes that every virtual BF image is a shifted copy of the same phase contrast image, which holds for thin, weakly-scattering samples and aberrations that are constant over the field of view.
In thick samples, the image shift depends on the depth of each plane (the parallax that gives the method its name), so a single shift per detector pixel brings only one depth into registry, although this dependence can instead be used for depth sectioning and tomography {cite:p}`seifer2021flexible,seifer2026shadow,ma2026information`.
In crystals near a zone axis, Bragg disks overlapping the BF disk add diffraction contrast that changes rapidly with detector position, and the periodic contrast can produce several cross-correlation peaks, both of which lead to incorrect shifts [@wang2026fourier].
The corrected image has the phase-flipped CTF of a defocused BF image, so spatial frequencies near the zeros of the CTF and near $\vec{k} = 0$ are weakly transferred, and the image is proportional to the projected potential only within the weak phase object approximation [@ma2026using].

The reconstruction can also go wrong in several ways.
At very low dose, cross-correlation can align noise to the reference image and reproduce features of the reference, similar to the "Einstein from noise" problem in cryo-EM [@henderson2013avoiding], and the iterative binning, fiducial markers, and fitting the shifts to a low-order aberration model all reduce this risk [@yu2024dose].
Sample drift, scan distortions, descan, and errors in the detector rotation add errors to the measured shifts.
We also found that the higher-order aberration fit in `py4DSTEM` (version 0.14) measures $\vec{k}$ from the center of the detector array, and an offset of a quarter of a pixel between the BF disk and the array center produced approximately 9 μm of spurious coma for our dataset, so the BF disk should be centered before fitting.

### Applications

Spoth et al. demonstrated tcBF-STEM of vitrified whole cells with a pixelated detector [@spoth2017dose], and Yu et al. showed that it recovers information beyond the scan sampling limit [@yu2021dose].
For vitrified cells and organelles 470 to 800 nm thick, Yu et al. found 3 to 5 times higher dose efficiency than energy-filtered TEM, and they also reconstructed a virus-like particle by single particle analysis of tcBF-STEM images [@yu2024dose].
Parallax correction of segmented detector images has been used for depth contrast and cryo-STEM tomography {cite:p}`seifer2021flexible,seifer2026shadow,kirchweger2026azimuthal`, and recent work combines tilt-corrected images with dark-field signals and ptychography {cite:p}`ma2026information,you2026gap,varnavides2026relaxing`.
Bekkevold et al. compared the information transfer of tcBF-STEM with center-of-mass imaging and direct ptychography in this journal [@bekkevold2025evaluating].
