"""Verify saved Ngspice results and regenerate plots (NumPy, Matplotlib)."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
g = root / "graphs"
r = root / "reports"
def crossing(x, y, target=0):
    z = y - target
    i = np.flatnonzero(z[:-1] * z[1:] < 0)
    return x[i] - z[i] * (x[i+1]-x[i]) / (z[i+1]-z[i])
def read(datafile, reportfile):
    scale, x, y, gain = np.loadtxt(g/datafile, skiprows=1).T
    assert len(x)==181 and np.allclose(scale,x) and np.allclose(x,np.linspace(0,1.8,181))
    vil, vih = crossing(x,gain,-1)
    voh, vol = np.interp([vil,vih],x,y)
    vm, = crossing(x,y-x)
    calc = dict(vm=vm,vil=vil,vih=vih,voh=voh,vol=vol,nml=vil-vol,nmh=voh-vih,gain_min=min(gain))
    report = {k.strip():float(v) for k,v in (line.split("=") for line in (r/reportfile).read_text().splitlines() if "=" in line)}
    for k,v in calc.items():
        assert np.isclose(v,report[k],rtol=1e-5,atol=2e-5),(datafile,k,v,report[k])
    print(datafile, "8 measurements verified")
    return x,y,gain,report,calc
supplies = np.array([.8,1,1.2,1.4,1.6,1.8])
runs = [read(f"supply_V{int(round(v*10)):02d}.dat",f"supply_V{int(round(v*10)):02d}.txt") for v in supplies]
modified = read("device_variation_vtc.dat","device_variation_results.txt")
baseline = runs[-1]
keys = ["vm","vil","vih","voh","vol","nml","nmh","gain_min"]
with (g/"verified_results.csv").open("w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["configuration","vdd_V","wp_um","wn_um","parameter","unit","ngspice","interpolated"])
    for name,v,wp,wn,run in [("supply",v,1,.36,run) for v,run in zip(supplies,runs)]+[("modified",1.8,7,.42,modified)]:
        for k in keys:
            w.writerow([name,v,wp,wn,k,"V/V" if k=="gain_min" else "V",run[3][k],f"{run[4][k]:.9g}"])
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False})
colors = plt.cm.viridis(np.linspace(.12,.85,6))
def save(fig,name):
    fig.tight_layout()
    fig.savefig(g/name,dpi=180,bbox_inches="tight")
    plt.close(fig)
def panel(title,xlabel,ylabel):
    fig,ax=plt.subplots(figsize=(8,5))
    ax.set(title=title,xlabel=xlabel,ylabel=ylabel)
    ax.grid(alpha=.22); ax.set_axisbelow(True)
    return fig,ax
fig,ax=panel("Supply variation • six simulated voltage transfer curves","Input voltage (V)","Output voltage (V)")
for v,run,c in zip(supplies,runs,colors):
    ax.plot(run[0],run[1],lw=2.3,color=c,label=f"VDD = {v:.1f} V")
    ax.scatter(run[3]["vm"],run[3]["vm"],s=22,color=c,zorder=4)
ax.plot([0,1.8],[0,1.8],"--",color="#999",label="Vin = Vout",lw=1)
ax.set(xlim=(0,1.8),ylim=(-.03,1.85));ax.legend(loc="upper right",framealpha=1)
save(fig,"supply_vtc_comparison.png")
fig,ax=panel("Static noise margins vs. supply voltage","Supply voltage (V)","Noise margin (V)")
for k,label,c in [("nml","NML","#2563eb"),("nmh","NMH","#137b71")]:
    ax.plot(supplies,[run[3][k] for run in runs],"o-",label=label,color=c,lw=2)
ax.plot(supplies,[min(run[3]["nml"],run[3]["nmh"]) for run in runs],"--",label="Worst-case margin",color="#b45309",lw=1.5)
ax.set_xticks(supplies);ax.legend(frameon=False,loc="upper left")
save(fig,"supply_noise_margins.png")
fig,ax=panel("Switching threshold vs. supply voltage","Supply voltage (V)","Switching threshold (V)")
ax.plot(supplies,[run[3]["vm"] for run in runs],"o-",color="#137b71",lw=2,label="Measured Vm")
ax.plot(supplies,supplies/2,"--",color="#8492a6",lw=1.5,label="VDD/2")
ax.set_xticks(supplies);ax.legend(frameon=False)
save(fig,"supply_switching_threshold.png")
fig,ax=panel("Transistor sizing variation • inverter VTC at 1.8 V","Input voltage (V)","Output voltage (V)")
for run,label,c in [(baseline,"Wp=1, Wn=0.36 µm","#2563eb"),(modified,"Wp=7, Wn=0.42 µm","#b45309")]:
    ax.plot(run[0],run[1],lw=2.5,color=c,label=label)
    vm=run[3]["vm"]
    ax.scatter(vm,vm,color=c,zorder=4)
    ax.annotate(f"Vm = {vm:.4f} V",(vm,vm),xytext=((-120,25) if run is baseline else (35,-40)),textcoords="offset points",color=c,arrowprops=dict(arrowstyle="-",color=c))
ax.plot([0,1.8],[0,1.8],"--",color="#8492a6",lw=1.2,label="Vin = Vout")
ax.set(xlim=(0,1.8),ylim=(-.03,1.85));ax.legend(loc="upper right",framealpha=1)
save(fig,"device_vtc_comparison.png")
fig,ax=panel("Transistor sizing variation • noise margin trade-off","Noise margin (V)","")
positions=np.arange(2); labels=["NML","NMH"]
for run,off,label,c in [(baseline,-.18,"Reference","#2563eb"),(modified,.18,"Modified","#b45309")]:
    bars=ax.barh(positions+off,[run[3][k.lower()] for k in labels],height=.32,label=label,color=c)
    ax.bar_label(bars,fmt="%.4f V",padding=5)
ax.set_yticks(positions,labels);ax.set(xlim=(0,1.06));ax.legend(loc="center right",framealpha=1)
save(fig,"device_noise_margins.png")
fig,ax=panel("Differential gain vs. input voltage • supply variation","Input voltage (V)","dVout/dVin (V/V)")
for v,run,c in zip(supplies,runs,colors):
    ax.plot(run[0],run[2],color=c,lw=1.8,label=f"{v:.1f} V")
ax.axhline(-1,color="#b45309",ls="--",label="Gain = −1")
ax.set_xlim(0,1.8);ax.legend(loc="lower right",frameon=False,ncol=2)
save(fig,"supply_gain_comparison.png")
