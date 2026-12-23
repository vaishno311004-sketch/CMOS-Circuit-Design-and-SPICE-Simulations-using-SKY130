"""Regenerate Day 4 plots from the actual Ngspice DC export."""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import csv

root = Path(__file__).resolve().parent
graphs = root / "graphs"
data = np.loadtxt(graphs / "noise_margin_vtc.dat", skiprows=1)
scale, vin, vout, gain, unity = data.T
assert len(vin) == 181 and np.allclose(scale, vin) and np.all(np.diff(vin) > 0)

def crossings(x, y, target=0):
    z = y - target
    indexes = np.flatnonzero(z[:-1] * z[1:] < 0)
    return np.array([x[i] - z[i]*(x[i+1]-x[i])/(z[i+1]-z[i]) for i in indexes])

vil, vih = crossings(vin, gain, -1)
voh, vol = np.interp([vil, vih], vin, vout)
vm, = crossings(vin, vout-vin)
values = dict(vil=vil, vih=vih, vol=vol, voh=voh, vm=vm,
              nml=vil-vol, nmh=voh-vih, gain_min=min(gain))
reported = dict((k.strip(), float(v)) for k,v in
                (line.split("=") for line in (root / "reports/noise_margin_results.txt").read_text().splitlines() if "=" in line))
for key, val in values.items():
    assert np.isclose(val, reported[key], atol=2e-5, rtol=1e-5), (key, val, reported[key])
    print(f"{key:10} {val:.8f} (Ngspice: {reported[key]:.8f})")
with (graphs / "noise_margin_summary.csv").open("w", newline="") as f:
    w=csv.writer(f); w.writerow(["parameter","ngspice_value","independent_interpolation","unit"])
    for key,value in values.items():
        w.writerow([key,reported[key],f"{value:.9g}","V/V" if key=="gain_min" else "V"])

plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"figure.dpi":150})
def save(fig,name):
    fig.tight_layout()
    fig.savefig(graphs/name,bbox_inches="tight",dpi=180)
    plt.close(fig)
def axes(title,ylabel):
    fig,ax=plt.subplots(figsize=(8.5,5.3))
    ax.set(title=title,xlabel="Input voltage, Vin (V)",ylabel=ylabel,xlim=(0,1.8))
    ax.grid(alpha=.22)
    return fig,ax

fig,ax=axes("SKY130 CMOS inverter • voltage transfer characteristic","Output voltage, Vout (V)")
ax.plot(vin,vout,color="#137b71",lw=2.7,label="Simulated VTC")
ax.plot(vin,vin,"--",color="#8492a6",lw=1.2,label="Vin = Vout")
for x,y,label,color,offset in [(vil,voh,"VIL / VOH","#2563eb",(-105,-35)),(vih,vol,"VIH / VOL","#b45309",(16,30)),(vm,vm,"Vm","#7c3aed",(35,-30))]:
    ax.scatter(x,y,color=color,zorder=5)
    ax.annotate(f"{label}\n({x:.3f}, {y:.3f}) V",(x,y),xytext=offset,textcoords="offset points",color=color,arrowprops=dict(arrowstyle="-",color=color),fontsize=10)
    ax.vlines(x,0,y,color=color,alpha=.45,ls=":")
    if label!="Vm": ax.hlines(y,0,x,color=color,alpha=.45,ls=":")
ax.set_ylim(-.035,1.88);ax.legend(loc="upper right",frameon=True,facecolor="white",framealpha=1)
save(fig,"annotated_vtc.png")

fig,ax=axes("VTC derivative • unity-gain threshold extraction","Differential gain, dVout/dVin (V/V)")
ax.plot(vin,gain,color="#137b71",lw=2.5,label="Ngspice derivative")
ax.axhline(-1,color="#b45309",ls="--",label="Gain = −1")
for x,label,offset in [(vil,"VIL",(-95,-55)),(vih,"VIH",(22,-55))]:
    ax.scatter(x,-1,color="#b45309",zorder=5)
    ax.annotate(f"{label} = {x:.4f} V",(x,-1),xytext=offset,textcoords="offset points",arrowprops=dict(arrowstyle="-",color="#b45309"))
ax.scatter(vin[np.argmin(gain)],min(gain),color="#7c3aed",zorder=5)
ax.annotate(f"Minimum gain = {min(gain):.3f}",(vin[np.argmin(gain)],min(gain)),xytext=(40,12),textcoords="offset points",arrowprops=dict(arrowstyle="-",color="#7c3aed"))
ax.legend(loc="lower left",frameon=False)
save(fig,"annotated_derivative.png")

fig,ax=plt.subplots(figsize=(7,3.6))
bars=ax.barh(["NMH","NML"],[values["nmh"],values["nml"]],color=["#137b71","#2563eb"],height=.46)
ax.bar_label(bars,fmt="%.4f V",padding=7)
ax.set(title="Static noise margins • TT, 1.8 V, 27 °C",xlabel="Noise margin (V)",xlim=(0,1.02))
ax.axvline(.9,color="#8492a6",ls="--",label="VDD/2 reference")
ax.grid(axis="x",alpha=.22);ax.set_axisbelow(True);ax.legend(loc="center right",frameon=True,facecolor="white",framealpha=1)
save(fig,"noise_margin_comparison.png")
