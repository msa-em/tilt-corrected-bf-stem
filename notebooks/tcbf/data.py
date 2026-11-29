"""Load the simulated apoferritin 4DSTEM dataset.

The file holds noise-free intensities (electrons per pixel at 100 e/A^2),
simulated with abTEM by simulate_4dstem_dataset.py. We draw Poisson noise with a
fixed seed so that every notebook sees the same noisy dataset.
"""

import numpy as np
import py4DSTEM


def load_4dstem_dataset(path="data/apoferritin_4dstem_noise_free.h5", seed=1):
    """Return (noisy, noise_free) py4DSTEM DataCubes."""
    noise_free = py4DSTEM.read(path)
    rng = np.random.default_rng(seed)
    noisy = py4DSTEM.DataCube(
        rng.poisson(noise_free.data).astype(np.float32),
        calibration=noise_free.calibration,
    )
    return noisy, noise_free
