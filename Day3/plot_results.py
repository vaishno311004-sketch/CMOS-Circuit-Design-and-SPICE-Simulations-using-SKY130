"""Reproduce Day 3 analysis from the corrected original Ngspice files."""
from pathlib import Path
import csv,re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent
G=ROOT/'graphs'
R=ROOT/'reports'
TAGS=['036','072','084','090','099','108','144','180']
def data(name,header):
    p=G/name
    with p.open() as f: assert f.readline().split()==header.split(),p
    a=np.loadtxt(p,skiprows=1)
    assert np.isfinite(a).all() and np.all(np.diff(a[:,0])>0),p
    return a
def crosses(x,y,level,rising):
    mask=(y[:-1]<level)&(y[1:]>=level) if rising else (y[:-1]>level)&(y[1:]<=level)
    i=np.flatnonzero(mask)
    return x[i]+(level-y[i])*(x[i+1]-x[i])/(y[i+1]-y[i])
def style(ax,x,y):
    ax.set(xlabel=x,ylabel=y); ax.grid(alpha=.2)
    ax.spines[['top','right']].set_visible(False)
def save(f,n):
    f.savefig(G/n,dpi=170);plt.close(f)
def main():
    records=[]; waves={}; vtcs={}
    for tag in TAGS:
        wp=int(tag)/100; ratio=wp/.36
        log=(R/f'Wp{tag}.log').read_text()
        matches={k:float(v) for k,v in re.findall(r'^(vm|tphl|tplh)\s*=\s*([+\-\d.eE]+)',log,re.M)}
        if tag=='036':
            assert not matches and 'could not find a valid modelname' in log
            records.append([wp,ratio,'failed',None,None,None,None,None,None,None])
            continue
        assert set(matches)=={'vm','tphl','tplh'}
        v=data(f'vtc_Wp{tag}.dat','v-sweep v(in) v(out)')
        t=data(f'tran_Wp{tag}.dat','time v(in) v(out)')
        assert len(v)==1801 and np.allclose(v[:,1],v[:,0]) and len(t)==10035
        vm=crosses(v[:,1],v[:,2]-v[:,1],0,False)[0]
        ir=crosses(t[:,0],t[:,1],.9,True)[1]
        iff=crosses(t[:,0],t[:,1],.9,False)[1]
        of=crosses(t[:,0],t[:,2],.9,False)[1]
        orr=crosses(t[:,0],t[:,2],.9,True)[1]
        tphl=matches['tphl']*1e12;tplh=matches['tplh']*1e12
        assert abs(vm-matches['vm'])<1e-6
        assert abs((of-ir)*1e12-tphl)<.02 and abs((orr-iff)*1e12-tplh)<.02
        records.append([wp,ratio,'success',matches['vm'],tphl,tplh,(tphl+tplh)/2,abs(tphl-tplh),len(v),len(t)])
        vtcs[tag]=v;waves[tag]=t
    with (G/'sizing_summary.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['Wp_um','Wp_over_Wn','status','Vm_V','tPHL_ps','tPLH_ps','average_delay_ps','absolute_mismatch_ps','DC_rows','transient_rows']);w.writerows(records)
    good=np.array([[r[i] for i in [1,3,4,5,6,7]] for r in records if r[2]=='success'])
    best=good[np.argmin(good[:,5])]
    assert abs(best[0]-2.75)<1e-9
    fig,axs=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    ax=axs[0]
    x=good[:,0]
    ax.plot(x,good[:,2],'o-',label='tPHL (fall)',color='#176B87')
    ax.plot(x,good[:,3],'s-',label='tPLH (rise)',color='#B94435')
    ax.axvline(best[0],ls=':',color='#14805E');ax.legend(frameon=False)
    style(ax,'PMOS/NMOS width ratio','Propagation delay (ps)')
    ax.set_title('Rise and fall delay',loc='left',fontweight='bold')
    ax=axs[1]
    ax.plot(x,good[:,5],'o-',color='#475569')
    ax.scatter([best[0]],[best[5]],color='#14805E',zorder=4)
    ax.annotate(f'2.75: {best[5]:.2f} ps',(best[0],best[5]),xytext=(3.05,40),arrowprops={'arrowstyle':'->'},color='#14805E')
    style(ax,'PMOS/NMOS width ratio','Absolute delay mismatch (ps)')
    ax.set_title('Best balance among tested sizes',loc='left',fontweight='bold')
    fig.suptitle('Sizing trade-off | TT · 27°C · 1.8 V · 50 fF',fontweight='bold')
    save(fig,'delay_comparison.png')
    fig,axs=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    for k,(tag,v) in enumerate(vtcs.items()):
        ratio=int(tag)/36
        axs[0].plot(v[:,1],v[:,2],color=plt.cm.viridis(.1+.8*k/6),label=f'{ratio:.2f}',lw=1.7)
    axs[0].plot([0,1.8],[0,1.8],'--',color='gray',lw=1)
    axs[0].legend(title='Wp/Wn',loc='lower left',frameon=True,fontsize=8,ncol=2)
    axs[0].set_title('Inverter VTCs',loc='left',fontweight='bold')
    style(axs[0],'Input voltage (V)','Output voltage (V)')
    axs[1].plot(good[:,0],good[:,1],'o-',color='#176B87')
    axs[1].axhline(.9,color='gray',ls='--',label='VDD/2')
    axs[1].scatter(best[0],best[1],color='#14805E',zorder=4)
    axs[1].legend(frameon=False)
    style(axs[1],'PMOS/NMOS width ratio','Switching threshold (V)')
    axs[1].set_title('Switching threshold vs sizing',loc='left',fontweight='bold')
    save(fig,'vtc_sizing_comparison.png')
    fig,axs=plt.subplots(2,1,figsize=(10,6),layout='constrained',sharex=True)
    for ax,tag in zip(axs,['084','099']):
        t=waves[tag]
        ax.plot(t[:,0]*1e9,t[:,1],label='Vin',color='#B94435',lw=1.3)
        ax.plot(t[:,0]*1e9,t[:,2],label='Vout',color='#176B87',lw=1.8)
        ax.axhline(.9,color='gray',ls=':',lw=.8)
        style(ax,'Time (ns)','Voltage (V)')
        ax.set_title(f'Wp = {int(tag)/100:.2f} µm | Wp/Wn = {int(tag)/36:.2f}',loc='left',fontweight='bold')
        ax.legend(loc='upper right',frameon=True,fontsize=8,ncol=2)
    save(fig,'transient_waveforms.png')
    fig,axs=plt.subplots(1,2,figsize=(10.8,4.6),layout='constrained',sharey=True)
    for ax,(window,edge,title) in zip(axs,[((3.95,4.65),4.05,'Output falling'),((6.05,6.75),6.15,'Output rising')]):
        t=waves['099'];ax.plot(t[:,0]*1e9,t[:,1],color='#B94435',lw=2,label='Vin')
        for tag,col in [('084','#7B8794'),('099','#176B87')]:
            t=waves[tag];ax.plot(t[:,0]*1e9,t[:,2],color=col,lw=2,label=f'Vout Wp={int(tag)/100:.2f} µm')
        ax.axhline(.9,color='gray',ls=':');ax.axvline(edge,color='gray',ls=':')
        val=best[2] if edge==4.05 else best[3]
        end=edge+val/1000
        ax.scatter([edge,end],[.9,.9],color='#14805E',zorder=5)
        ax.annotate(f'{val:.2f} ps',xy=(end,.9),xytext=(edge+.07,1.12),color='#14805E',arrowprops={'arrowstyle':'->'},fontsize=10)
        style(ax,'Time (ns)','Voltage (V)');ax.set_xlim(window)
        ax.set_title(title,loc='left',fontweight='bold')
    axs[0].legend(loc='lower left',frameon=True,fontsize=8)
    save(fig,'delay_waveform_detail.png')
    print('Verified all successful logs against exported waveforms; best ratio:',best)
if __name__=='__main__':main()
