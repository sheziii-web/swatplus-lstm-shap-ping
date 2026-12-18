# 5. LSTM post-processor: design

## Inputs (daily, area-weighted over the gauge catchment)
| Group | Variables |
|---|---|
| Meteorology | precipitation, max/min temperature, humidity, solar radiation, wind, PET |
| SWAT+ streamflow | simulated discharge Q_SWAT |
| SWAT+ processes | surface runoff, lateral flow, groundwater flow, percolation, ET, soil water, aquifer recharge, revap, water-table depth |

Features are extracted with `scripts/build_swat_features.py` (area-weighted, following Eq. 1 of Zhou et al., 2026).

## Input schemes
| Scheme | Inputs |
|---|---|
| S0 | Meteorology only (pure data-driven benchmark) |
| S1 | Meteorology + Q_SWAT |
| S2 | Meteorology + Q_SWAT + SWAT+ process variables |
| S3 | Reduced key feature set from systematic feature selection |

## Training set-up
- Chronological split: training, validation (early stopping) and an independent test period.
- Inputs normalised with training-period statistics only.
- Sequence (look-back) length and hyperparameters tuned on the validation period.
- Several random seeds, to report the mean and spread.

## Feature selection
Ablation by feature group and stepwise removal, judged by test-period KGE/NSE, to find the minimal feature set that keeps the accuracy gain.

*Scripts will be added here.*
