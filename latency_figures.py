# Latency figures for the paper and slides.
# Needs lon_s, lat_s (band sums) and cl (cities with latency_ms) from the latency cell.
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

plt.rcParams.update({"font.size": 8})

def _fourier(l, K=5):
    l = np.asarray(l, float)
    return np.column_stack([np.ones(l.size)] +
                           [f(k * np.pi * l / 180) for k in range(1, K + 1) for f in (np.cos, np.sin)])

def _quad(l):
    l = np.asarray(l, float)
    return np.column_stack([np.ones(l.size), l, l**2])

def _fit(X, y, w):
    s = np.sqrt(w)
    coef, *_ = np.linalg.lstsq(X * s[:, None], y * s, rcond=None)
    return coef

# Figure 1: band-level latency, longitude (Fourier) and latitude (quadratic), unweighted and weighted
fig, axes = plt.subplots(2, 1, figsize=(3.5, 4.8))
for ax, s, lo, design, xlabel in [(axes[0], lon_s, -180, _fourier, "Longitude (°)"),
                                  (axes[1], lat_s, -90, _quad, "Latitude (°)")]:
    keep = s[0] > 0
    band = np.arange(lo, lo + s.shape[1])[keep]
    n, lat = s[0][keep], s[2][keep] / s[0][keep]
    X = design(band)
    xp = np.linspace(band.min(), band.max(), 600)
    ax.scatter(band, lat, s=2 + 25 * np.sqrt(n / n.max()), alpha=0.5, color="gray",
               label="Band means (size ~ tests)")
    ax.plot(xp, 10 ** (design(xp) @ _fit(X, np.log10(lat), np.ones_like(n))), label="Unweighted fit")
    ax.plot(xp, 10 ** (design(xp) @ _fit(X, np.log10(lat), n)), linestyle="--", label="Weighted fit")
    ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Mean latency (ms)")
axes[0].legend(fontsize=6, loc="upper left")
fig.tight_layout()
fig.savefig("fig-latency-bands.pdf")
fig.savefig("fig-latency-bands.png", dpi=250)
plt.close(fig)

# Figure 2: city latency against income and population density
fig, axes = plt.subplots(1, 2, figsize=(3.5, 1.9), sharey=True)
dens = cl["population"] / cl["area"]
for ax, x, xlabel in [(axes[0], cl["avg_income"], "Average income (USD)"),
                      (axes[1], dens, "Population density (per km²)")]:
    rho, p = spearmanr(x, cl["latency_ms"])
    ax.scatter(x, cl["latency_ms"], s=6, alpha=0.6)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel(xlabel)
    ax.set_title(f"ρ = {rho:.2f}, p = {p:.3f}", fontsize=7)
    labels = ([("Lusaka", "Lusaka", (3, -2), "left"), ("Urumqi", "Urumqi, Lhasa", (3, 1), "left")]
              if ax is axes[0] else
              [("Lusaka", "Lusaka", (3, -2), "left"), ("Urumqi", "Urumqi", (0, -10), "center"),
               ("Lhasa", "Lhasa", (3, 2), "left")])
    for name, text, off, ha in labels:
        r = cl[cl["city"] == name]
        if len(r):
            xv = r["avg_income"].iloc[0] if ax is axes[0] else (r["population"] / r["area"]).iloc[0]
            ax.annotate(text, (xv, r["latency_ms"].iloc[0]), fontsize=6, ha=ha,
                        xytext=off, textcoords="offset points")
axes[0].set_ylabel("Latency (ms)")
fig.tight_layout()
fig.savefig("fig-city-latency.pdf")
fig.savefig("fig-city-latency.png", dpi=250)
plt.close(fig)
print("Saved fig-latency-bands.pdf/.png and fig-city-latency.pdf/.png")
