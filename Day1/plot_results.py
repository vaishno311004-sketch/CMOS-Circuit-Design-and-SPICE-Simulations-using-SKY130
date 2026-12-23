"""Recreate Day 1 plots and comparison from the original Ngspice wrdata files."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

BASE = Path(__file__).resolve().parent / "graphs"
DEVICES = [
    ("L2_W5", "W = 5 µm, L = 2 µm", 5.0, 2.0, "#176B87"),
    ("L025_W065", "W = 0.65 µm, L = 0.25 µm", 0.65, 0.25, "#C05A28"),
]

def read_data(key):
    with (BASE / f"nmos_{key}.dat").open() as f:
        assert f.readline().split() == ["v-sweep", "v(vdd)", "v(n1)", "id"]
        data = [tuple(map(float, line.split())) for line in f if line.strip()]
    assert len(data) == 190
    return data

def groups(data):
    # Nested sweep: 19 drain voltage samples per gate voltage.
    for index in range(10):
        block = data[index*19:(index+1)*19]
        vgs = index * 0.2
        assert all(abs(r[2] - vgs) < 1e-6 for r in block)
        assert all(abs(r[1] - j*0.1) < 1e-6 for j, r in enumerate(block))
        yield vgs, block

def style(ax):
    ax.set(xlabel="Drain-to-source voltage, Vds (V)", ylabel="Drain current, Id (µA)",
           xlim=(0, 1.8), ylim=(0, 410))
    ax.xaxis.set_major_locator(MultipleLocator(0.3))
    ax.yaxis.set_major_locator(MultipleLocator(50))
    ax.grid(alpha=0.22)
    ax.spines[["top", "right"]].set_visible(False)

def main():
    fig, axs = plt.subplots(1, 2, sharey=True, figsize=(11.5, 4.8), layout="constrained")
    comparison, axc = plt.subplots(figsize=(8.4, 4.8), layout="constrained")
    summary = []
    for ax, (key, label, w, l, color) in zip(axs, DEVICES):
        data = read_data(key)
        for vgs, block in groups(data):
            ax.plot([r[1] for r in block], [r[3]*1e6 for r in block],
                    label=f"{vgs:.1f} V", color=plt.cm.viridis(0.1+0.8*vgs/1.8), lw=1.8)
        ax.set_title(label, loc="left", fontweight="bold")
        style(ax)
        ax.legend(title="Vgs", fontsize=8, ncol=2, loc="upper left", frameon=False)
        peak = max(data, key=lambda r: r[3])
        block = data[-19:]
        axc.plot([r[1] for r in block], [r[3]*1e6 for r in block],
                 color=color, label=f"{label} — {peak[3]*1e6:.2f} µA peak", lw=2.4)
        axc.scatter([peak[1]], [peak[3]*1e6], color=color, s=35, zorder=3)
        summary.append([w, l, round(w/l, 3), len(data), peak[1], peak[2],
                        f"{peak[3]*1e6:.6f}"])
    fig.suptitle("NMOS output characteristics | SKY130 · TT · 27°C",
                 fontsize=14, fontweight="bold")
    fig.savefig(BASE / "nmos_output_characteristics.png", dpi=180)
    style(axc)
    axc.set_title("NMOS geometry comparison at Vgs = 1.8 V", loc="left", fontweight="bold")
    axc.legend(loc="lower right", frameon=False)
    comparison.savefig(BASE / "nmos_comparison.png", dpi=180)
    with (BASE / "simulation_summary.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["W_um", "L_um", "W_over_L", "DC_points", "Vds_at_peak_V",
                         "Vgs_at_peak_V", "peak_Id_uA"])
        writer.writerows(summary)

if __name__ == "__main__":
    main()
