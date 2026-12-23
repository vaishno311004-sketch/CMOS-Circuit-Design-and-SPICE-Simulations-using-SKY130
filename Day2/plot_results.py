"""Regenerate Day 2 figures and numerical results from original Ngspice exports."""
from pathlib import Path
import csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

G = Path(__file__).resolve().parent / "graphs"
def load(name, header, rows):
    p=G/name
    with p.open() as f:
        assert f.readline().split()==header.split(), p
    a=np.loadtxt(p,skiprows=1)
    assert a.shape==(rows,len(header.split())) and np.isfinite(a).all(), p
    return a

def crossing(x,y):
    exact=np.flatnonzero(y==0)
    idx=np.flatnonzero((y[:-1]<0)&(y[1:]>0) | (y[:-1]>0)&(y[1:]<0))
    roots=[float(x[i]) for i in exact]+[float(x[i]-y[i]*(x[i+1]-x[i])/(y[i+1]-y[i])) for i in idx]
    assert len(roots)==1, roots
    return roots[0]

def style(ax,x,y,xlim=(0,1.8)):
    ax.set(xlabel=x,ylabel=y,xlim=xlim)
    ax.grid(alpha=.2)
    ax.spines[["right","top"]].set_visible(False)

def save(fig,name):
    fig.savefig(G/name,dpi=170)
    plt.close(fig)

def main():
    a=load("nmos_idvds_L015_W039.dat","v-sweep v(vdd) v(n1) id",190)
    b=load("nmos_idvgs_L015_W039.dat","v-sweep v(vdd) v(n1) id",19)
    c=load("cmos_load_curves.dat","v-sweep v(in) v(out) idn idp",3439)
    d=load("cmos_inverter_vtc.dat","v-sweep v(in) v(out)",1801)
    assert np.allclose(b[:,1],1.8)
    assert np.allclose(d[:,1],np.linspace(0,1.8,1801))
    fig,axs=plt.subplots(1,2,figsize=(11.2,4.5),layout="constrained",sharey=True)
    for gate in np.unique(a[:,2]):
        s=a[a[:,2]==gate]
        assert len(s)==19 and np.allclose(s[:,1],np.linspace(0,1.8,19))
        axs[0].plot(s[:,1],s[:,3]*1e6,color=plt.cm.viridis(.12+.76*gate/1.8),label=f"{gate:.1f} V",lw=1.8)
    axs[0].legend(title="Vgs",ncol=2,fontsize=8,loc="upper left",frameon=True,framealpha=1)
    axs[0].set_title("Output characteristics",loc="left",fontweight="bold")
    style(axs[0],"Vds (V)","Id (µA)")
    axs[1].plot(b[:,2],b[:,3]*1e6,"o-",ms=3,color="#176B87",lw=2)
    axs[1].set_title("Transfer characteristics | Vds = 1.8 V",loc="left",fontweight="bold")
    style(axs[1],"Vgs (V)","Id (µA)")
    axs[0].set_ylim(-5,245)
    fig.suptitle("Short-channel SKY130 NMOS · W = 0.39 µm, L = 0.15 µm",fontweight="bold")
    save(fig,"nmos_characteristics.png")
    fig,ax=plt.subplots(figsize=(8.3,4.8),layout="constrained")
    pairs=[]
    for k,gate in enumerate(np.unique(c[:,1])):
        s=c[c[:,1]==gate]
        assert len(s)==181 and np.allclose(s[:,2],np.linspace(0,1.8,181))
        # Only compare curves from the same input voltage.
        root=crossing(s[:,2],s[:,3]-s[:,4])
        direct=float(np.interp(gate,d[:,1],d[:,2]))
        current=float(np.interp(root,s[:,2],s[:,3]))
        pairs.append((gate,root,direct,root-direct,current))
        ax.plot(s[:,2],s[:,3]*1e6,color="#B94435",lw=1.1,alpha=.68,label="NMOS" if k==0 else None)
        ax.plot(s[:,2],s[:,4]*1e6,color="#255C9C",lw=1.1,alpha=.68,label="PMOS" if k==0 else None)
    p=np.asarray(pairs)
    ax.scatter(p[:,1],p[:,4]*1e6,c="#1B1B1B",s=20,zorder=3,label="Same-Vin intersections")
    style(ax,"Forced output voltage (V)","Current (µA)")
    ax.set_title("Merged load curves | Vin = 0–1.8 V, 0.1 V steps",loc="left",fontweight="bold")
    ax.set_ylim(-5,215)
    ax.legend(frameon=False,loc="upper center",ncol=3,fontsize=9)
    save(fig,"merged_load_curves.png")
    fig,axs=plt.subplots(1,3,figsize=(11,3.9),sharey=True,layout="constrained")
    for ax,gate in zip(axs,[.8,.9,1.0]):
        s=c[np.isclose(c[:,1],gate)]
        root=crossing(s[:,2],s[:,3]-s[:,4])
        current=float(np.interp(root,s[:,2],s[:,3]))*1e6
        ax.plot(s[:,2],s[:,3]*1e6,label="NMOS",color="#B94435",lw=2)
        ax.plot(s[:,2],s[:,4]*1e6,label="PMOS",color="#255C9C",lw=2)
        ax.scatter(root,current,color="black",zorder=3)
        ax.axvline(root,color="gray",ls=":",lw=1)
        ax.set_title(f"Vin = {gate:.1f} V\nVout ≈ {root:.3f} V",fontweight="bold")
        style(ax,"Forced Vout (V)","Current (µA)")
    axs[0].legend(frameon=False)
    fig.suptitle("Finding one current-balance intersection per input bias",fontweight="bold")
    save(fig,"load_curve_intersections.png")
    vm=crossing(d[:,1],d[:,2]-d[:,1])
    fig,ax=plt.subplots(figsize=(8.4,5.1),layout="constrained")
    ax.plot(d[:,1],d[:,2],color="#B94435",lw=2.5,label="Direct inverter DC sweep")
    ax.scatter(p[:,0],p[:,1],s=28,facecolors="white",edgecolors="#255C9C",linewidths=1.5,zorder=3,label="Load-curve intersections")
    ax.plot(d[:,1],d[:,1],ls="--",color="#888888",label="Vout = Vin")
    ax.scatter([vm],[vm],c="#14805E",s=45,zorder=4)
    ax.annotate(f"Vm = {vm:.6f} V",(vm,vm),xytext=(.16,.55),arrowprops={"arrowstyle":"->","color":"#14805E"},color="#12674C",fontweight="bold")
    style(ax,"Input voltage, Vin (V)","Output voltage, Vout (V)")
    ax.set(ylim=(-.03,1.85))
    ax.set_title("CMOS inverter voltage transfer characteristic",loc="left",fontweight="bold")
    ax.legend(loc="upper right",frameon=True,framealpha=1,fontsize=9)
    save(fig,"inverter_vtc_comparison.png")
    with (G/"load_curve_intersections.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["Vin_V","Vout_interpolated_V","Vout_direct_V","difference_V","balance_current_A"]);w.writerows(pairs)
    with (G/"simulation_summary.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["metric","value","unit"])
        w.writerows([["Id-Vds points",len(a),"points"],["Id-Vgs points",len(b),"points"],["Load-curve points",len(c),"points"],["VTC points",len(d),"points"],["Id-Vds maximum",a[:,3].max()*1e6,"µA"],["Id-Vgs maximum",b[:,3].max()*1e6,"µA"],["Switching threshold",vm,"V"],["Vout at Vin=0",d[0,2],"V"],["Vout at Vin=1.8",d[-1,2],"V"],["Maximum absolute Vout difference",np.abs(p[:,3]).max()*1e3,"mV"]])
if __name__=="__main__":
    main()
