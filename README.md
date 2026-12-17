# Design and evaluation of a cocoa dryer for rural post-harvest applications

A charcoal/wood-fired cabinet dryer for cocoa beans, with indirect heating and solar-powered fans, designed for smallholder farmers in off-grid areas of Cameroon. The project covers the whole engineering chain: functional analysis, thermal sizing, SolidWorks design, ANSYS Fluent simulation, fabrication of a full-scale prototype from locally available steel, and a first thermal test.

Master of Engineering thesis in Electromechanical Engineering, Institut Universitaire de la Côte (IUC), Douala, 2024–2025. Supervisor: Dr. Jean Blaise Teguia. Presented at JERSIC 2025, where it received a Regional Innovation Award. A journal article based on this work is under review.

<p align="center">
  <img src="images/cad/dryer_isometric.jpg" width="38%">
  <img src="images/fabrication/final_assembly.jpg" width="27%">
</p>

## The problem

Fermented cocoa beans have to go from about 55–60 % moisture down to 7.5 % or less (ISO 2451) before they can be stored and exported. Most small producers still dry on mats in the sun, which takes 7 to 22 days, depends on the weather, and invites mould and ochratoxin A. Solar and electric dryers solve part of this but need PV infrastructure or grid power that many villages don't have. The goal here was a dryer that runs on charcoal or wood, keeps smoke away from the beans, and can be built and repaired in a local workshop.

## Design

| Item | Choice |
|---|---|
| Capacity | 100 kg of wet beans per batch, 5 stainless-steel perforated trays (600 × 750 mm) |
| Overall size | 1200 × 1400 × 500 mm (L × H × W), on four wheels |
| Combustion chamber | 450 mm wide section, galvanised steel, separated from the food chamber; hot gas passes through a tube heat exchanger (tube wall up to about 190 °C) |
| Drying chamber | 750 mm wide section, target air temperature 40–60 °C |
| Walls | stainless steel inner liner / 40 mm glass wool (λ ≈ 0.04 W/m·K) / painted mild steel shell |
| Airflow | three 24 V DC fans driven by a 24 W solar panel, plus chimney draft |
| Monitoring | thermo-hygrometer in the chamber |

The requirements were derived with a horn-beast diagram, an octopus diagram (11 constraint functions: food safety, operator safety, cost, corrosion, maintainability...) and a FAST diagram. They are in [`images/design_analysis`](images/design_analysis).

<p align="center">
  <img src="images/cad/dryer_front_section.jpg" width="40%">
  <img src="images/cad/combustion_unit_2.jpg" width="40%">
</p>

## Thermal sizing

[`analysis/energy_balance.py`](analysis/energy_balance.py) reproduces the analytical sizing of the thesis for one batch (55 % → 7 % moisture, chamber at 60 °C, 30 °C ambient, 48 h):

| Quantity | Value |
|---|---|
| Water to remove | 48 kg |
| Evaporation energy | 108.3 MJ |
| Sensible heat of the beans | 5.1 MJ |
| Conduction loss through the walls | 27.6 MJ |
| Total heat demand | 141 MJ |
| Charcoal per batch (30 MJ/kg, 35 % overall efficiency assumed) | 13.4 kg |

```
python analysis/energy_balance.py
```

## CFD simulation (ANSYS Fluent)

Pressure-based solver with gravity, Boussinesq buoyancy, realizable k–ε turbulence and coupled wall heat transfer. The chamber air stays in the 40–65 °C band while the heat-exchanger tube reaches about 190 °C, which confirms that the indirect heating keeps the beans away from the hot surfaces. The simulation also shows vertical stratification (top of the chamber hotter than the bottom) and corner dead zones, which point to baffles or a mixing plenum as the next design change.

<p align="center">
  <img src="images/cfd/chamber_temperature_27-65C.jpg" width="40%">
  <img src="images/cfd/mid_plane_slice_40-69C.jpg" width="40%">
</p>

## Prototype

Built at the IUC FabLab: cutting, bending, MIG/TIG welding of the frame, galvanised combustion chamber with grate and ash door, insulated stainless chamber, removable perforated trays, gasketed doors.

<p align="center">
  <img src="images/fabrication/frame_welding.jpg" width="20%">
  <img src="images/fabrication/combustion_chamber_assembly.jpg" width="24%">
  <img src="images/fabrication/trays_installed.jpg" width="24%">
  <img src="images/fabrication/chamber_finishing.jpg" width="24%">
</p>

## First test

A six-hour run without beans, with the chamber temperature logged every 30 minutes and charcoal added three times. The chamber went from 29 °C to 40 °C in the first 30 minutes and peaked at 45 °C after 90 minutes. Between recharges the temperature drifted back toward ambient, so a steady 45–55 °C will need either more regular firing or a simple damper control.

## Status and next steps

- Drying trials with 100 kg of fermented beans: moisture curve, fuel use, and quality checks (cut test, pH, free fatty acids, OTA) against open-sun drying.
- Baffles or a diffuser to reduce stratification, and thicker insulation to slow heat loss between recharges.
- A thermocouple-driven air damper with a small microcontroller, to hold the chamber temperature without constant operator attention.

## Repository contents

```
docs/            full thesis (PDF)
analysis/        energy balance and drying-time calculation (Python)
images/
  cad/             SolidWorks models of the dryer and combustion unit
  cfd/             ANSYS Fluent temperature fields
  fabrication/     photos of the prototype build
  design_analysis/ functional analysis and methodology diagrams
```

## Author

Manuel Songfack Dongmo, now in the Erasmus Mundus E-PiCo+ master (Electric Vehicle Propulsion and Control).
