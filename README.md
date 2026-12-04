> **WARNING:** This is a teaching calculator. It gives no laser settings and no safety clearance. Laser
> melting uses Class 4 lasers that cause eye and skin injury and fire. Use a laser only under your site's
> laser safety program and a qualified laser safety officer.

# laser-melt-calculator

[![ci](https://github.com/andrew-myers-collab/laser-melt-calculator/actions/workflows/ci.yml/badge.svg)](https://github.com/andrew-myers-collab/laser-melt-calculator/actions/workflows/ci.yml)

## Problem

Students and new process engineers often mix units and definitions when they compare laser melting cases, so
two "energy density" numbers do not mean the same thing. `lasermelt` takes material data and beam data and
prints the thermal diffusivity, thermal time constant, absorbed power, intensity, and energy densities with
one stated set of formulas. It is for education only. It gives no machine settings and no safety clearance.

## Quick start

Python 3.12 or later, standard library only.

```
python -m lasermelt demo
python -m lasermelt calc --material DEMO-STEEL-LIKE --power 200 --speed 800 --spot 80 --absorptivity 0.35 --hatch 100 --layer 30
python -m lasermelt batch samples/cases.csv --format csv
python -m lasermelt materials
python -m unittest discover -s tests -t .
```

Exit codes: 0 = results and no error check; 1 = an error check fired (or a demo mismatch); 2 = usage or file
error. `--spot` is the 1/e^2 beam diameter (D4sigma, ISO 11146-1:2021) in um. `--t0` defaults to 25 C.

## Formulas

Symbols: P power (W), v speed (m/s), d spot diameter (m), w = d/2, A absorptivity, h hatch (m), t layer (m),
rho density, cp specific heat, k conductivity, Tm melt temperature, T0 start temperature, Lf latent heat.
The code works in SI units and converts only at print.

| Rule | Quantity | Formula | Print unit |
|---|---|---|---|
| 1 | Thermal diffusivity | alpha = k / (rho cp) | m^2/s |
| 2 | Interaction time | t_i = d / v | s |
| 3 | Thermal time constant | tau = w^2 / (4 alpha); t_i / tau is also printed | s |
| 4 | Diffusion length | l_d = sqrt(4 alpha t_i) | um |
| 5 | Peclet number | Pe = v w / alpha | - |
| 6 | Absorbed power | P_abs = A P | W |
| 7 | Peak intensity (Gaussian) | I0 = 2 P / (pi w^2) | W/cm^2, MW/cm^2 |
| 7 | Mean intensity inside the 1/e^2 radius | I_mean = (1 - e^-2) P / (pi w^2) | W/cm^2 |
| 8 | Line energy; track fluence | E_L = P / v; E_track = P / (v d) | J/mm; J/mm^2 |
| 9 | Areal energy density (needs hatch) | E_A = P / (v h) | J/mm^2 |
| 10 | Volumetric energy density (needs hatch and layer) | VED = P / (v h t) | J/mm^3 |
| 11 | Melt enthalpy per volume; melt energy ratio | H_m = rho (cp (Tm - T0) + Lf); R_m = A VED / H_m | J/mm^3; - |
| 12 | Normalized enthalpy | NH = A P / (h_s sqrt(pi alpha v w^3)), h_s = rho cp (Tm - T0) | - |

Conventions:
- Pe uses v w / alpha. Other authors use v w / (2 alpha). Compare only within one convention.
- I0 and I_mean use the incident power P, not the absorbed power.
- NH has the form of King et al. (ref. 4), originally from Hann et al. (ref. 5). The tool prints the value
  only and draws no conclusion from it.
- VED and R_m use the incident power in the VED, then multiply by A in R_m.

## Why energy density is a weak predictor

VED folds four inputs (power, speed, hatch, layer) into one number. Different input sets with the same VED
can give different melt behavior, because spot size, heat flow, and absorptivity do not enter VED
(Bertoli et al., ref. 3). Use VED as a bookkeeping label for a case, not as a design target. This tool
prints VED, R_m, and NH side by side so the reader sees that they are different measures.

## Checks

| ID | Level | Meaning |
|---|---|---|
| IN001 | error | Material not in the materials file |
| IN002 | error | P, v, or d <= 0 |
| IN003 | error | A outside (0, 1] |
| IN004 | error | Tm <= T0 |
| IN005 | error | Hatch or layer <= 0 when given |
| IN006 | error | Material row has a value <= 0 or a missing column (`materials` reports it too) |
| IN007 | warning | Only one of hatch and layer given (VED is n/a) |
| IN008 | warning | A > 0.95 or A < 0.02 (outside the usual range for metals; check the source) |
| IN009 | warning | d < 10 um or d > 2000 um, or v > 10000 mm/s (outside the range this README discusses) |
| IN010 | info | T0 >= 0.5 Tm in Celsius (preheat case; constant properties are less valid) |

An error check gives no results for that case and exit code 1. Warnings and info lines do not change the exit
code. Every output format ends with: `Education only. Not machine settings. Not a safety clearance.`
(JSON key `notice`).

## Sample output

`python -m lasermelt demo`:

```
CASE C01  DEMO-STEEL-LIKE  P 200.0 W  v 800.0 mm/s  d 80.0 um  A 0.35
thermal_diffusivity            5.063e-06  m^2/s
interaction_time               0.0001000  s
thermal_time_constant          7.900e-05  s
t_i/tau                            1.266  -
diffusion_length                   45.00  um
peclet_number                      6.320  -
absorbed_power                     70.00  W
peak_intensity                 7.958e+06  W/cm^2
peak_intensity                     7.958  MW/cm^2
mean_intensity                 3.440e+06  W/cm^2
line_energy                       0.2500  J/mm
track_fluence                      3.125  J/mm^2
areal_energy_density               2.500  J/mm^2
volumetric_energy_density          83.33  J/mm^3
melt_enthalpy                      7.683  J/mm^3
melt_energy_ratio                  3.796  -
normalized_enthalpy                13.98  -

C01  DEMO-STEEL-LIKE  VED 83.33 J/mm^3  NH 13.98  expected OK
C02  DEMO-STEEL-LIKE  VED 41.67 J/mm^3  NH 9.883  expected OK
C03  DEMO-AL-LIKE  VED 62.50 J/mm^3  NH 3.949  expected OK
C04  DEMO-AL-LIKE  VED 31.25 J/mm^3  NH 2.792  expected OK
C05  DEMO-TI-LIKE  VED 79.37 J/mm^3  NH 29.22  expected OK
C06  DEMO-TI-LIKE  VED n/a J/mm^3  NH 20.66  expected OK
6 case(s): 6 OK, 0 mismatch

Education only. Not machine settings. Not a safety clearance.
```

## Materials data

The packaged file `lasermelt/data/materials.csv` holds three made-up materials with round values. Each row is
marked "illustrative, not for design". To use your own values, copy the file and pass it with `--materials`.
The columns are `name,density_kg_m3,cp_J_kgK,k_W_mK,t_melt_C,latent_J_kg,note`, and all numbers must be
greater than 0. Put the source of each value (paper, handbook, test report, and the temperature it applies
to) in the `note` column. The tool does not check that a value is physically right.

## Design notes

- Constant properties: the code uses one value of rho, cp, and k. Real properties change with temperature,
  and powder differs from solid.
- Gaussian beam: the spot is the 1/e^2 (D4sigma) diameter. For an ideal Gaussian beam the two are equal.
- Incident and absorbed power: intensity and energy densities use the incident power. Only P_abs, R_m, and NH
  use A. The label of each line says which one applies.
- Sample expected values for C01 are typed constants in `tools/gen_samples.py`. The code does not compute them.
  Run `python tools/gen_samples.py` to write the sample files again.
- Source is the Python standard library only. There is no inverse solve and no process window.

## Human verification status

A person has not yet checked this tool. These checks are open:
- Check rules 3, 4, 5, and 12 against the cited papers. Confirm the h_s definition and the w convention.
- Recalculate C01 by hand or in a spreadsheet. Confirm all 13 values.
- Read the WARNING and this safety text with a laser safety officer or a qualified teacher.
- Confirm the illustrative material values are plainly marked as not for design.

## Limits

No inverse solve, no recommended parameters, no process windows, no melt pool size, no keyhole, porosity, or
quality verdicts, no temperature-dependent properties, no pulsed lasers, no laser safety calculation (MPE,
NOHD, class, eyewear OD), no machine connection, no plots. A result from this tool says nothing about whether
a real part or a real laser setup is acceptable.

## References

1. ISO 11146-1:2021, Lasers and laser-related equipment, test methods for laser beam widths, divergence
   angles and beam propagation ratios, Part 1 (edition 2).
2. IEC 60825-1:2014 (edition 3.0) and ANSI Z136.1-2022. Cited only for the WARNING (Class 4 hazard).
   The tool makes no classification or safety claim.
3. U. Scipioni Bertoli et al., Materials & Design 113 (2017) 331-340.
4. W. E. King et al., J. Mater. Process. Technol. 214(12) (2014).
5. D. B. Hann, J. Iammi, J. Folkes, J. Phys. D 44 (2011) 445401.

## Data and license

All data is synthetic. License: MIT, see `LICENSE`.
