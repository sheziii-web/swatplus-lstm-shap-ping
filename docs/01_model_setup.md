# 1. Study area and SWAT+ model setup

## Why Chiang Mai – Lamphun
Several options were evaluated:

- Mueang Kamphaeng Phet district;
- a 4-district cluster;
- the whole Upper Ping above Bhumibol dam.

Chiang Mai + Lamphun was chosen because it combines:

- the most dense rain and weather station network in the basin (25 stations);
- several RID discharge gauges with clean daily records;
- dominant irrigated cropland (rice, maize, longan orchards) for Q3;
- a manageable model size for fast iteration.

## Delineation (QSWAT+, QGIS 3.44)
- The DEM was clipped to the two provinces. Outlets were placed at the provincial Ping exit and at 5 gauges.
  - The Ping-exit outlet was moved about 1 km upstream onto the burned-in stream so it would snap.
- Thresholds: channel 50 km², stream 250 km²; the existing stream network was burned in.
- Result: 20,717 km², 45 subbasins, 234 channels / landscape units (LSUs).

| Gauge | SWAT+ channel | Drainage area (km²) |
|---|---|---|
| P.1 (main) | 95 | 6,164 |
| P.67 | 38 | 5,243 |
| P.73 / P.73A | 167 | 14,794 |
| P.14A | 175 | 3,710 |
| P.85 | 179 | 2,039 |
| Ping exit | 214 | 20,716 |

## HRUs
- Thresholds: land use 19 %, soil 20 %, slope 20 %.
- Crop classes (RICE, CORN, AGRR, ORCD, CASS, SUGC) are exempt from the land-use threshold, so Q3 keeps every crop.
- Result: 2,719 HRUs.
- Lesson learned: the "target number of HRUs" option either removed crops or inflated them to 97 % of the area, so explicit thresholds were used instead.

## Weather
- Precipitation, solar radiation and wind come from 25 stations; temperature and humidity from 24, after QC removed stations with faulty records.
- A custom weather generator was built from station statistics.
- Spin-up: 2013–2014 are copies of 2015–2016, skipped with nyskip = 2.

## Software
- QSWAT+ (QGIS 3.44), SWAT+ Editor 3.1.3, SWAT+ rev. 61.0.2.
- SWAT+ Toolbox 3.2.0 for sensitivity analysis and calibration.
