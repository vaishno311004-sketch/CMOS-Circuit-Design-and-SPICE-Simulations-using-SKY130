# Day 1 — Basics of NMOS Drain Current (Id) vs. Drain-to-Source Voltage (Vds)

[← Workshop home](../README.md)

## Topics covered

- **NgspiceSky130_D1SK1 — Introduction to Circuit Design and SPICE Simulations**
- **SKYSPICE_D1SK1 — L1: Why do we need SPICE simulations?**
- **SKYSPICE_D1SK3 — L2: Circuit description in SPICE syntax**
- Practical: NMOS Id–Vds characteristics using the SKY130 1.8 V device model

## 1. Objective

Understand the role of SPICE in CMOS circuit design, explore the SKY130 process model library, describe an NMOS circuit in SPICE syntax and simulate its DC output characteristics for two transistor geometries.

## 2. Why do we need SPICE simulations?

SPICE (Simulation Program with Integrated Circuit Emphasis) is a circuit simulator used to predict electrical behavior before fabricating an integrated circuit. A netlist defines the connections between circuit elements, and device models describe their electrical behavior.

For CMOS design, simulation is used to:

- Verify circuit operation and bias conditions before fabrication.
- Study drain current, voltages, switching behavior, power and delay.
- Compare transistor dimensions and design alternatives.
- Evaluate variations in process, supply voltage and temperature.
- Identify problems before the expensive fabrication stage.

This experiment uses a DC sweep to generate the current–voltage characteristics of an NMOS device. It is not a measurement of fabricated silicon.

## 3. NMOS operating regions

An NMOS has four terminals: drain (D), gate (G), source (S) and bulk (B). With the source and bulk grounded, Vgs is the gate voltage and Vds is the drain voltage. The gate voltage controls the channel conductivity.

In the ideal long-channel approximation, with threshold voltage Vth, oxide capacitance per unit area Cox and electron mobility μn:

| Region | Condition (Vds ≥ 0) | Approximate drain current |
| --- | --- | --- |
| Cutoff | Vgs ≤ Vth | Id ≈ 0 (real devices have subthreshold leakage) |
| Linear / triode | Vgs > Vth and Vds < Vgs − Vth | Id = μn Cox (W/L) [(Vgs − Vth)Vds − Vds²/2] |
| Saturation | Vgs > Vth and Vds ≥ Vgs − Vth | Id = (μn Cox/2)(W/L)(Vgs − Vth)² |

In an actual transistor, current in saturation can still increase with Vds. Geometry-dependent effects, channel-length modulation, velocity saturation and other nonidealities are captured by the compact device model. The ideal equations provide qualitative intuition rather than exact SKY130 predictions.

## 4. Lab setup and PDK exploration

### Environment

| Item | Configuration |
| --- | --- |
| Operating system | Ubuntu Linux |
| Simulator | Ngspice 45.2 |
| Process design kit | SkyWater SKY130 |
| Device | `sky130_fd_pr__nfet_01v8` |
| Model corner | TT (typical NMOS, typical PMOS) |
| Simulation temperature | 27°C (confirmed in Ngspice output) |

### Clone the workshop repository

```bash
ngspice --version
mkdir -p ~/CMOS_Workshop
cd ~/CMOS_Workshop
git clone https://github.com/kunalg123/sky130CircuitDesignWorkshop.git
cd sky130CircuitDesignWorkshop/design
ls
cd sky130_fd_pr/cells/nfet_01v8
ls
```

![Workshop cloning and NMOS device model files](screenshots/01_sky130_nmos_models.png)

*The terminal shows the cloned workshop repository and the NMOS model files, including process corner and mismatch definitions.*

### Examine the SPICE library

```bash
cd ../../models
ls
less sky130.lib.spice
```

![SKY130 model directory](screenshots/02_sky130_model_library.png)

The model directory contains `all.spice`, `parameters/` and `sky130.lib.spice`. The library includes appropriate device model definitions and parameters for the selected corner.

![SKY130 model library and corner sections](screenshots/03_sky130_library_parameters.png)

| Corner | NMOS | PMOS |
| --- | --- | --- |
| TT | Typical | Typical |
| FF | Fast | Fast |
| SS | Slow | Slow |
| FS | Fast | Slow |
| SF | Slow | Fast |

Both simulations use TT. Other corners were inspected, not simulated in this experiment.

## 5. Circuit description in SPICE syntax

### Circuit topology

```text
             vdd (swept Vds)
                    │
                    D
 in ── R1 55 Ω ── G   XM1 (NMOS)
                    S
                    │
                   GND
             B ─── GND

Vdd: voltage source from vdd to GND
Vin: voltage source from in to GND (swept gate bias)
Gate node after R1: n1
```

The NMOS source and bulk are grounded. Its drain is attached to the Vdd source, and its gate is driven by Vin through a 55 Ω resistor. In the DC data, the gate voltage equals the swept Vin to the exported precision.

### Original netlist — L = 2 µm, W = 5 µm

```spice
*Model Description
.param temp=27
.lib "sky130_fd_pr/models/sky130.lib.spice" tt

XM1 Vdd n1 0 0 sky130_fd_pr__nfet_01v8 w=5 l=2
R1 n1 in 55
Vdd vdd 0 1.8V
Vin in 0 1.8V

.op
.dc Vdd 0 1.8 0.1 Vin 0 1.8 0.2

.control
run
display
setplot dc1
.endc
.end
```

![Original NMOS netlist in the terminal](screenshots/04_nmos_spice_netlist.png)

| SPICE syntax | Meaning |
| --- | --- |
| `.param temp=27` | Defines a netlist parameter named temp; actual simulator temperature is independently confirmed by its log. |
| `.lib "..." tt` | Loads the TT section of the SKY130 model library. |
| `XM1 Vdd n1 0 0 ...` | Instantiates the NMOS model subcircuit with drain, gate, source and bulk connections. |
| `w=5 l=2` | Specifies transistor geometry in µm under the PDK's 10⁻⁶ scale (shown in the simulation log). |
| `R1 n1 in 55` | Connects a 55 Ω gate series resistor. |
| `Vdd vdd 0 1.8V` | Defines the drain voltage supply. |
| `Vin in 0 1.8V` | Defines the gate voltage supply. |
| `.op` | Performs DC operating point analysis. |
| `.dc ...` | Performs nested voltage sweeps. |
| `.control ... .endc` | Contains Ngspice control commands. |
| `setplot dc1` | Selects the DC sweep results for plotting. |
| `.end` | Ends the netlist. |

## 6. Lab 1 — NMOS with W = 5 µm, L = 2 µm

From the workshop's `design` directory:

```bash
ngspice day1_nfet_idvds_L2_W5.spice
```

The simulator reports 190 DC sweep rows at 27°C and a separate operating-point result.

![Ngspice simulation output for the first NMOS](screenshots/05_nmos_simulation_output.png)

Inside Ngspice:

```spice
setplot dc1
plot -vdd#branch
```

The voltage source current is defined into the positive source terminal. Its negative corresponds to the current delivered to the drain in this test circuit.

### DC sweep configuration

| Parameter | Start | Stop | Step | Points |
| --- | ---: | ---: | ---: | ---: |
| Vds (drain voltage) | 0 V | 1.8 V | 0.1 V | 19 |
| Vin (gate bias) | 0 V | 1.8 V | 0.2 V | 10 |

Total DC data points = 19 × 10 = **190**.

![Original Id versus Vds graph for W = 5 µm and L = 2 µm](screenshots/06_nmos_idvds_L2_W5.png)

**Result:** The maximum drain current recorded in the data is **380.73 µA** at Vds = Vgs = 1.8 V.

[SPICE netlist](netlists/day1_nfet_idvds_L2_W5.spice) · [Raw sweep data](graphs/nmos_L2_W5.dat)

## 7. Lab 2 — NMOS with W = 0.65 µm, L = 0.25 µm

The original netlist was copied, and only the transistor width and length were changed:

```bash
cp day1_nfet_idvds_L2_W5.spice day1_nfet_idvds_L025_W065.spice
sed -i 's/w=5 l=2/w=0.65 l=0.25/' day1_nfet_idvds_L025_W065.spice
cat day1_nfet_idvds_L025_W065.spice
```

```spice
XM1 Vdd n1 0 0 sky130_fd_pr__nfet_01v8 w=0.65 l=0.25
```

![Modified NMOS netlist](screenshots/07_nmos_modified_netlist.png)

```bash
ngspice day1_nfet_idvds_L025_W065.spice
```

```spice
setplot dc1
plot -vdd#branch
```

![Original Id versus Vds graph for W = 0.65 µm and L = 0.25 µm](screenshots/08_nmos_idvds_L025_W065.png)

**Result:** The maximum drain current recorded in the data is **241.99 µA** at Vds = Vgs = 1.8 V. The simulation also produced 190 DC sweep rows.

[SPICE netlist](netlists/day1_nfet_idvds_L025_W065.spice) · [Raw sweep data](graphs/nmos_L025_W065.dat)

## 8. Results and comparison

The following plots are generated from the actual exported DC data. Both devices are shown on the same current scale; all ten gate voltage sweeps are labeled.

![Replotted NMOS output characteristics across ten Vgs values for both devices](graphs/nmos_output_characteristics.png)

![Comparison of drain current against Vds at Vgs = 1.8 V](graphs/nmos_comparison.png)

| Parameter | Lab 1 | Lab 2 |
| --- | ---: | ---: |
| Width (W) | 5 µm | 0.65 µm |
| Length (L) | 2 µm | 0.25 µm |
| W/L ratio | 2.5 | 2.6 |
| Process corner | TT | TT |
| Temperature | 27°C | 27°C |
| DC sweep points | 190 | 190 |
| Vds at maximum Id | 1.8 V | 1.8 V |
| Vgs at maximum Id | 1.8 V | 1.8 V |
| Maximum simulated Id | **380.73 µA** | **241.99 µA** |

The smaller geometry produced 138.74 µA less drain current at the maximum bias, a **36.44% reduction** relative to Lab 1.

### Observations

1. At low gate voltage, drain current is near zero on the plotted linear scale.
2. For higher gate bias, current initially increases with Vds, representing the linear region.
3. At higher Vds the curves become less steep, indicating saturation. The shorter-channel geometry shows a visibly larger relative increase in saturation current with Vds.
4. Increasing Vgs increases drain current.
5. Despite the similar W/L ratios, the two devices give substantially different currents. Real compact-model behavior depends on absolute geometry and bias, not only on W/L. This comparison changes both W and L, so it cannot isolate a single physical cause.

[Calculated summary (CSV)](graphs/simulation_summary.csv)

## 9. Reproduce the experiment

The netlists use a relative library path. Clone the upstream workshop as shown in Section 4, then copy both saved netlists from this repository into the workshop's `design` directory (replace `/path/to/this/repository` with your local repository path):

```bash
cp /path/to/this/repository/Day1/netlists/*.spice ~/CMOS_Workshop/sky130CircuitDesignWorkshop/design/
cd ~/CMOS_Workshop/sky130CircuitDesignWorkshop/design
ngspice day1_nfet_idvds_L2_W5.spice
```

Run the second netlist the same way. To export results from either interactive Ngspice session, use:

```spice
setplot dc1
set wr_vecnames
set wr_singlescale
let id = -vdd#branch
wrdata nmos_L2_W5.dat v(vdd) v(n1) id
quit
```

For the second run, change the output filename to `nmos_L025_W065.dat`. The four data columns are the sweep scale (V), drain voltage (V), gate voltage (V) and drain current (A).

To regenerate the included post-processing plots from the existing data, run from the repository root:

```bash
python3 -m pip install matplotlib
python3 Day1/plot_results.py
```

No new simulation data are generated by the Python script; it reads the saved Ngspice exports.

## 10. Conclusion

Both NMOS simulations were completed successfully using Ngspice 45.2 with the SKY130 TT model. The lab demonstrated SPICE netlist syntax, DC sweep analysis, Id–Vds characteristics and the influence of transistor geometry on current. The screenshots document the original lab execution, and the exported data provide numerical verification of the results.

## References and credits

- [SKY130 Circuit Design Workshop](https://github.com/kunalg123/sky130CircuitDesignWorkshop) — source of workshop netlist and model library.
- [Ngspice documentation](https://ngspice.sourceforge.io/docs.html) — simulator documentation.
- SkyWater PDK authors — device model library (Apache 2.0 license notice shown in the original library screenshot).

The upstream PDK is not included. Lab screenshots and original exported data are preserved without modification; comparison plots and the CSV summary are derived from those data.
