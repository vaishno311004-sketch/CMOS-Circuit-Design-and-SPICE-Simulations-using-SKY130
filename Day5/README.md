# Day 5 — CMOS Power Supply and Device Variation Robustness Evaluation

[Workshop home](../README.md) | [Day 4 — CMOS noise margin robustness](../Day4/README.md)

## Topics covered

- NgspiceSky130 — CMOS power supply and device variation robustness evaluation
- Static behavior evaluation — CMOS inverter robustness — device variation
- SKY130 Device Variation Labs

## Objectives

Evaluate how supply voltage and transistor dimensions affect the CMOS inverter voltage transfer characteristic (VTC), switching threshold, differential gain and static noise margins. Compare the six supply voltage configurations and a modified transistor sizing against the Day 4 reference.

## 1. Theory

A CMOS inverter's static transfer characteristic depends on supply voltage, transistor threshold voltages and relative pull-up and pull-down strengths. Decreasing the supply voltage reduces the available output swing and can reduce absolute static noise tolerance. Stronger PMOS drive relative to the NMOS tends to shift the switching threshold toward a higher input voltage. The precise response depends on the compact transistor models.

The switching threshold Vm occurs where Vin = Vout. The input thresholds VIL and VIH are obtained from the first and second crossings of the differential gain through −1. VOH is Vout at VIL, and VOL is Vout at VIH.

```text
gain = dVout/dVin
NML = VIL − VOL
NMH = VOH − VIH
Worst-case static margin = min(NML, NMH)
```

Device dimensions are deliberately changed in this experiment. This is a deterministic sizing sensitivity study, not a process-corner, random mismatch or statistical manufacturing-variation analysis.

## 2. Simulation setup

| Parameter | Supply variation | Device variation |
|---|---|---|
| Simulator | Ngspice 45.2 | Ngspice 45.2 |
| Model | SKY130 1.8 V NFET/PFET | SKY130 1.8 V NFET/PFET |
| Process corner | TT | TT |
| Temperature | 27 °C | 27 °C |
| VDD | 1.8, 1.6, 1.4, 1.2, 1.0, 0.8 V | 1.8 V |
| PMOS W/L | 1 / 0.15 µm | 7 / 0.15 µm |
| NMOS W/L | 0.36 / 0.15 µm | 0.42 / 0.15 µm |
| Load capacitance | 50 fF | 50 fF |
| DC sweep | Vin 0–1.8 V, 10 mV step | Vin 0–1.8 V, 10 mV step |
| Data points | 181 per voltage | 181 |

The common sweep range allows overlays on the same input axis; at reduced supplies some input points exceed VDD. This is an exploratory DC simulation, not a demonstration that driving above a particular reduced supply or operating at that supply is qualified for hardware. Only TT at 27 °C is evaluated. The capacitor is included for continuity with earlier labs and does not affect the settled ideal DC load.

## 3. Power supply variation

The original supply variation netlist alters VDD in 0.2 V steps, runs six DC sweeps and overlays the outputs.

```spice
XM1 out in vdd vdd sky130_fd_pr__pfet_01v8 w=1 l=0.15
XM2 out in 0 0 sky130_fd_pr__nfet_01v8 w=0.36 l=0.15
Cload out 0 50fF
Vdd vdd 0 1.8V
Vin in 0 1.8V
```

- [Original workshop supply netlist](netlists/day5_inv_supplyvariation_Wp1_Wn036.spice)
- [Automated measurement netlist used for the results](netlists/day5_supply_measurements.spice)
- [Actual Ngspice batch log](reports/supply_variation.log)

### Original simulation screenshot

![Ngspice six-curve supply variation VTC](screenshots/03_supply_variation_vtc.webp)

### Combined VTC from exported simulation points

![Combined supply VTC with switching points](graphs/supply_vtc_comparison.png)

The high output plateau tracks the supply, and the switching threshold shifts toward lower input voltages as VDD is reduced.

### Measured results

| VDD (V) | Vm (V) | VIL (V) | VIH (V) | VOH (V) | VOL (V) | NML (V) | NMH (V) | Minimum gain (V/V) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1.8 | 0.880915 | 0.743630 | 1.003676 | 1.744244 | 0.077945 | 0.665686 | 0.740568 | -11.5075 |
| 1.6 | 0.791484 | 0.686145 | 0.895146 | 1.559362 | 0.052022 | 0.634123 | 0.664216 | -11.9880 |
| 1.4 | 0.700353 | 0.619819 | 0.788723 | 1.371789 | 0.032535 | 0.587284 | 0.583066 | -12.3829 |
| 1.2 | 0.610654 | 0.547360 | 0.687171 | 1.179547 | 0.022467 | 0.524892 | 0.492376 | -13.0959 |
| 1.0 | 0.530887 | 0.480236 | 0.596910 | 0.982189 | 0.018992 | 0.461244 | 0.385279 | -13.3905 |
| 0.8 | 0.458257 | 0.415523 | 0.517144 | 0.783391 | 0.017333 | 0.398190 | 0.266247 | -12.7215 |

| Supply | Raw DC data | Numerical report |
|---|---|---|
| 1.8 V | [Data](graphs/supply_V18.dat) | [Report](reports/supply_V18.txt) |
| 1.6 V | [Data](graphs/supply_V16.dat) | [Report](reports/supply_V16.txt) |
| 1.4 V | [Data](graphs/supply_V14.dat) | [Report](reports/supply_V14.txt) |
| 1.2 V | [Data](graphs/supply_V12.dat) | [Report](reports/supply_V12.txt) |
| 1.0 V | [Data](graphs/supply_V10.dat) | [Report](reports/supply_V10.txt) |
| 0.8 V | [Data](graphs/supply_V08.dat) | [Report](reports/supply_V08.txt) |

![Supply vs switching threshold](graphs/supply_switching_threshold.png)

![Supply vs noise margins](graphs/supply_noise_margins.png)

![Differential gain comparison](graphs/supply_gain_comparison.png)

### Observations

- Both absolute noise margins decrease as the supply falls across the tested range.
- The largest worst-case static margin occurs at 1.8 V: 0.6656855 V.
- The most balanced margins occur at 1.4 V: NML = 0.5872838 V, NMH = 0.5830662 V, a difference of about 4.22 mV. This is not the configuration with the largest absolute margin.
- At 0.8 V, the worst-case margin is 0.2662471 V, about 60.0% below the 1.8 V reference.
- The largest sampled gain magnitude occurs at 1.0 V (13.3905 V/V). A larger differential gain does not by itself guarantee a larger absolute noise margin.
- The 1.8 V measurements reproduce the Day 4 values. Positive static margins at lower supplies are evidence for this DC model setup only, not proof of reliable dynamic switching or arbitrary PVT operation.

## 4. Device dimension variation

The modified inverter uses a much larger PMOS-to-NMOS width ratio, keeping channel lengths and supply fixed.

```spice
XM1 out in vdd vdd sky130_fd_pr__pfet_01v8 w=7 l=0.15
XM2 out in 0 0 sky130_fd_pr__nfet_01v8 w=0.42 l=0.15
```

- [Original device variation netlist](netlists/day5_inv_devicevariation_wp7_wn042.spice)
- [Original exported device data](graphs/device_variation_vtc.dat)
- [Original measurement report](reports/device_variation_results.txt)

![Reference and modified inverter VTC](graphs/device_vtc_comparison.png)

| Quantity | Reference | Modified |
|---|---:|---:|
| PMOS width (µm) | 1.00 | 7.00 |
| NMOS width (µm) | 0.36 | 0.42 |
| Wp/Wn | 2.7778 | 16.6667 |
| Vm (V) | 0.880915 | 0.988208 |
| VIL (V) | 0.743630 | 0.872250 |
| VIH (V) | 1.003676 | 1.151970 |
| VOH (V) | 1.744244 | 1.747513 |
| VOL (V) | 0.077945 | 0.063305 |
| NML (V) | 0.665686 | 0.808944 |
| NMH (V) | 0.740568 | 0.595543 |
| Worst-case margin (V) | 0.665686 | 0.595543 |
| Minimum gain (V/V) | -11.5075 | -9.41881 |

![Device variation noise margin comparison](graphs/device_noise_margins.png)

The modified inverter exhibits a 107.293 mV increase in switching threshold. Low noise margin improves by approximately 143.3 mV, while high noise margin decreases by approximately 145.0 mV. The worst-case margin falls by 70.1 mV (about 10.5%). This illustrates why a stronger pull-up is not automatically better for balanced logic-level immunity.

The device variation waveform is generated from the actual 181 exported points; the separate device and measurement terminal screenshots were not supplied. The original reports are retained as numerical evidence. The optional standalone PMOS Id–Vgs file was not available and was not needed for the two documented inverter experiments.

## 5. Reproduction

Use the existing workshop design directory containing the matching SKY130 model tree. The PDK library is an external prerequisite and is not duplicated here.

```bash
cd ~/CMOS_Workshop/sky130CircuitDesignWorkshop/design
ngspice day5_inv_supplyvariation_Wp1_Wn036.spice
```

To regenerate the six numerical reports, copy the automated netlist from this folder into the design directory; it contains the original absolute output paths. Adapt those paths to your local Day5 directory before running it (create graphs and reports folders first).

```bash
ngspice -b day5_supply_measurements.spice > ~/CMOS_Workshop/Day5/reports/supply_variation.log 2>&1
```

For the modified inverter:

```bash
ngspice day5_inv_devicevariation_wp7_wn042.spice
```

Then enter individually in Ngspice:

```text
setplot dc1
plot v(out) vs v(in)
let gain = deriv(v(out))
meas dc vm FIND v(in) WHEN v(out)=v(in)
meas dc vil FIND v(in) WHEN gain=-1 FALL=1
meas dc vih FIND v(in) WHEN gain=-1 RISE=1
meas dc voh FIND v(out) WHEN gain=-1 FALL=1
meas dc vol FIND v(out) WHEN gain=-1 RISE=1
meas dc gain_min MIN gain
let nml = vil - vol
let nmh = voh - vih
print vm vil vih voh vol nml nmh gain_min
set wr_vecnames
set wr_singlescale
wrdata /home/vidyashree/CMOS_Workshop/Day5/graphs/device_variation_vtc.dat v(in) v(out) gain
print vm vil vih voh vol nml nmh gain_min > /home/vidyashree/CMOS_Workshop/Day5/reports/device_variation_results.txt
```

### Regenerate the figures and verify data

From the Day5 folder with Python 3, NumPy and Matplotlib available:

```bash
python3 plot_results.py
```

The script reads the original Ngspice exports, checks all seven sets have 181 samples, interpolates the gain crossings and switching threshold, and independently checks all eight measured values per configuration. It reconstructs six PNG graphs and the [verified CSV results](graphs/verified_results.csv). This verifies the stored results without rerunning the transistor-level simulation. The 10 mV step and interpolation limit the precision of the extracted thresholds.

## Conclusion

Day 5 demonstrates that supply scaling and transistor sizing affect static noise immunity of SKY130 CMOS inverters. Reducing VDD decreases both absolute margins; increasing relative PMOS width pushes the switching threshold higher at the cost of reduced high-level noise tolerance. The reference 1.8 V inverter has the highest worst-case margin among these supply cases. These simulations complete the workshop's two core Day 5 inverter experiments; further transient, temperature, process-corner and mismatch analysis would be required for a comprehensive robustness assessment.
