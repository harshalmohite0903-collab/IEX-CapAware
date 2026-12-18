# Pseudocode of the methods and the evaluation

All settings referred to below are in `config/experiment_config.json` and `config/run_info_all_origins.json`.

## 1. Data and inputs (forecast for delivery day D, issued at 12:00 IST on D-1)

```
load hourly DAM file (scripts/download_iex_dam.py --hourly), keep hours from 2022-04-04 00:00
for each series s in {MCP, MCV, PurchaseBid, SellBid}:
    lag24_s, lag168_s                     # same hour on D-1 and D-7
    mean24_s, ratio7d_s = lag24_s / rolling_mean_168(lag24_s)
for the target y additionally:
    lag48, lag72; rolling 24-h mean, max, min, std of lag24
BidRatio_lag24 = PurchaseBid_lag24 / SellBid_lag24
calendar: hour, day of week, month as sin/cos pairs, weekend flag
drop rows whose 168-hour window is incomplete (first usable row 2022-04-11 23:00)
```

## 2. Transformation (fitted on the training rows of every re-fit)

```
for the target and every non-calendar input x:
    m = median(x_train); s = 1.4826 * MAD(x_train); if s == 0: s = 1
    u = asinh((x - m) / s)
    z = (u - mean(u_train)) / sd(u_train); if sd == 0: sd = 1
calendar inputs: standardised only
inverse of a forecast z_hat: clip z_hat to [z_min - 0.25 r, z_max + 0.25 r] (r = z_max - z_min of training),
    then y_hat = m + s * sinh(sd * z_hat + mean)
```

## 3. Proposed method 1: CR-GBM (price)

```
at the start of every month M:
    train = all rows with delivery time < first hour of M
    for window W in {182, 365, 730 days, all}:
        g_W = mean over seeds {0,1,2} of HistGBR(L1 loss, lr 0.03, 31 leaves, 800 trees).fit(last W days of train)
    y_wa = mean over W of inverse(g_W(X_M))                 # window average on the price scale
    c_t = 1 if y_t >= C_t - 1 (C_t = price ceiling in force on the delivery date)
    p = mean over seeds of HistGBClassifier(lr 0.05, 31 leaves, 400 iterations).fit(train, c).predict_proba(X_M)
    forecast = (1 - p) * y_wa + p * C_t  where p >= tau, else y_wa      # tau chosen on validation
evaluation: min(forecast, C_t)                                         # common cap policy
```

## 4. Proposed method 2: GBM-ResNet hybrid (price and volume, separate models)

```
ResNet: Linear(n_in -> 128); 4 blocks of  x + Linear(Dropout(GELU(Linear(LayerNorm(x)))));
        LayerNorm; Linear(128 -> 1) initialised at zero
training: L1 loss, AdamW (lr 1e-3, weight decay 1e-4), about 256 rows per batch
epochs: chosen once by early stopping on the validation period (patience 6, max 60), then fixed for all re-fits
at the start of every month M:
    g = mean over seeds of GBM(all training rows) in z
    r = mean over seeds of ResNet(all training rows) in z
    forecast = inverse(w * g + (1 - w) * r)        # w chosen on validation from {0, 0.05, ..., 1}
control without skip connections: same network with x + f(x) replaced by f(x)
```

## 5. Comparators re-trained on the same monthly schedule

```
GBM rolling:              g from section 4 alone
GBM rolling + classifier: section 3 with the full-data GBM instead of the window average
CatBoost rolling:         MAE loss, 800 trees, 3 seeds, depth and learning rate chosen on validation
                          from {4, 6, 8} x {0.03, 0.1}
LEAR rolling:             24 hourly LASSO models (AIC); inputs: target on D-1, D-2, D-3, D-7, other series on
                          D-1 and D-7, day-of-week dummies; median/MAD + asinh scaling;
                          average of 364- and 728-day calibration windows
Naive:                    value of the same hour on D-1
```

## 6. Evaluation

```
reduction(A vs B) = 100 * (MAE_A - MAE_B) / MAE_A           # positive: proposed B better
interval: moving-block bootstrap of whole days, 7-day blocks, 4,000 replicates, seed 2026,
          blocks drawn within each forecast origin
DM: d_t = |e_A,t| - |e_B,t|; hourly: Newey-West (Bartlett, 23 lags), N(0,1), two-sided;
    daily: daily mean losses, bandwidth 7, t distribution
Holm correction over the four primary comparisons of the test period
fallback (volume): use the naive forecast for day D if its MAE over D-K..D-1 < model MAE; K chosen on O1, O2
```
