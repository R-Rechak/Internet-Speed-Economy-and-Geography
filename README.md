# The Effect of Geographic Location and Economic Situation on Internet Speed

Code and data for our IEEE-format paper on how income and geography relate to internet speed and latency, at two scales: **208 countries** and **132 cities**.

**Authors:** Bello Muhammed Abdumumin, Rachid Ballouz, Saad Benmaalla, Rayane Rechak (Al Akhawayn University, Ifrane, Morocco)

**Supervisor:** Dr. Yousra Chtouki (Al Akhawayn University, Ifrane, Morocco)

- Paper: https://www.overleaf.com/project/6ace3ed3dd2598b455b8e1ef
- City and country dataset (Kaggle): https://www.kaggle.com/datasets/rayanerechak1/internet-speed-economy-geography-dataset

## Main findings

- **Countries:** GDP per capita explains 67% of the variation in log download speed across 208 countries (log-log regression, elasticity ≈ 0.60).
- **Latitude and longitude:** one-degree bands give weak fits, and the curvature of the latitude fit changes sign depending on whether bands are weighted by their number of tests.
- **Cities:** only average income passes the Bonferroni-corrected threshold (Spearman ρ = 0.75). Altitude, population, density and distance from the coast do not.
- **Robustness:** about 95% of the variance in log speed lies between countries. Geographic effects fade once we control for income, cluster by country, or compare cities within the same country. The apparent within-country effects of altitude and population come from a single city, Lhasa.
- **Latency:** income has no relation to city latency (ρ = 0.01); only population density passes the corrected threshold once income is held fixed.

These are associations, not causal effects.

## Repository contents

| File | What it does |
|---|---|
| `OoklaDataAnalysis.ipynb` | Main analysis: tile map, longitude (Fourier) and latitude (quadratic) band fits, city speeds, Spearman and partial Spearman tests, country-clustered regressions, variance decomposition (ICC), within-country test, and the latency analysis. |
| `Internet Speed and GDP Correlation.ipynb` | Country-level log-log regression of mean download speed on GDP per capita (208 countries). |
| `latency_figures.py` | Draws the two latency figures. Run it after the latency cell of `OoklaDataAnalysis.ipynb`. |
| `Cities_Data.csv` | 132 cities: bounding box, altitude, population, area, distance from the coast, national income, average download speed and average latency. |
| `Cities_Data_sources.csv` | Source or note for every city value (792 rows). |
| `internet_speed_gdp_merged.csv` | 208 countries: mean download speed (Cable.co.uk 2024) merged with World Bank GDP per capita. |
| `figures/` | Figures used in the paper. |

The Ookla tile file (`InternetData.parquet`) is **not** included. See *Getting the Ookla data* below.

## Getting the Ookla data

The tile-level data come from Ookla's open dataset, which is free to download. We used the **fixed broadband tiles for Q1 2024**. Download them in Parquet format from the AWS Open Data Registry (no AWS account needed):

```bash
aws s3 cp --no-sign-request \
  s3://ookla-open-data/parquet/performance/type=fixed/year=2024/quarter=1/ . --recursive
```

Rename the file to `InternetData.parquet` and place it next to the notebooks. The tile aggregates start in Q1 2019 and go through the most recently completed quarter (Q1 2026). They will be updated shortly after the conclusion of the quarter.

More details: https://github.com/teamookla/ookla-open-data

## How to run

1. Install the requirements:
   ```bash
   pip install pandas numpy scipy matplotlib pyarrow scikit-learn
   ```
   `global-land-mask` is only needed if you want to recompute distance from the coast.
2. Put `InternetData.parquet` in the same folder as the notebooks.
3. Run `Internet Speed and GDP Correlation.ipynb` for the country-level result.
4. Run `OoklaDataAnalysis.ipynb` from top to bottom. The full tile map cell is slow and memory-hungry; skip it if you only need the statistics. The latency cell reads the parquet file in chunks, so it runs on machines with little free RAM.
5. Run `latency_figures.py` (for example with `%run latency_figures.py` in the notebook) to redraw the latency figures.

## Methods in brief

- **City speed and latency:** test-weighted mean of the Ookla tiles inside each city's bounding box.
- **Band fits:** test-weighted mean per one-degree band, fitted in log space, both unweighted (OLS) and weighted by tests (WLS).
- **City tests:** Spearman rank correlation with a Bonferroni correction (p < 0.01 for five variables, 0.0125 for four), and partial Spearman correlation controlling for income (ranks residualised on income ranks).
- **Country-level checks:** OLS of log speed on log income plus one geographic variable with standard errors clustered by country; one-row-per-country partial Spearman; one-way ANOVA variance decomposition; within-country regression on country-demeaned variables.

## Data sources and citation

- **Speed tiles:** Speedtest® by Ookla® Global Fixed and Mobile Network Performance Maps. Based on analysis by Ookla of Speedtest Intelligence® data for Q1 2024. Provided by Ookla and accessed [DAY MONTH YEAR]. Ookla trademarks used under license and reprinted with permission. https://registry.opendata.aws/speedtest-global-performance
- **Country speeds:** Cable.co.uk, Worldwide Broadband Speed League 2024.
- **GDP per capita:** World Bank, World Development Indicators (NY.GDP.PCAP.CD).
- **City attributes:** see `Cities_Data_sources.csv` for the source of each value.

## License

The Ookla data are licensed under **CC BY-NC-SA 4.0**. Because the city speed and latency columns are derived from them, the datasets in this repository are shared under the same license: you may use and adapt them for non-commercial purposes, with attribution, and must share adaptations under the same terms.
