# Forecast and Anomalies

Open a dataset in the Data Centre and select **Forecast** or **Anomalies**. The URL keeps the selected target and horizon or detector and page. Each workspace can only open its own datasets.

## Reading a forecast

Choose total cost, total revenue or an individual category. The default horizon is 14 days. The target needs at least 56 days between its first and last records. Missing dates inside that span count as zero, which can distort results when records are incomplete. The forecast starts after the target's last observation, even when another series continues later.

Weekly totals use complete seven-day blocks ending on the last observed date. For histories shorter than 120 days, the app allows weekly totals only when the first 28 days are constant or at least half have zero activity. This is a practical test for unstable daily validation. Daily remains the default. The chart shows up to 56 recent days or 16 recent weeks. Select **Table** for exact values.

Each model trains on at least four weeks, then predicts one complete horizon. Training expands by one horizon between tests. Up to eight windows are scored. Calendar regression uses trend and weekday. Gradient boosting uses lagged totals and calendar features, feeding earlier predictions into later steps. The seasonal baseline requires two full cycles in every training window, using seven days or 52 weeks per cycle.

The lowest mean absolute error (MAE) wins only if scaled error (MASE) also improves on repeating the last value. A tie with the baseline or an undefined training scale keeps the baseline. MAPE is omitted when a validation actual is zero. Expand the validation windows to inspect the training and test dates.

The shaded interval adds the 10th and 90th percentiles of validation residuals to each prediction. Five or more windows allow separate percentiles for each step. Otherwise the model pools residuals. These are historical estimates with no guaranteed coverage. Negative bounds can occur even for positive amounts.

## Reviewing flags

Groups need at least 14 records with the same entity and category. A robust z-score of at least 3.5 in absolute value flags unusual amounts. Zero median absolute deviation leaves that score undefined. Isolation forest considers eligible records together using amount, weekday, robust score and available quantity and unit price features. Missing features use the median, or zero for an entirely missing column. Its contamination setting is 2%.

The list merges records flagged by either detector, ranked by the higher firing detector percentile. Expand a record to see values and scores. Review flags against the original records before acting. An unusual transaction can be legitimate.

## Reproduce the benchmarks

After installing dependencies, run these commands from the repository root.

```sh
cd apps/api
.venv/bin/python -m scripts.benchmark_forecast
.venv/bin/python -m scripts.benchmark_anomalies
```

The [forecast results](results/forecast.csv) compare two separate series across eight 14-day windows. The public series sums daily unit sales from the first 100 item-store rows of `sales_train_validation.csv` in the [Nixtla M5 archive](https://github.com/Nixtla/m5-forecasts). This is one aggregate sample. The results describe validation on that sample and do not represent the full M5 competition. The second series sums synthetic site costs in INR with seed 42. The archive stays in the ignored data directory.

The [anomaly results](results/anomalies.csv) measure precision and recall against unique injected record references in the generated `.data/benchmark/ground_truth.csv`. The benchmark scores all flags before pagination. The detectors never receive the answer file. These scores apply only to simulated injections.
