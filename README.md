# Indirectly heated charcoal-fired cocoa dryer for off-grid rural areas

A cabinet dryer for cocoa beans in which burning charcoal heats the drying air through a three-tube air-to-air heat exchanger, so the beans never meet the smoke, and three 24 V DC fans force the air through five stainless-steel trays. It is sized for a 100 kg batch and built from locally available steel. The work covers the design calculations, SolidWorks design, ANSYS Fluent simulation, fabrication of a full-scale prototype, and a preliminary no-load thermal trial.

This began as my Master of Engineering thesis in Electromechanical Engineering at the Institut Universitaire de la Côte (IUC), Douala (2024–2025, supervisor Dr. Jean Blaise Teguia). It was presented at JERSIC 2025, where it received a Regional Innovation Award. A journal article with Dr. Brice Arthur Azangue and Dr. Jean Blaise Teguia is under review. The numbers below follow the article, which revises the thesis calculations.

<p align="center">
  <img src="images/cad/dryer_isometric.jpg" width="38%">
  <img src="images/fabrication/final_assembly.jpg" width="27%">
</p>

## The problem

Fermented cocoa beans hold 55–60 % water and must be dried below 8 % for safe storage and trade (ISO 2451:2017). Smallholders in Cameroon mostly dry in the sun, which takes one to several weeks and stops when it rains, or in firewood ovens, where smoke carries polycyclic aromatic hydrocarbons (PAHs) into the beans. Solar dryers avoid smoke but depend on irradiance. The aim here was a compact dryer that burns charcoal, keeps the flue gas away from the beans, and can be built and repaired in a local workshop.

## How it works

| Part | Design |
|---|---|
| Cabinet | 1200 × 1400 × 500 mm, on four wheels, one operator |
| Combustion compartment | 450 mm section, galvanised steel, charcoal in a perforated basket |
| Heat exchanger | three stainless-steel tubes, D = 0.10 m, over the fuel bed; ambient air flows inside, flue gas outside |
| Drying chamber | 750 mm section, five perforated stainless-steel trays, inlet air target 50 °C |
| Walls | stainless liner / 40 mm glass wool / painted mild-steel shell |
| Ventilation | three 24 V, 4.8 W brushless fans at the exhaust; 24 Wp PV module specified |

<p align="center">
  <img src="images/cad/dryer_front_section.jpg" width="40%">
  <img src="images/cad/combustion_unit_2.jpg" width="40%">
</p>

## Design calculations

[`analysis/dryer_design.py`](analysis/dryer_design.py) reproduces every analytical estimate of the article: mass and energy balances, psychrometric airflow, Ergun bed losses, the fan–system operating point, combustion and natural draft, ε–NTU exchanger rating with the Gnielinski correlation, rail stress and PV sizing. These are sizing results for the design point, not measured performance.

| Quantity | Estimate |
|---|---|
| Water to remove, 60 % → 7 % w.b. | 57.0 kg (1.19 kg/h over 48 h) |
| Air needed (50 °C in, 70 % RH out) | 0.059 kg/s, about 200 m³/h |
| Heat delivered to the air | 1.24 kW, 214 MJ per batch |
| Charcoal per batch, exchanger efficiency 0.6–0.4 | 12–19 kg |
| Fan operating point: empty / parallel trays / trays in series | 183 / 184 / 109 m³/h |
| Air leaving the present exchanger (0.40 m tubes) | 36–40 °C |
| Tube length needed for 50 °C | 0.8–1.4 m |
| Fan running time from the 24 Wp module | 5.6 h/day |

Two findings drive the next design iteration. The exchanger surface, not the fire, limits the air temperature: with an in-tube coefficient of only about 10 W/(m²·K), the present tubes cannot reach 50 °C even if the whole wall sat at the 190 °C CFD maximum. And the small fans lose 45 % of their flow if the air has to cross all five bean beds in series, so the trays should be fed in parallel from a plenum.

```
pip install numpy scipy matplotlib
python analysis/dryer_design.py
```

## CFD (ANSYS Fluent)

Pressure-based solver with gravity, realizable k–ε turbulence, radiation and conjugate solid regions. The chamber air lies mostly between 45 and 65 °C while the exchanger tubes reach about 190 °C. The upper chamber (60–65 °C) runs about 10 K warmer than the lower part (45–55 °C), a buoyancy-driven stratification that would make the top trays dry faster. Because the Boussinesq approximation is stretched over this temperature range, the fields are treated as qualitative.

<p align="center">
  <img src="images/cfd/chamber_temperature_27-65C.jpg" width="40%">
  <img src="images/cfd/mid_plane_slice_40-69C.jpg" width="40%">
</p>

## Prototype

Built at the IUC FabLab: cutting, folding, GMAW/TIG welding, galvanised combustion compartment, insulated stainless chamber, removable perforated trays and gasketed doors.

<p align="center">
  <img src="images/fabrication/frame_welding.jpg" width="20%">
  <img src="images/fabrication/combustion_chamber_assembly.jpg" width="24%">
  <img src="images/fabrication/trays_installed.jpg" width="24%">
  <img src="images/fabrication/chamber_finishing.jpg" width="24%">
</p>

## Preliminary no-load trial

One temperature point in the chamber, read every 30 min, with charcoal added at 60, 150 and 240 min. The chamber went from 29 °C to 40 °C in 30 minutes (21.9 K/h). Between 30 and 210 min it averaged 41.4 °C, with a standard deviation of 2.3 °C. Readings after 210 min are excluded because the field log and the plotted record disagree there; all twelve readings are in [`data/no_load_trial.csv`](data/no_load_trial.csv).

<p align="center"><img src="images/no_load_trial.png" width="75%"></p>

This shows the prototype can hold the chamber above ambient. It does not yet show drying performance. Charcoal mass, airflow, inlet temperature and humidity were not measured in this run.

## Next steps

- Repeated 8 h no-load runs with thermocouples before and after each tray, inlet/outlet humidity, an anemometer, pressure taps, weighed charcoal and a cool-down test.
- Measured fan curve and per-tray flow, plus a smoke and CO leak test of the exchanger.
- Exchanger tubes extended toward 0.8–1.4 m with an inlet plenum, then re-run in CFD with an ideal-gas density law and porous bean beds.
- Loaded trials at 25, 50 and 100 kg against a sun-dried control: moisture per tray versus time, specific energy consumption, pH, acidity, cut test and smoky odour.

## Repository contents

```
analysis/
  dryer_design.py          design calculations of the article
  plot_no_load_trial.py    trial statistics and figure
data/no_load_trial.csv     complete raw log of the no-load trial
docs/                      Master's thesis (PDF, 2025)
images/
  cad/  cfd/  fabrication/  design_analysis/
```

The thesis is the original 2025 document. Some of its calculations were later corrected in the article: the water load uses the dry-matter balance (57 kg instead of 48 kg), and the thesis statements on drying time and thermal efficiency are not supported by a loaded trial.

## Author

Manuel Songfack Dongmo, now in the Erasmus Mundus E-PiCo+ master (Electric Vehicle Propulsion and Control), École Centrale de Nantes.
