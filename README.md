# Hillstrom Email Experiment | A/B Testing

This portfolio project analyzes real data from a randomized retail A/B/n experiment with **64,000 customers**. The interactive dashboard compares `No E-Mail`, `Mens E-Mail`, and `Womens E-Mail` across website visits, purchase conversion, and mean spend per customer in the two weeks after the campaign.

**Key result.** In the direct comparison, `Mens E-Mail` generated an estimated **$345 more customer spend per 1,000 customers** than `Womens E-Mail` (95% Welch confidence interval **$33 to $658**).

![Hillstrom Email Experiment dashboard showing Mens vs Womens, three confidence interval charts, and $345 more spend per 1,000 customers](docs/dashboard-mens-vs-womens.png)

## Data source

The data comes from Kevin Hillstrom’s 2008 MineThatData Email Analytics and Data Mining Challenge. The author's publication provides the CSV for the challenge. Its redistribution terms are unclear, so the repository provides a checksum-verified downloader. [Original challenge post](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) · [Data provenance and checksum](data_source.md).

## Run locally

From the repository root with Python 3.12, download the dataset, install the dependencies, and start Streamlit.

```sh
python download_data.py
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The dashboard opens at [localhost:8501](http://localhost:8501) and defaults to **Mens vs Womens**.

## Reproduce the numbers

`analysis.sql` summarizes the CSV in DuckDB. The `?` parameter is bound to `data/hillstrom.csv` by `experiment.py`. Streamlit uses those aggregates to calculate each displayed comparison.

The comparison subtracts the second group from the first. Visit and conversion rates use all assigned customers as the denominator. Their 95% confidence intervals use each group's own proportion and standard error contribution. Spend uses the mean across all assigned customers, including zero spend, with a Welch 95% confidence interval. Effects per 1,000 customers use the full-precision estimates before display rounding.
