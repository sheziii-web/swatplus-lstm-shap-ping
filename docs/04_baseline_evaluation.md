# 4. SWAT+ baseline: evaluation protocol

- **Periods:** warm-up, then calibration, then an independent validation period.
- **Gauges:** the main gauge (LSTM target) plus upstream and downstream gauges for spatial consistency.
- **Metrics:** daily and monthly KGE, NSE, logNSE (low flows), Pearson r and PBIAS (`scripts/evaluate_gauges.py`). Ratings follow Moriasi et al. (2007, 2015).
- **Water-balance checks:** precipitation, ET, surface runoff, lateral flow, percolation, aquifer recharge, revap, groundwater flow and water yield, each checked for plausibility against regional literature.
- **Diagnosis of structural errors** by season (dry vs wet), flow regime (peaks, recessions, low flows) and dry vs wet years. These errors are what the LSTM post-processor is designed to correct.
