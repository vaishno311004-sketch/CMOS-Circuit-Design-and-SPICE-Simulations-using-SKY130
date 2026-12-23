# Day 4 — CMOS Noise Margin Robustness Evaluation

[Workshop home](../README.md) | [Day 3 — CMOS switching threshold and dynamic simulations](../Day3/README.md)

## Topics covered

- NgspiceSky130 — Day 4: CMOS Noise Margin Robustness Evaluation
- Static behavior evaluation — CMOS inverter robustness — Noise margin
- SKY130 noise margin labs

## Objective

Evaluate the static noise immunity of a CMOS inverter with SKY130 transistor models, extract its input and output logic voltage limits from the voltage transfer characteristic (VTC), and calculate the low and high noise margins using the unity-gain method.

## 1. Theory

A CMOS inverter ideally maps a low input to a high output and a high input to a low output. Its VTC is the DC relationship between input and output voltage. The steep falling section separates the two valid logic states.

The input thresholds are determined by the two points where the differential voltage gain is equal to −1:

```text
dVout/dVin = -1
VIL = input voltage at first crossing (gain decreasing)
VIH = input voltage at second crossing (gain increasing)
VOH = Vout at VIL (minimum guaranteed high output for valid low inputs)
VOL = Vout at VIH (maximum guaranteed low output for valid high inputs)

NML = VIL - VOL
NMH = VOH - VIH
NMworst = min(NML, NMH)
Vm = Vin where Vin = Vout
```

Positive noise margins permit a cascaded inverter to tolerate some DC disturbances without leaving its valid input logic range. This analysis characterizes one inverter at one process, voltage and temperature condition; it does not establish immunity to every transient disturbance or across all PVT corners.

## 2. Simulation configuration

| Parameter | Value |
|---|---|
| Simulator | Ngspice 45.2 |
| Technology | SKY130 |
| Library | sky130_fd_pr/models/sky130.lib.spice |
| Process corner | TT |
| Simulation temperature | 27 °C (reported by Ngspice) |
| Supply voltage | 1.8 V |
| PMOS width / length | 1.00 / 0.15 µm |
| NMOS width / length | 0.36 / 0.15 µm |
| PMOS-to-NMOS width ratio | 2.7778 |
| Output capacitance | 50 fF |
| DC sweep | 0–1.8 V in 10 mV steps |
| DC samples | 181 |

The load capacitor does not draw steady-state DC current. It is included in the inverter netlist but would primarily affect transient behavior.

### SPICE circuit

```spice
XM1 out in vdd vdd sky130_fd_pr__pfet_01v8 w=1 l=0.15
XM2 out in 0 0 sky130_fd_pr__nfet_01v8 w=0.36 l=0.15
Cload out 0 50fF
Vdd vdd 0 1.8V
Vin in 0 1.8V
.dc Vin 0 1.8 0.01
```

[Complete original SPICE netlist](netlists/day4_inv_noisemargin_wp1_wn036.spice)

## 3. Lab: Voltage transfer characteristic

Launch the netlist from the workshop design directory and select the DC analysis:

```text
setplot dc1
plot v(out) vs v(in)
```

![Original Ngspice voltage transfer characteristic](screenshots/01_cmos_inverter_vtc.webp)

The output is approximately 1.8 V at low input voltage and approaches ground at high input voltage. The switching point is near the center of the supply range.

![Annotated VTC from exported simulation data](graphs/annotated_vtc.png)

The plotted markers show the two unity-gain points and the Vin = Vout switching threshold. They are calculated using interpolation of the exported data, not manually chosen from a screenshot.

## 4. Lab: Differential gain and threshold extraction

```text
let gain = deriv(v(out))
let unity = -1 + 0*v(in)
plot gain unity
```

![Original Ngspice derivative plot](screenshots/02_vtc_derivative.webp)

![Annotated derivative with two unity-gain crossings](graphs/annotated_derivative.png)

The low-to-high input sweep first crosses −1 at VIL and then returns above −1 at VIH. The derivative reaches its minimum of approximately −11.5075 V/V near Vin = 0.86 V.

### Ngspice measurements

Run these commands individually at the Ngspice prompt:

```text
meas dc vil FIND v(in) WHEN gain=-1 FALL=1
meas dc vih FIND v(in) WHEN gain=-1 RISE=1
meas dc voh FIND v(out) WHEN gain=-1 FALL=1
meas dc vol FIND v(out) WHEN gain=-1 RISE=1
meas dc vm FIND v(in) WHEN v(out)=v(in)
meas dc gain_min MIN gain
let nml = vil - vol
let nmh = voh - vih
print vil vih vol voh vm nml nmh gain_min
```

## 5. Actual measured results

| Quantity | Value | Unit |
|---|---:|---|
| VIL | 0.7436302 | V |
| VIH | 1.003676 | V |
| VOL | 0.07794470 | V |
| VOH | 1.744244 | V |
| Switching threshold Vm | 0.8809147 | V |
| Minimum differential gain | −11.5075 | V/V |
| **Noise margin low (NML)** | **0.6656855** | **V** |
| **Noise margin high (NMH)** | **0.7405680** | **V** |

Calculations using the exported report:

```text
NML = 0.7436302 - 0.07794470 = 0.6656855 V
NMH = 1.744244 - 1.003676   = 0.7405680 V
Worst-case margin = 0.6656855 V
Difference between margins = 0.0748825 V
```

![Noise margin comparison](graphs/noise_margin_comparison.png)

The 0.9 V reference is VDD/2, an ideal symmetric reference rather than an expected measured margin. NML is the limiting margin, approximately 0.666 V. NMH is approximately 74.9 mV greater than NML. The switching threshold is approximately 19.1 mV below half the supply voltage.

[Original Ngspice measurement report](reports/noise_margin_results.txt) · [Raw DC export](graphs/noise_margin_vtc.dat) · [Verified CSV results](graphs/noise_margin_summary.csv)

The original numerical report is the measurement evidence; a separate terminal measurement screenshot was not supplied. Both original waveform screenshots are included. The CSV also contains independent interpolations of the exported samples, checked against every reported measurement.

## 6. Reproducing the simulation

The original netlist references the workshop PDK using a relative path. Run from the existing workshop design directory, or configure the matching SKY130 model path. The model library is a prerequisite and is not duplicated in this Day 4 package.

```bash
cd ~/CMOS_Workshop/sky130CircuitDesignWorkshop/design
ngspice day4_inv_noisemargin_wp1_wn036.spice
```

If the netlist is not already present in that directory, copy it from this package's netlists directory first. After executing the gain and measurement commands in Section 4, export results to your chosen Day4 folder. For example, using absolute paths on the original Ubuntu setup:

```text
set wr_vecnames
set wr_singlescale
wrdata /home/vidyashree/CMOS_Workshop/Day4/graphs/noise_margin_vtc.dat v(in) v(out) gain unity
print vil vih vol voh vm nml nmh gain_min > /home/vidyashree/CMOS_Workshop/Day4/reports/noise_margin_results.txt
```

Replace the example path if your setup differs. The original simulation uses a 10 mV sweep, so threshold estimates are subject to sampling, derivative calculation and interpolation accuracy. A finer sweep may improve numerical precision.

### Regenerate the annotated graphs

From this Day4 folder, with Python 3, NumPy and Matplotlib installed:

```bash
python3 plot_results.py
```

The plotting script verifies the input sample count and independently interpolates threshold crossings, output levels, Vm and noise margins, checking them against the saved Ngspice measurements. It regenerates the three PNG graphs and summary CSV without requiring a new SPICE run.

## 7. Practical significance

- Positive noise margins provide evidence that the inverter supports distinct valid DC logic levels at the tested TT corner.
- The smaller margin limits the static noise tolerance in a chain of identical inverters.
- PMOS and NMOS sizing affect the VTC and therefore the switching threshold and noise margins.
- Noise margin is a static logic-level property; propagation delay and slew characterize dynamic behavior, and PVT variation can change both.

## Conclusion

The SKY130 CMOS inverter was simulated at 1.8 V and 27 °C. The VTC and its derivative were used to extract the unity-gain input thresholds, output logic levels and switching threshold. The measured low and high noise margins were 0.6657 V and 0.7406 V, respectively, giving a limiting static margin of 0.6657 V at TT. The results show positive DC noise tolerance for the simulated inverter, while further PVT and transient analysis would be needed to assess robustness under other conditions.
