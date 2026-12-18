# 3. Sensitivity analysis and calibration procedure (SWAT+ Toolbox)

## Sensitivity analysis
- Sobol variance-based sensitivity, with KGE at the main gauge as the objective.
- Candidate parameters:
  - surface runoff: cn2;
  - soil: awc, esco, perco;
  - groundwater: alpha, flo_min, revap_co, deep_seep, bf_max;
  - channel: chk, chn;
  - routing: surlag, lat_ttime.

## Calibration strategy
1. **Single-site CALSI** at the main gauge, used to find the sensitive ranges.
2. **Physical-plausibility screening** of every candidate set: basin water balance (ET/P, ET/PET, soil-water storage, percolation and groundwater partitioning).
3. **Multi-gauge consistency check.** Simulated mean flow must increase downstream through nested gauges.
4. **Multi-site CALSI** at three gauges, with a weighted KGE objective and constrained channel transmission losses.
5. **Screening of the multi-site output** (`scripts/screen_multisite_calsi.py`) before choosing the final set.

## Practical notes for SWAT+ Toolbox users
1. **"Relative" is an additive change, not a percentage.**
   - The Toolbox writes "Relative" as `abschg` in `calibration.cal`.
   - Wide relative ranges for awc can therefore clip soil water capacity to its minimum.
   - Use small additive ranges for soil parameters.
2. **Check every gauge, not only the calibration gauge.**
   - A high channel hydraulic conductivity (chk) can improve the fit at one gauge while removing most of the flow downstream.
3. **Screen multi-site results.**
   - With parallel processes, rows of the per-gauge simulation files can be empty or mismatched between files.
   - Check nested-gauge consistency before trusting the "best" run.
