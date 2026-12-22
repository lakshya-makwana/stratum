# Overview and Diagnosis

Open a dataset in the [Data Centre](data-centre.md). Choose **Overview** to explore its history or **Diagnosis** to compare two periods. **Apply** saves the selection in the URL. **Reset** restores the defaults. Dates include both endpoints. Choose **Table** on a chart to inspect the underlying values.

## Overview

Overview starts with the full recorded date range. Select a shorter range to see changes against the immediately preceding period of equal length, when that entire period falls within the dataset. Margin changes use percentage points.

Daily, weekly and monthly trends treat gaps as zero. A gap can also indicate missing records. Check the source before interpreting a drop. Profit requires both cost and revenue records in the dataset. Margin also requires nonzero revenue for the period.

## Diagnosis

The default comparison uses two consecutive periods of equal length ending on the last recorded date. With an odd number of days, the first day is left out. A one-day dataset uses that same day for both periods.

- **Concentration** ranks period B groups by amount and includes the first group that brings the cumulative share to at least 80%. The chart shows up to 20 groups. The table lists all groups.
- **Change** shows each group's total in B minus its total in A. A group absent from one period contributes zero in that period. The profit bridge adds the revenue change and subtracts cost changes. The bars explain the arithmetic. Expand each finding to see the method and limits of the evidence.
- **Project cost control** uses the latest progress snapshot on or before the end of B and all recorded costs and receipts through that date, including those before B. Check the snapshot date because progress may be stale.

Earned value equals budget multiplied by the fraction complete. The cost performance index (CPI) divides earned value by actual cost. Estimated cost at completion (EAC) divides budget by CPI, assuming efficiency stays constant. Variance at completion (VAC) equals budget minus EAC. Projections require a plan, recorded progress and a positive CPI.

An EAC above budget by up to 5% is **At risk**. More than 5% is **Overrun**. Generate a fresh synthetic dataset to try the planted overruns at Site 1 and Site 2. Older synthetic datasets retain their original budgets and may show small rounding differences.
