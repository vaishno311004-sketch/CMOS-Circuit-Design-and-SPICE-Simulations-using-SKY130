# Day 3 — CMOS Switching Threshold and Dynamic Simulations

[← Workshop home](../README.md) | [Day 2 — Velocity saturation and CMOS inverter VTC](../Day2/README.md)

## Topics covered

- NgspiceSky130 — Day 3: CMOS switching threshold and dynamic simulations
- NgspiceSky130_D3SK2 — Static behavior evaluation: CMOS inverter robustness — switching threshold
- SKYSPICE_D3SK2 — L6: Applications of CMOS inverter in clock network and STA

## Objectives

Study the inverter switching threshold, investigate the effect of PMOS width on static and dynamic behavior, measure propagation delay, and identify a candidate sizing ratio with balanced rise and fall delays for a specified output load.

## 1. Theory

The voltage transfer characteristic (VTC) describes the DC output voltage as a function of the input voltage. The switching threshold, Vm, is the point where Vin = Vout. For a CMOS inverter without a resistive DC output load, NMOS and PMOS drain-current magnitudes balance at its operating point.

An ideal long-channel square-law approximation, assuming both devices are saturated at Vm, gives:

```text
βn (Vm − Vtn)² = βp (VDD − Vm − |Vtp|)²
r = sqrt(βp/βn)
Vm = (Vtn + r(VDD − |Vtp|))/(1 + r)
```

Here β = μCox W/L. This simplified equation gives intuition, not an exact prediction for the SKY130 short-channel compact models. Increasing PMOS width while holding the NMOS dimensions fixed generally increases pull-up strength and shifts Vm toward a higher input voltage.

In transient analysis, the PMOS charges the output capacitance and the NMOS discharges it. Their different drive strengths produce different propagation delays.

- **tPHL:** input rising through 50% of VDD to output falling through 50% of VDD.
- **tPLH:** input falling through 50% of VDD to output rising through 50% of VDD.
- Average propagation delay = (tPHL + tPLH)/2.
- Delay imbalance = |tPHL − tPLH|.

These are propagation delays, not output rise/fall transition times (which use separate slew thresholds such as 10% and 90%).

## 2. Experimental setup

| Parameter | Configuration |
| --- | --- |
| Operating system | Ubuntu Linux |
| Simulator | Ngspice 45.2 |
| PDK | SKY130 1.8 V MOSFETs |
| Process corner | TT |
| Temperature | 27°C (simulation logs) |
| VDD | 1.8 V |
| Load capacitance | 50 fF |
| NMOS width | 0.36 µm |
| NMOS and PMOS length | 0.15 µm |
| Baseline PMOS width | 0.84 µm |
| Transient input | PULSE(0 1.8 0 100p 100p 2n 4n) |
| Simulation duration | 10 ns |
| Fine transient maximum step | 1 ps |
| Propagation delay threshold | 0.9 V (50% VDD) |

The course reference uses earlier 2.5 V devices and a 10 fF load. This implementation follows the supplied SKY130 workshop netlists instead, using 1.8 V and 50 fF consistently across the sizing experiment.

## 3. Lab 1 — Baseline inverter DC analysis

```spice
XM1 out in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15
XM2 out in 0 0 sky130_fd_pr__nfet_01v8 w=0.36 l=0.15
Cload out 0 50fF
Vdd vdd 0 1.8V
Vin in 0 1.8V
.op
.dc Vin 0 1.8 0.01
```

![Baseline VTC netlist](screenshots/01_inverter_vtc_netlist.png)

```bash
ngspice day3_inv_vtc_Wp084_Wn036.spice
```

```spice
setplot dc1
plot v(out) v(in)
meas dc vm FIND v(in) WHEN v(out)=v(in)
```

![Baseline inverter voltage transfer characteristic](screenshots/03_baseline_inverter_vtc.png)

![Switching threshold measurement](screenshots/04_switching_threshold.png)

The original 10 mV DC sweep gives **Vm = 0.8769191 V**. The finer 1 mV sizing sweep gives 0.8769092 V for the same geometry and agrees with the Day 2 result (~0.876909 V). The small numerical difference reflects the sampling/interpolation resolution.

[Baseline netlist](netlists/day3_inv_vtc_Wp084_Wn036.spice) · [Original VTC export](graphs/vtc_Wp084_Wn036.dat)

## 4. Lab 2 — Transient analysis and propagation delay

![Original transient netlist](screenshots/02_inverter_transient_netlist.png)

The original netlist uses `.tran 1n 10n`. For precise delay measurements, a separate copy was created with a 1 ps output increment and maximum integration step.

```spice
Vin in 0 PULSE(0 1.8 0 100p 100p 2n 4n)
.tran 1p 10n 0 1p
```

```bash
ngspice day3_inv_tran_precise.spice
```

```spice
setplot tran1
plot v(in) v(out)
meas tran tphl TRIG v(in) VAL=0.9 RISE=2 TARG v(out) VAL=0.9 FALL=2
meas tran tplh TRIG v(in) VAL=0.9 FALL=2 TARG v(out) VAL=0.9 RISE=2
```

![Baseline transient input and output waveform](screenshots/05_baseline_transient_graph.png)

![Baseline propagation delay measurement](screenshots/06_baseline_propagation_delays.png)

The second cycle is measured so the delay is not taken from the first switching event. The second rising input crosses 0.9 V at 4.05 ns; the second falling input crosses at 6.15 ns. For the baseline inverter, the fall propagation delay is **286.60 ps**, the rise propagation delay is **331.58 ps**, and their mismatch is **44.98 ps**.

[Original transient netlist](netlists/day3_inv_tran_Wp084_Wn036.spice) · [Fine-step netlist](netlists/day3_inv_tran_precise.spice) · [Original transient data](graphs/tran_Wp084_Wn036.dat)

## 5. Lab 3 — PMOS width variation

The NMOS width and both channel lengths were held fixed. An automated Ngspice sweep ran DC analysis and transient analysis independently for each PMOS width, exporting the results and logging the measured delays.

Each successful configuration produced 1801 DC samples (Vin = 0–1.8 V, increment 1 mV) and 10035 transient samples over 10 ns.

![Initial sizing sweep terminal output](screenshots/07_pmos_width_variation_results.png)

An intermediate width of 0.99 µm was also tested to investigate the crossover between the fall and rise delays.

![Intermediate sizing simulation result](screenshots/08_optimized_sizing_results.png)

### Sizing comparison

| Wp (µm) | Wp/Wn | Vm (V) | tPHL (ps) | tPLH (ps) | Mean (ps) | Mismatch (ps) | Report |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 0.36 | 1.00 | — | — | — | — | — | [Failed](reports/Wp036.log) |
| 0.72 | 2.00 | 0.863901 | 285.64 | 371.65 | 328.65 | 86.01 | [Log](reports/Wp072.log) |
| 0.84 | 2.33 | 0.876909 | 286.60 | 331.58 | 309.09 | 44.98 | [Log](reports/Wp084.log) |
| 0.90 | 2.50 | 0.878511 | 287.00 | 310.19 | 298.59 | 23.19 | [Log](reports/Wp090.log) |
| **0.99** | **2.75** | **0.880680** | **287.52** | **283.90** | **285.71** | **3.62** | [Log](reports/Wp099.log) |
| 1.08 | 3.00 | 0.881579 | 287.99 | 260.74 | 274.37 | 27.25 | [Log](reports/Wp108.log) |
| 1.44 | 4.00 | 0.897508 | 289.82 | 200.69 | 245.25 | 89.13 | [Log](reports/Wp144.log) |
| 1.80 | 5.00 | 0.907858 | 291.54 | 169.52 | 230.53 | 122.02 | [Log](reports/Wp180.log) |

[Full numerical results (CSV)](graphs/sizing_summary.csv)

### Equal-width configuration

The supplied PDK did not resolve a valid PMOS model for W = 0.36 µm, L = 0.15 µm. Its log reports `could not find a valid modelname` and `no simulations run!`. This is consistent with a geometry/model-bin limitation of the specific supplied library, not proof that every SKY130 implementation rejects that geometry. The [netlist](netlists/day3_sizing_Wp036.spice) and [error log](reports/Wp036.log) are retained. No data or measurements were fabricated for this configuration.

## 6. Analysis and observations

### VTC and switching threshold

![VTC curves and measured switching threshold versus sizing ratio](graphs/vtc_sizing_comparison.png)

The switching threshold increases from 0.863901 V at ratio 2.0 to 0.907858 V at ratio 5.0. Increasing the PMOS width strengthens the pull-up network and generally moves the VTC transition toward higher Vin.

### Delay balance

![Rise/fall propagation delays and absolute delay mismatch against width ratio](graphs/delay_comparison.png)

The fall delay increases slightly with PMOS width; the rise delay decreases markedly as the pull-up device becomes stronger. Added transistor parasitics and other compact-model effects also influence the delays.

The best-balanced **tested** configuration has Wp = 0.99 µm and Wn = 0.36 µm, giving Wp/Wn = 2.75. Its mismatch of 3.6153 ps is approximately 1.27% of its mean delay and about 92% smaller than the baseline mismatch. This does not imply it minimizes mean delay: the largest tested PMOS has a smaller mean but a much greater imbalance.

![Baseline and best-balanced inverter transient waveforms](graphs/transient_waveforms.png)

![Second-cycle edge measurements at the 0.9 V crossing](graphs/delay_waveform_detail.png)

The figures are regenerated from the original numerical data. The measurement script independently interpolates the VTC zero-crossing and second-cycle voltage crossings and checks them against the Ngspice reports.

[Best-balanced netlist](netlists/day3_sizing_Wp099.spice) · [VTC data](graphs/vtc_Wp099.dat) · [Transient data](graphs/tran_Wp099.dat)

## 7. Applications of CMOS inverters in clock networks and STA

- **Clock buffers:** A pair of inverters can form a non-inverting buffer, restoring signal levels and driving downstream capacitive loads.
- **Duty-cycle distortion:** Unequal rise and fall propagation delays can change the high and low pulse widths after a buffer or inverter chain. More balanced propagation delays help limit this distortion for the characterized input slew and load.
- **Clock tree synthesis:** Buffer sizes and placement affect insertion delay, transition time, skew and power. Delay-balanced inverters can be useful building blocks, but a complete tree requires analysis across loads, input slews, process corners, voltages and temperatures.
- **Static timing analysis:** Liberty timing libraries characterize cell delay and output slew as functions of input transition time and output load. STA uses these tables and timing arcs to calculate arrival times and setup/hold slack. A single inverter experiment illustrates how such delay measurements arise; it does not replace cell characterization or a full timing analysis.
- **Trade-off:** A wider PMOS may improve pull-up delay but increases area and gate/parasitic capacitance. Selecting an inverter size depends on the target load, input slew, power, area, duty cycle and timing objectives.

The reported 2.75 ratio is therefore a candidate for the specified TT, 27°C, 1.8 V, 50 fF and 100 ps input-edge conditions, not a universal clock buffer sizing rule.

## 8. Reproduction

Clone the [SKY130 Circuit Design Workshop](https://github.com/kunalg123/sky130CircuitDesignWorkshop) and run the netlists from its `design/` directory so the relative model-library path resolves. Original sizing netlists retain their absolute output paths from the lab; the included runner rewrites only the output directory in temporary copies.

From this repository's root:

```bash
bash Day3/run_sizing.sh ~/CMOS_Workshop/sky130CircuitDesignWorkshop/design
```

The runner saves newly generated data and logs into a separate results directory to avoid overwriting archived evidence. To recreate the included graphs and CSV directly from the archived data:

```bash
python3 -m pip install numpy matplotlib
python3 Day3/plot_results.py
```

## 9. Conclusion

The CMOS switching threshold and dynamic behavior were studied using SKY130 Ngspice simulations. Seven sizing configurations were successfully characterized and one unsupported equal-width geometry was documented. Increasing PMOS width improved rise propagation delay and shifted the switching threshold. A ratio of 2.75 produced the smallest observed delay imbalance, demonstrating the importance of sizing in clock buffer design and timing characterization.

## References and evidence

- [SKY130 Circuit Design Workshop](https://github.com/kunalg123/sky130CircuitDesignWorkshop) — upstream baseline netlists and PDK dependency.
- [Ngspice documentation](https://ngspice.sourceforge.io/docs.html) — simulator documentation.

All eight original lab screenshots, eleven netlists and correctly named exports/reports from the corrected archive are preserved. Three stale files with unexpanded filename variables from the earlier automation attempt were excluded because their configuration identity was ambiguous; they were superseded by the corrected per-configuration exports. Additional plots and tables use the corrected simulation data.
