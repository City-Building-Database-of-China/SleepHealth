# SleepHealth: Urban Residential Sleep-Period Thermal Comfort under Climate Change

## Overview

Data and code supporting **Building-mediated indoor heat exposure and sleep discomfort in a warming climate**, submitted to *Nature Cities*.

The analysis code covers two parts of the study. The Beijing workflow processes
EnergyPlus outputs to calculate Standard Effective Temperature (SET), population-weighted
sleep-period discomfort hours and nights, installed cooling capacity and coincident
cooling peaks. The Weibo analysis estimates the spatial association between mean
sleep-period SET and reports of heat-disrupted sleep in Beijing.

The `figure/` directory contains source data and reference panels. This release
provides the main analysis code only. Separate scripts for reproducing individual
figures, tables and sensitivity analyses are outside its scope.

`code/code/1_GIS2IDF.py` documents how prototype footprints were converted into
EnergyPlus input files (Supplementary Section S3). It is provided for reference:
the footprint geometry and non-geometry input workbooks it reads are not
redistributed, so it is not part of the runnable pipeline.

## Repository layout

```text
SleepHealth/
├── README.md
├── LICENSE
├── requirements.txt
├── beijing_buildings_preview.png
├── code/
│   ├── run_all.py                  # Run the three-stage Beijing pipeline
│   ├── weibo_analysis.py           # Primary Beijing Weibo analysis
│   ├── unpack_inputs.py            # Extract the released inputs
│   ├── code/                      # Calculation scripts and configuration
│   │   └── 1_GIS2IDF.py            # Reference script: footprints to EnergyPlus IDF
│   ├── data/
│   │   ├── energyplus_outputs/     # Beijing IndoorEnv, Energy and Capacity ZIPs
│   │   ├── epw/                    # City/scenario weather files
│   │   └── supporting_data/        # Building, population and grid-load tables
│   └── output/                    # Generated results
└── figure/                        # Figures 2–6 and supporting data
```

![Beijing residential building inventory](beijing_buildings_preview.png)

## Installation

Use **Python 3.10 or later**. From the repository root:

```bash
python -m venv .venv
```

Activate the environment:

- macOS/Linux: `source .venv/bin/activate`
- Windows Command Prompt: `.venv\Scripts\activate`
- Windows PowerShell: `.venv\Scripts\Activate.ps1`

Then install dependencies:

```bash
python -m pip install -r requirements.txt
```

The workflow uses pythermalcomfort **3.7.1**. The released simulation outputs were generated with EnergyPlus **23.2.0**; EnergyPlus is not required to run this post-processing workflow.

## Beijing building analysis

From the repository root:

```bash
python code/unpack_inputs.py
python code/run_all.py --check
python code/run_all.py
python code/code/step1n_nights_per_capita.py --strategy S1
```

The last command calculates discomfort nights under S1. A night is counted once when at least one sleep-period hour exceeds the threshold. Partial nights at the beginning and end of the cooling period are included.

The extraction helper unpacks all Beijing scenario ZIPs, including `_partNN.zip` files, and preserves the required directory structure. Do not rename the extracted folders or files.

The default run covers Beijing, with S1 for the 2020 baseline and S1–S5 for the six future scenarios: 2040 and 2060 under SSP1-2.6, SSP2-4.5 and SSP5-8.5. Each input category contains 1,395 files after extraction.

Capacity inputs use one `*-capacity.csv` per prototype, with one row per floor containing cooling capacity, its source and total building area.

| Strategy | Capacity | Cooling operation |
|---|---|---|
| S1 | Fixed | 27 °C on weekday nights and throughout weekends |
| S2 | Fixed | 32 °C during weekday daytime, 27 °C at night and throughout weekends |
| S3 | Fixed | 26 °C on weekday nights and throughout weekends |
| S4 | Fixed | 32 °C during weekday daytime, 26 °C at night and throughout weekends |
| S5 | Autosized | 32 °C during weekday daytime, 26 °C at night and throughout weekends |

Weekday daytime runs from 07:00 to 19:00. S1 and S3 disable cooling during those hours.

## Outputs

Results are written to `code/output/`:

| Path | Contents |
|---|---|
| `thermal_comfort/floor_discomfort_hours.csv` | Prototype-floor discomfort hours |
| `thermal_comfort/per_capita_discomfort_hours.csv` | Population-weighted discomfort hours |
| `thermal_comfort/per_capita_discomfort_nights.csv` | Population-weighted discomfort nights from the separate nights command |
| `thermal_comfort/hourly_set/` | Detailed hourly SET workbooks |
| `pivot_tables/` | Floor-level and per-capita Excel pivots |
| `cooling_system/prototype_cooling_capacity.csv` | Installed capacity and meter checks |
| `cooling_system/city_coincident_cooling_peak.csv` | Coincident nighttime cooling peaks |
| `run_problems/` | Input or processing problems, when present |

Set `EXPORT_EXCEL=0` before running to skip detailed hourly workbooks. The pipeline stops if a stage fails. Generated results do not overwrite the figure source tables.

## Beijing calculation settings

`code/data/epw/` contains hourly weather files for Beijing, Guangzhou and Shenzhen. The 2020 baseline represents a typical meteorological year. The 2040 and 2060 files use monthly climate changes from a CMIP6 ensemble under three SSPs (Supplementary Section S2). Select files by city and scenario using their filenames and folders.

Discomfort is counted over the sleep period, 22:00–07:00 (nine hourly records: 23:00, 24:00 and 01:00–07:00), within the cooling period defined in each city's EnergyPlus model (16 June–15 September in Beijing), with discomfort defined as **SET > 30 °C**. Fixed settings are 0.7 met, 0.8 clo, air velocity 0.1 m/s and a relative-humidity ceiling of 60%. Atmospheric pressure is read from the matching city/scenario EPW. Settings are in `code/code/config/parameters.py`.

Population is matched by residential category, cluster and exact floor count, then divided equally among a building's floors. Per-capita discomfort is total person-hours divided by represented population; the released Beijing inputs represent approximately 71.05% of the joined residential population.

City-level electricity values for Figure 6a are provided in `figure/figure6/a/fig6a_comfort_energy_tradeoff.csv`. Step 3 reports nighttime peaks.
