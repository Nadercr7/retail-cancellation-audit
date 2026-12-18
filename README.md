# Retail cancellation audit

[Open the report](https://nadercr7.github.io/retail-cancellation-audit/) · [Excel workbook](Audit.xlsx) · [Monthly totals](monthly.csv) · [Market totals](markets.csv)

![Nine days in December](overview.png)

[Case study](https://nadercr7.github.io/work/retail-cancellation-audit/)

## Where would I start a credit review?

January 2011 accounts for £131,364 in cancellations, about 19% of gross sales that month. It was the largest cancellation total among complete months in 2011. December 2011 reached £205,125 in just nine days. I would inspect those entries separately before using that month in a trend.

Of 541,909 transaction lines, 9,288 were priced cancellation lines. Another 2,517 lines need review. The remaining 530,104 were priced sales. Gross sales came to £10,666,684.54 and cancellations to £896,812.49.

## Using the report

Switch between monthly and market totals, or hide the final partial month. The workbook includes both breakdowns, a chart and formulas for net value and cancellation share. Amounts use source precision before display rounding.

A cancellation requires a C-prefixed invoice, a negative quantity and a positive unit price. Sales require positive quantity and price without that prefix. Other lines are outside the value totals. Shipping and service codes are retained. Identical lines may represent separate transactions, so the script retains them.

The denominator is gross sales in the same reporting group. A credit can refer to a sale in a prior period. This measure cannot establish the share of customers who returned purchases or why.

## Reproduce

Install dependencies with `python -m pip install -r requirements.txt`. Run `python audit.py` then `python render.py`. The first run downloads the source archive from UCI. The published outputs contain only aggregates. Open index.html locally with Audit.xlsx alongside it.

Adapted from [Daqing Chen, Online Retail (2015), UCI](https://doi.org/10.24432/C5BW33) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Independent analysis.
