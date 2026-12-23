# CMOS Circuit Design and SPICE Simulations using SKY130

Practical workshop documentation on CMOS circuit design using the SkyWater 130 nm PDK and Ngspice. Each day contains the theory, simulation procedure, circuit netlists, lab evidence and analysis of simulation results.

## Workshop log

| Day | Topic | Documentation |
| --- | --- | --- |
| 1 | Basics of NMOS drain current (Id) vs. drain-to-source voltage (Vds) | [Day 1 — Completed](Day1/README.md) |
| 2 | Velocity saturation and CMOS inverter VTC | [Day 2 — Completed](Day2/README.md) |
| 3 | CMOS switching threshold and dynamic simulations | [Day 3 — Completed](Day3/README.md) |
| 4 | CMOS noise margin robustness evaluation | [Day 4 — Completed](Day4/README.md) |
| 5 | CMOS power supply and device variation | [Day 5 — Completed](Day5/README.md) |
## Tools

- Ubuntu Linux
- Ngspice 45.2
- SKY130 device models
- Python and Matplotlib (post-processing exported simulation data)

## Day 1 at a glance

Two NMOS geometries were characterized using nested DC sweeps at the TT process corner and 27°C. Each simulation produced 190 DC sweep points. The maximum simulated drain currents were 380.73 µA and 241.99 µA.

![Comparison of NMOS drain-current characteristics at Vgs = 1.8 V](Day1/graphs/nmos_comparison.png)

## Repository layout

```text
.
├── README.md
└── Day1/
    ├── README.md
    ├── screenshots/   # Original lab screenshots
    ├── netlists/      # Two SPICE circuit descriptions
    ├── graphs/        # Original DC data, figures and summary CSV
    └── plot_results.py
```

## Acknowledgements

The lab netlists and SKY130 models are based on the [SKY130 Circuit Design Workshop repository](https://github.com/kunalg123/sky130CircuitDesignWorkshop). The PDK library is an external dependency; it is not bundled here. See the upstream repository and model files for their licensing terms.
