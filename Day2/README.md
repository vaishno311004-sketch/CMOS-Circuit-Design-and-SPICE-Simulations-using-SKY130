# Day 2 — Velocity Saturation and Basics of CMOS Inverter VTC

[← Workshop home](../README.md) | [Day 1 — NMOS output characteristics](../Day1/README.md)

## Topics covered

- NgspiceSky130 — Day 2: Velocity saturation and basics of CMOS inverter VTC
- NgspiceSky130_D2SK2 — CMOS voltage transfer characteristics (VTC)
- SKYSPICE_D2SK2 — L6 Step 4: Merge PMOS–NMOS load curves and plot VTC

## 1. Objectives

- Study the output (Id–Vds) and transfer (Id–Vgs) characteristics of a short-channel NMOS.
- Understand velocity saturation and compare the Day 2 NMOS with the Day 1 geometries.
- Generate NMOS and PMOS load curves using a common output-voltage axis.
- Construct the inverter VTC from same-input-bias current intersections and verify it against a direct DC inverter simulation.

## 2. Theory: velocity saturation

For an NMOS device, the average lateral electric field increases as the channel becomes shorter at a given drain voltage. At low electric fields, carrier drift velocity is approximately proportional to field (v = μE). At sufficiently high fields, carrier velocity approaches a saturation value. The simple long-channel square-law model then becomes less accurate.

In ideal long-channel saturation, Id is proportional to (Vgs − Vth)². A simplified strong velocity-saturation approximation instead gives a current scaling closer to W Cox vsat (Vgs − Vth). These expressions are qualitative, not exact equations for the SKY130 compact device models. Short-channel effects also include channel-length modulation and drain-induced barrier lowering; a rising Id–Vds saturation slope is not, by itself, proof of velocity saturation.

## 3. Setup

| Parameter | Value |
| --- | --- |
| Operating system | Ubuntu Linux |
| Simulator | Ngspice 45.2 |
| PDK | SkyWater SKY130, 1.8 V MOSFETs |
| Model library | `sky130_fd_pr/models/sky130.lib.spice` |
| Process corner | TT |
| Temperature | 27°C |
| Supply voltage | 1.8 V |

The workshop repository and PDK used on Day 1 were reused. The older 2.5 V models appearing in course reference material were not used in these experiments.

## 4. Lab 1 — Short-channel NMOS Id–Vds

The transistor is connected with drain at the swept voltage source, source and bulk at ground, and gate driven through a 55 Ω resistor.

```spice
XM1 Vdd n1 0 0 sky130_fd_pr__nfet_01v8 w=0.39 l=0.15
R1 n1 in 55
Vdd vdd 0 1.8V
Vin in 0 1.8V
.dc Vdd 0 1.8 0.1 Vin 0 1.8 0.2
```

![Short-channel NMOS SPICE netlist](screenshots/01_short_channel_nmos_netlist.png)

Run from the workshop's design directory:

```bash
ngspice day2_nfet_idvds_L015_W039.spice
```

![Ngspice short-channel simulation log](screenshots/02_short_channel_simulation.png)

Inside Ngspice:

```spice
setplot dc1
plot -vdd#branch
```

The minus sign converts the current entering the voltage source's positive terminal to the current supplied to the NMOS drain.

![Measured simulation: short-channel NMOS output curves](screenshots/03_short_channel_idvds.png)

Vds is swept from 0 to 1.8 V in steps of 0.1 V (19 points); Vin is swept from 0 to 1.8 V in steps of 0.2 V (10 biases). Total: 190 points.

**Maximum simulated drain current: 197.835 µA**, at Vds = Vgs = 1.8 V.

[Netlist](netlists/day2_nfet_idvds_L015_W039.spice) · [Raw data](graphs/nmos_idvds_L015_W039.dat)

### Comparison with Day 1

| Geometry | W (µm) | L (µm) | W/L | Maximum simulated Id (µA) |
| --- | ---: | ---: | ---: | ---: |
| Day 1, Lab 1 | 5 | 2 | 2.5 | 380.728 |
| Day 1, Lab 2 | 0.65 | 0.25 | 2.6 | 241.985 |
| Day 2, Lab 1 | 0.39 | 0.15 | 2.6 | 197.835 |

All three values correspond to Vds = Vgs = 1.8 V at TT, 27°C. The results illustrate that absolute transistor geometry matters even at similar W/L ratios. Because both width and length change, the current differences cannot be attributed exclusively to velocity saturation.

## 5. Lab 2 — NMOS Id–Vgs

The same short-channel device is used with Vds fixed at 1.8 V. The gate bias is swept from 0 to 1.8 V in 0.1 V steps.

```spice
.dc Vin 0 1.8 0.1
```

![NMOS transfer characteristic netlist](screenshots/04_nmos_idvgs_netlist.png)

```bash
ngspice day2_nfet_idvgs_L015_W039.spice
```

```spice
setplot dc1
plot -vdd#branch
```

![NMOS Id–Vgs graph and simulation output showing 19 DC sweep points](screenshots/06_nmos_idvgs_graph.png)

The current is very small at low Vin and increases approximately linearly at higher Vin, consistent with short-channel behavior. Maximum simulated Id: 197.835 µA.

[Netlist](netlists/day2_nfet_idvgs_L015_W039.spice) · [Raw data](graphs/nmos_idvgs_L015_W039.dat)

![Replotted NMOS output and transfer characteristics from the exported data](graphs/nmos_characteristics.png)

## 6. CMOS inverter operation

```text
             VDD (1.8 V)
                  |
                PMOS
             G ---|
                  +------ Vout
             G ---|
                NMOS
                  |
                 GND

Both gates connect to Vin; PMOS bulk to VDD,
NMOS bulk to ground.
```

| Input | PMOS | NMOS | Output |
| --- | --- | --- | --- |
| Low | ON | OFF | High |
| High | OFF | ON | Low |
| Transition | Conducting | Conducting | Between the rails |

The output is determined by the balance between PMOS pull-up and NMOS pull-down current. With no external DC load, Kirchhoff's current law requires Idn = Idp, where both currents are expressed as positive magnitudes flowing in their respective pull-down and pull-up directions.

For the inverter experiments, Wn = 0.36 µm, Wp = 0.84 µm and Ln = Lp = 0.15 µm; Wp/Wn = 2.333. These chosen dimensions are identical for the load-curve and direct inverter simulations.

## 7. Lab 3 — Merge PMOS and NMOS load curves

An ideal source forces Vout to a known voltage, while two zero-volt sensing sources measure the NMOS and PMOS drain currents independently. Both transistors share the input bias. The NMOS drain-to-source voltage is Vout; PMOS source-to-drain voltage is VDD − Vout. Plotting both currents against Vout aligns their horizontal axes.

```spice
Vdd vdd 0 1.8
Vin in 0 0
Vout out 0 0
Vsn out dn 0
Vsp dp out 0
XM1 dn in 0 0 sky130_fd_pr__nfet_01v8 w=0.36 l=0.15
XM2 dp in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15
.dc Vout 0 1.8 0.01 Vin 0 1.8 0.1
```

![Load-curve netlist](screenshots/07_cmos_load_curve_netlist.png)

```bash
ngspice day2_cmos_load_curves.spice
```

```spice
plot idn idp
```

![Original Ngspice merged load curves and simulation output](screenshots/08_merged_nmos_pmos_load_curves.png)

The inner output sweep contains 181 points and the outer input sweep has 19 bias values, yielding 3439 points.

![Merged curves with corresponding input-bias intersections marked](graphs/merged_load_curves.png)

### Step 4 — Extract VTC from load curves

For each fixed Vin, the difference Idn − Idp is evaluated across the output sweep. A sign change brackets the current-balance point. Linear interpolation between the two adjacent samples gives the estimated Vout. Intersections of curves from different input biases are not valid operating points.

![Three examples of same-input-bias current balance](graphs/load_curve_intersections.png)

| Vin (V) | Interpolated Vout (V) | Direct simulation Vout (V) |
| ---: | ---: | ---: |
| 0.0 | 1.800000 | 1.800000 |
| 0.6 | 1.796527 | 1.796553 |
| 0.8 | 1.608885 | 1.608910 |
| 0.9 | 0.634930 | 0.634927 |
| 1.0 | 0.086833 | 0.086763 |
| 1.2 | 0.010259 | 0.010255 |
| 1.8 | 0.000001263 | 0.000001251 |

The full set of 19 reconstructed operating points is in the [intersection table](graphs/load_curve_intersections.csv).

[Netlist](netlists/day2_cmos_load_curves.spice) · [Raw data](graphs/cmos_load_curves.dat)

## 8. Lab 4 — Direct SPICE simulation of the CMOS inverter VTC

The forced output source and current-sensing branches are removed. The two drain terminals are joined directly, so Ngspice solves for the output voltage.

```spice
Vdd vdd 0 1.8
Vin in 0 0
XM1 out in 0 0 sky130_fd_pr__nfet_01v8 w=0.36 l=0.15
XM2 out in vdd vdd sky130_fd_pr__pfet_01v8 w=0.84 l=0.15
.dc Vin 0 1.8 0.001
```

![Direct inverter netlist](screenshots/09_cmos_inverter_vtc_netlist.png)

```bash
ngspice day2_cmos_inverter_vtc.spice
```

```spice
plot v(out) v(in)
```

![Original inverter voltage transfer characteristic and Ngspice log](screenshots/10_cmos_inverter_vtc.png)

The direct sweep produced 1801 data points. At the switching threshold Vm, the red output curve crosses the Vin = Vout reference line.

![Reconstructed VTC points overlaid with the direct inverter sweep](graphs/inverter_vtc_comparison.png)

| Metric | Calculated result |
| --- | ---: |
| Switching threshold Vm | 0.876909 V |
| Output at Vin = 0 | 1.79999999 V |
| Output at Vin = 1.8 V | 1.250958 µV |
| Maximum absolute difference at the 19 reconstructed points | 0.070110 mV |

Vm was estimated by linear interpolation of Vout − Vin through its zero crossing in the 1 mV direct sweep. The precision quoted reflects interpolation of the exported simulation data, not laboratory measurement accuracy. The agreement shows that the load-curve current balance yields the same DC transfer characteristic as the direct circuit simulation.

[Netlist](netlists/day2_cmos_inverter_vtc.spice) · [Raw data](graphs/cmos_inverter_vtc.dat) · [Summary CSV](graphs/simulation_summary.csv)

## 9. Reproduction

The model library is an external dependency. Clone the upstream [SKY130 Circuit Design Workshop](https://github.com/kunalg123/sky130CircuitDesignWorkshop), copy the four supplied netlists into its `design/` directory, and run them from that directory so the relative library path resolves.

For the NMOS sweeps use the following interactive export commands (change the output filename for the Id–Vgs run):

```spice
setplot dc1
set wr_vecnames
set wr_singlescale
let id = -vdd#branch
wrdata nmos_idvds_L015_W039.dat v(vdd) v(n1) id
```

For the load curves:

```spice
setplot dc1
set wr_vecnames
set wr_singlescale
wrdata cmos_load_curves.dat v(in) v(out) idn idp
```

For the inverter:

```spice
setplot dc1
set wr_vecnames
set wr_singlescale
wrdata cmos_inverter_vtc.dat v(in) v(out)
```

To regenerate the included plots, intersection table and summary from the existing raw exports:

```bash
python3 -m pip install numpy matplotlib
python3 Day2/plot_results.py
```

## 10. Conclusion

All four DC simulations completed successfully using the SKY130 TT models at 27°C. The short-channel NMOS showed geometry-dependent Id–Vds and Id–Vgs characteristics. Combining PMOS and NMOS load curves at equal input bias yielded a VTC that closely matched the direct inverter simulation, with a switching threshold near 0.877 V. This verifies the link between device-level current characteristics and inverter-level voltage transfer behavior.

## References and evidence

- [SKY130 Circuit Design Workshop](https://github.com/kunalg123/sky130CircuitDesignWorkshop)
- [Ngspice documentation](https://ngspice.sourceforge.io/docs.html)

The original four SPICE netlists, four raw exports and nine lab screenshots are preserved. Screenshot 05 was not included in the source archive; screenshot 06 contains both the Id–Vgs simulation log and graph. The additional figures and tables were generated from the actual exports, not course reference screenshots.
