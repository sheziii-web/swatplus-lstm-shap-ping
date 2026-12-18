# 2. Observed discharge: quality-control procedure

Source: daily Royal Irrigation Department (RID) station-year files with date, station code, discharge (m³/s), water level and sediment.

## Checks applied
1. **Date reconstruction.** The files mix date formats (d/m/Y, m/d/Y, m/d/yy), even within one file.
   - The records are complete and chronological, so dates are rebuilt from row order.
   - This is verified against the start and end date of each file.
2. **Flat-line detection.** Runs of at least 7 identical consecutive values suggest a stuck gauge or filled values, and are masked.
3. **Zero-flow and outlier screening** for each gauge.
4. **Cross-checks between sources.** Daily records are compared with the agency's monthly summaries, and sources that disagree are not mixed.
5. **Gauge selection.** Each gauge is classified as calibration, evaluation-only or excluded, based on the share of masked days.
