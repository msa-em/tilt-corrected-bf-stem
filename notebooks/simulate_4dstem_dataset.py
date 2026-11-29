"""Simulate the apoferritin 4DSTEM dataset used on the Cross-Correlation,
Aberration Fitting, and Upsampling pages.

The sample is the ice-embedded apoferritin potential in
data/apoF-ice-embedded-potential-binned.npy (32 slices of 4 A, 192 x 192 pixels
of 1.333 A). We Fourier-interpolate it to 0.667 A lateral sampling so that the
multislice anti-aliasing aperture (9.8 mrad) lies well outside the 4 mrad
bright-field disk. The field of view is two 25.6 nm cells: the particle as
given, and the same volume rotated by 45 degrees about the beam direction.

Probe: 300 kV, 4 mrad convergence semiangle, 1.5 um underfocus, 300 nm two-fold
astigmatism at 30 degrees. Scan: 24 x 48 positions with a 10.67 A step.
Detector: 96 x 96 pixels of 0.154 mrad, rotated by ROTATION_DEG with respect to
the scan (py4DSTEM reports a Q-to-R rotation of +15 degrees). The saved intensities are noise free, in units of electrons for a dose
of 100 e/A^2; the notebooks draw Poisson noise from them with a fixed seed.

Run from the notebooks folder:  python simulate_4dstem_dataset.py
Requires abTEM 1.0 and py4DSTEM 0.14.
"""

import json

import abtem
import numpy as np
import py4DSTEM
from scipy.ndimage import rotate

# parameters
energy = 300e3  # eV
semiangle = 4.0  # mrad
defocus = 1.5e4  # A, positive is underfocus (abTEM convention, C10 = -defocus)
C12 = 3000.0  # A (300 nm)
phi12_deg = 30.0  # degrees
ROTATION_DEG = -15.0  # scipy rotation of the detector patterns; py4DSTEM measures this as +15 deg
scan_step = 32 / 3  # A
dose = 100.0  # e/A^2
crop_px = 96  # final detector size after 2 x 2 binning

abtem.config.set({"precision": "float32"})

# potential, Fourier-interpolated from 1.333 A to 0.667 A lateral sampling
volume = np.load("data/apoF-ice-embedded-potential-binned.npy").astype(np.float32)
nz, nx, ny = volume.shape
pixel_size = 4 / 3  # A
slice_thickness = 4.0  # A


def fourier_upsample(array, factor=2):
    """Zero-pad each slice in Fourier space (no new information is added)."""
    n0, n1 = array.shape[-2:]
    f = np.fft.fftshift(np.fft.fft2(array), axes=(-2, -1))
    pad0, pad1 = n0 * (factor - 1) // 2, n1 * (factor - 1) // 2
    f = np.pad(f, ((0, 0), (pad0, pad0), (pad1, pad1)))
    out = np.fft.ifft2(np.fft.ifftshift(f, axes=(-2, -1))).real * factor**2
    return out.astype(np.float32)


volume_fine = fourier_upsample(volume)
# the second cell holds the same particle rotated by 45 degrees about the beam
# direction (apoferritin is viewed along a 4-fold axis, so 90 degrees would give
# the same projection). The ice is a uniform slab, so wrapping leaves no seams.
cells = [
    volume_fine,
    rotate(volume_fine, 45, axes=(1, 2), reshape=False, order=3, mode="grid-wrap"),
]

probe = abtem.Probe(
    energy=energy,
    semiangle_cutoff=semiangle,
    defocus=defocus,
    C12=C12,
    phi12=np.deg2rad(phi12_deg),
)

electrons_per_probe = dose * scan_step**2
datasets = []
for cell in cells:
    potential = abtem.PotentialArray(
        cell, slice_thickness=slice_thickness, sampling=pixel_size / 2
    )
    scan = abtem.GridScan(
        start=(0, 0), end=potential.extent, sampling=scan_step, endpoint=False
    )
    measurement = probe.scan(
        potential,
        scan=scan,
        detectors=abtem.PixelatedDetector(max_angle=None),
    ).compute()
    array = measurement.array  # (24, 24, 384, 384), zero frequency at index 192
    # crop an odd-sized window so that zero frequency is the exact center pixel,
    # which is the rotation center used by scipy
    c0, c1 = np.array(array.shape[-2:]) // 2
    h = crop_px
    array = array[..., c0 - h : c0 + h + 1, c1 - h : c1 + h + 1]
    if ROTATION_DEG != 0:
        array = rotate(
            array, ROTATION_DEG, axes=(-2, -1), reshape=False, order=1, mode="constant"
        )
    # 2 x 2 binning centered on zero frequency: each output pixel sums a width-2
    # box centered on an even fine pixel (weights 1/2, 1, 1/2 along each axis), so
    # that zero frequency falls exactly on output pixel crop_px // 2
    padded = np.pad(array, [(0, 0), (0, 0), (1, 1), (1, 1)])
    weights = np.array([0.5, 1.0, 0.5])
    binned = np.zeros(array.shape[:2] + (crop_px, crop_px), dtype=np.float32)
    for i, wi in enumerate(weights):
        for j, wj in enumerate(weights):
            binned += wi * wj * padded[..., i : i + 2 * crop_px : 2, j : j + 2 * crop_px : 2]
    datasets.append(binned * electrons_per_probe)

data = np.concatenate(datasets, axis=1).astype(np.float32)  # (24, 48, 96, 96)
angular_sampling = 2 * measurement.angular_sampling[0]  # mrad

datacube = py4DSTEM.DataCube(data)
datacube.calibration.set_R_pixel_size(scan_step)
datacube.calibration.set_R_pixel_units("A")
datacube.calibration.set_Q_pixel_size(angular_sampling)
datacube.calibration.set_Q_pixel_units("mrad")
py4DSTEM.save("data/apoferritin_4dstem_noise_free.h5", datacube, mode="o")

ground_truth = {
    "energy_eV": energy,
    "semiangle_cutoff_mrad": semiangle,
    "defocus_A": defocus,
    "C12_A": C12,
    "phi12_deg": phi12_deg,
    "detector_rotation_scipy_deg": ROTATION_DEG,
    "rotation_Q_to_R_py4DSTEM_deg": -ROTATION_DEG,
    "scan_step_A": scan_step,
    "dose_e_per_A2": dose,
    "Q_pixel_size_mrad": angular_sampling,
    "abtem_version": abtem.__version__,
}
with open("data/apoferritin_4dstem_ground_truth.json", "w") as f:
    json.dump(ground_truth, f, indent=2)

print(data.shape, angular_sampling, data.sum((-2, -1)).mean())
