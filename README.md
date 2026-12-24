# Hybrid SWAT+–LSTM streamflow modelling
### Chiang Mai – Lamphun, Upper Ping River Basin, Thailand

Graduate research project · Environmental Science Research Center, Chiang Mai University · *work in progress*

This repository documents the **workflow and code** of a hybrid modelling framework in which a process-based hydrological model (**SWAT+**) is coupled with a deep-learning post-processor (**LSTM**) that corrects simulated streamflow toward observed flow. The study area is the crop-dominated Chiang Mai – Lamphun part of the Ping River basin in northern Thailand.

> **Note:** results, figures and data are not included while the associated manuscript is in preparation. They will be added after publication.

## Research question
**Hybrid accuracy.** How can a high-accuracy data-driven post-processor (LSTM) be built on SWAT+ output to improve daily streamflow simulation?

## Workflow
```
1. Study-area selection and data collection (DEM, land use, soils, 25 weather stations, RID gauges)
2. QSWAT+ delineation, HRU definition, SWAT+ Editor setup, custom weather generator
3. Observed-discharge quality control
4. Sensitivity analysis (Sobol, SWAT+ Toolbox)
5. Iterative calibration: single-site, then multi-site CALSI, with physical-consistency screening
6. Validation and water-balance checks of the SWAT+ baseline
7. Area-weighted SWAT+ process variables for the gauge catchment (LSTM input features)
8. LSTM post-processor: data preparation and training
```

## Progress
- [x] Steps 1–7: SWAT+ model built, calibrated and validated; feature-extraction pipeline in place
- [x] Step 8: LSTM post-processor trained

## Documentation
| Step | Document |
|---|---|
| Model setup | [docs/01_model_setup.md](docs/01_model_setup.md) |
| Observed-data QC | [docs/02_observed_data_qc.md](docs/02_observed_data_qc.md) |
| Sensitivity and calibration | [docs/03_calibration.md](docs/03_calibration.md) |
| Baseline evaluation protocol | [docs/04_baseline_evaluation.md](docs/04_baseline_evaluation.md) |
| LSTM post-processor | [docs/05_lstm_design.md](docs/05_lstm_design.md) |

## Code
| Script | Purpose |
|---|---|
| `scripts/build_swat_features.py` | Builds area-weighted daily SWAT+ features (surface runoff, lateral flow, groundwater flow, percolation, ET, PET, soil water, aquifer recharge) for any gauge catchment, from SWAT+ output and connectivity files |
| `scripts/evaluate_gauges.py` | Computes daily and monthly KGE, NSE, logNSE, r and PBIAS for several gauges and periods |
| `scripts/screen_multisite_calsi.py` | Recomputes per-site KGE for a SWAT+ Toolbox multi-site CALSI run and flags physically inconsistent (corrupted) rows |
| `scripts/set_toolbox_final_parameters.py` | Writes a parameter set, run period and print settings into a SWAT+ Toolbox project file |
| `scripts/lstm_common.py` | LSTM post-processor (PyTorch): sequence building, training-period scaling, chronological split, training with early stopping on validation NSE, and evaluation metrics |
| `scripts/tune.py` | Tunes the look-back length (15, 30, 60 days) and target transform on the validation period |

## Tools
SWAT+ · QSWAT+ / QGIS · SWAT+ Editor · SWAT+ Toolbox · Python (pandas, NumPy, Matplotlib, PyTorch)

## Author
**Muhammad Shahrukh Ansari**, Graduate Researcher, Environmental Science Research Center, Chiang Mai University, Thailand

## Related work
Zhou et al. (2026). Hybrid SWAT–LSTM streamflow simulation with SHAP-based interpretability. *Journal of Hydrology: Regional Studies*, 64, 103254.

## License
Code: MIT (see `LICENSE`). No data or results are included in this repository.
