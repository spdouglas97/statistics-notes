"""Draw a sample from N(2, 1) and estimate its standard deviation by bootstrap."""

import math
import os
import random
import site
import statistics
import sys
import tempfile
from pathlib import Path

import numpy as np

# Prefer the active Conda environment to incompatible user-installed packages.
user_site_packages = site.getusersitepackages()
if user_site_packages in sys.path:
    sys.path.remove(user_site_packages)

cache_directory = Path(tempfile.gettempdir()) / "matplotlib-cache"
cache_directory.mkdir(exist_ok=True)
os.environ.setdefault("MPLCONFIGDIR", str(cache_directory / "matplotlib"))
os.environ.setdefault("XDG_CACHE_HOME", str(cache_directory))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


mean = 2
variance = 1
sample_size = 10
number_of_resamples = 6
random_generator = random.Random(2026)

# Draw the original Gaussian sample and calculate its sample standard deviation.
sample = [
    random_generator.gauss(mean, math.sqrt(variance)) for _ in range(sample_size)
]
sample_standard_deviation = statistics.stdev(sample)
true_standard_deviation = math.sqrt(variance)

# Resample the original data with replacement and calculate each standard deviation.
bootstrap_standard_deviations = []
for _ in range(number_of_resamples):
    resample = random_generator.choices(sample, k=sample_size)
    bootstrap_standard_deviations.append(statistics.stdev(resample))

print("Sample from N(2, 1):")
print([round(value, 3) for value in sample])
print(f"Sample standard deviation: {sample_standard_deviation:.3f}")
print("Bootstrap standard deviation estimates:")
for number, estimate in enumerate(bootstrap_standard_deviations, start=1):
    print(f"  Resample {number}: {estimate:.3f}")

# The sample standard deviation follows a scaled square-root chi-squared
# distribution: (n - 1) S^2 / variance follows Chi-squared(n - 1).
degrees_of_freedom = sample_size - 1
standard_deviation_values = np.linspace(
    0.01,
    max(bootstrap_standard_deviations + [sample_standard_deviation]) * 1.25,
    500,
)
chi_squared_values = degrees_of_freedom * standard_deviation_values**2 / variance
chi_squared_pdf = (
    chi_squared_values ** (degrees_of_freedom / 2 - 1)
    * np.exp(-chi_squared_values / 2)
    / (2 ** (degrees_of_freedom / 2) * math.gamma(degrees_of_freedom / 2))
)
standard_deviation_pdf = chi_squared_pdf * 2 * degrees_of_freedom * standard_deviation_values / variance

# Evaluate the same PDF at each bootstrap estimate so every scatter point lies
# directly on the theoretical density curve.
bootstrap_values = np.array(bootstrap_standard_deviations)
bootstrap_chi_squared_values = degrees_of_freedom * bootstrap_values**2 / variance
bootstrap_pdf = (
    bootstrap_chi_squared_values ** (degrees_of_freedom / 2 - 1)
    * np.exp(-bootstrap_chi_squared_values / 2)
    / (2 ** (degrees_of_freedom / 2) * math.gamma(degrees_of_freedom / 2))
)
bootstrap_pdf = bootstrap_pdf * 2 * degrees_of_freedom * bootstrap_values / variance

# Plot the theoretical density and mark the bootstrap, true, and sample values.
output_path = Path(__file__).resolve().parent.parent / "images" / "bootstrap_standard_deviation.png"
figure, axis = plt.subplots(figsize=(8, 5))
axis.plot(
    standard_deviation_values,
    standard_deviation_pdf,
    color="tab:purple",
    linewidth=2.5,
    label="Theoretical PDF of sample SD",
)
axis.scatter(
    bootstrap_standard_deviations,
    bootstrap_pdf,
    color="tab:blue",
    s=75,
    label="Bootstrap estimates",
    zorder=3,
)
axis.axvline(
    true_standard_deviation,
    color="tab:green",
    linestyle=":",
    linewidth=2,
    label=f"True SD = {true_standard_deviation:.2f}",
)
axis.axvline(
    sample_standard_deviation,
    color="tab:red",
    linestyle=":",
    linewidth=2,
    label=f"Sample SD = {sample_standard_deviation:.2f}",
)
axis.set(
    title="Theoretical and bootstrap standard deviations",
    xlabel="Standard deviation",
    ylabel="Probability density",
)
axis.grid(axis="y", alpha=0.3)
axis.legend()
figure.tight_layout()
figure.savefig(output_path, dpi=150)
plt.close(figure)

print(f"Graph written to: {output_path}")
