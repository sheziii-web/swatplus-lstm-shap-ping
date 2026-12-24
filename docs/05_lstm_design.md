# 5. LSTM post-processor

## Inputs (daily, area-weighted over the gauge catchment)
| Group | Variables |
|---|---|
| Meteorology | precipitation, max/min temperature, humidity, solar radiation, wind, PET |
| SWAT+ streamflow | simulated discharge Q_SWAT |
| SWAT+ processes | surface runoff, lateral flow, groundwater flow, percolation, ET, soil water, aquifer recharge, revap, water-table depth |

Features are extracted with `scripts/build_swat_features.py` (area-weighted, following Eq. 1 of Zhou et al., 2026).

## Training set-up
- Chronological split: training, validation (early stopping) and an independent test period.
- Inputs normalised with training-period statistics only.
- Sequence (look-back) length and hyperparameters tuned on the validation period.
- Several random seeds, to report the mean and spread.
- Implemented in PyTorch: `scripts/lstm_common.py` (model and training) and `scripts/tune.py` (look-back tuning).
