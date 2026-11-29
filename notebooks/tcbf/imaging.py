"""Plane-wave (CTEM) imaging of the apoferritin sample with abTEM.

We compute the exit wave of the sample once with abTEM multislice, then form
images in the back focal plane with an explicit objective aperture, defocus,
spherical aberration, beam tilt, and (optionally) an ideal Zernike phase plate.
Defocus is measured from the mid-plane of the sample.
"""

import abtem
import numpy as np
from abtem.core.energy import energy2wavelength


def fourier_upsample(array, factor=2):
    """Zero-pad each 2D slice in Fourier space (adds no new information)."""
    n0, n1 = array.shape[-2:]
    f = np.fft.fftshift(np.fft.fft2(array), axes=(-2, -1))
    pad0, pad1 = n0 * (factor - 1) // 2, n1 * (factor - 1) // 2
    pad_width = [(0, 0)] * (array.ndim - 2) + [(pad0, pad0), (pad1, pad1)]
    f = np.pad(f, pad_width)
    out = np.fft.ifft2(np.fft.ifftshift(f, axes=(-2, -1))).real * factor**2
    return out.astype(np.float32)


def soft_aperture(alpha, semiangle, rolloff):
    """Aperture with a cosine edge of width rolloff; angles in mrad."""
    array = 0.5 * (1 + np.cos(np.pi * (alpha - semiangle + rolloff) / rolloff))
    array = np.where(alpha > semiangle - rolloff, array, 1.0)
    return np.where(alpha > semiangle, 0.0, array)


class CTEMImager:
    """Exit wave of a sample plus the optics of a plane-wave TEM.

    Parameters
    ----------
    volume: np.ndarray
        Potential slices in V A, shape (slices, nx, ny).
    sampling: float
        Lateral sampling of the volume in A.
    slice_thickness: float
        Slice thickness in A.
    energy: float
        Electron energy in eV.
    upsample: int
        Fourier upsampling factor applied to the volume before multislice, so
        that the multislice anti-aliasing aperture lies outside the objective
        aperture.
    """

    def __init__(self, volume, sampling, slice_thickness, energy=300e3, upsample=2):
        self.energy = energy
        self.wavelength = energy2wavelength(energy)
        self.thickness = volume.shape[0] * slice_thickness
        self.display_shape = volume.shape[-2:]
        self.display_sampling = sampling

        volume = fourier_upsample(volume, upsample)
        potential = abtem.PotentialArray(
            volume, slice_thickness=slice_thickness, sampling=sampling / upsample
        )
        exit_wave = abtem.PlaneWave(energy=energy).multislice(potential)
        exit_wave = exit_wave.compute(progress_bar=False).array

        self.exit_wave_fft = np.fft.fft2(exit_wave)
        nx, ny = exit_wave.shape
        self.kx = np.fft.fftfreq(nx, sampling / upsample)[:, None]
        self.ky = np.fft.fftfreq(ny, sampling / upsample)[None, :]

        # indices of the frequencies kept for display at the original sampling
        dx, dy = self.display_shape
        self._crop_x = np.r_[0 : dx // 2, nx - dx // 2 : nx]
        self._crop_y = np.r_[0 : dy // 2, ny - dy // 2 : ny]

    def transfer_function(
        self,
        kx,
        ky,
        defocus=0.0,
        Cs=0.0,
        tilt=(0.0, 0.0),
        semiangle=4.0,
        rolloff=0.125,
        zernike=False,
    ):
        """Objective lens transfer function A(k + k_t) exp(-i chi(k + k_t)).

        defocus [A] is positive for underfocus and is measured from the sample
        mid-plane, Cs [A] is the spherical aberration, tilt [mrad] is the beam
        tilt, and semiangle [mrad] is the objective aperture semiangle.
        """
        lam = self.wavelength
        kx_t = kx + tilt[0] / 1e3 / lam
        ky_t = ky + tilt[1] / 1e3 / lam
        k2 = kx_t**2 + ky_t**2
        alpha = np.sqrt(k2) * lam * 1e3  # mrad

        # the multislice exit wave is referenced to the exit surface
        defocus_exit = defocus + self.thickness / 2
        chi = -np.pi * lam * defocus_exit * k2 + np.pi / 2 * Cs * lam**3 * k2**2
        H = soft_aperture(alpha, semiangle, rolloff) * np.exp(-1j * chi)
        if zernike:
            H[0, 0] *= 1j  # pi/2 phase shift of the unscattered beam
        return H

    def image(self, **kwargs):
        """Noise-free image intensity at the display sampling (vacuum = 1)."""
        H = self.transfer_function(self.kx, self.ky, **kwargs)
        psi_fft = (self.exit_wave_fft * H)[np.ix_(self._crop_x, self._crop_y)]
        psi = np.fft.ifft2(psi_fft) * np.prod(psi_fft.shape) / self.exit_wave_fft.size
        return np.abs(psi) ** 2

    def noisy_image(self, dose, rng=None, **kwargs):
        """Image with Poisson noise for a dose in e/A^2, in electrons per pixel."""
        rng = np.random.default_rng() if rng is None else rng
        expected = self.image(**kwargs) * dose * self.display_sampling**2
        return rng.poisson(expected.clip(0)).astype(np.float32)

    def phase_contrast_transfer(self, k, defocus=0.0, Cs=0.0, semiangle=4.0, rolloff=0.125):
        """Weak phase object transfer A(k) sin(chi(k)) for spatial frequencies k [1/A]."""
        lam = self.wavelength
        chi = -np.pi * lam * defocus * k**2 + np.pi / 2 * Cs * lam**3 * k**4
        return soft_aperture(k * lam * 1e3, semiangle, rolloff) * np.sin(chi)
