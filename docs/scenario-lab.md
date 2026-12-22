# Scenario Lab

Run `make migrate` after updating an existing installation. Open a dataset in the Data Centre and choose **Scenario Lab** under **Decisions**.

## Model a change

1. Check **Cost behaviour** in the Data Centre. Categories start as variable. Mark costs such as rent as fixed when they stay constant as volume changes.
2. Pick the baseline dates and projection horizon. The default uses the full recorded history and scales it to 365 days. The calculation divides recorded totals by the number of calendar days, including both endpoints, and multiplies by the horizon. Gaps can understate the baseline.
3. Enter percentage changes using the sliders or number fields. Enter 5 for a 5% increase and −4 for a 4% reduction. The fixed cost change is an absolute amount for the entire horizon in the dataset currency. **Reset** restores full history, 365 days and zero adjustments.
4. Review the projection and the change from baseline. Price and volume independently multiply revenue. Volume also multiplies variable costs. Category adjustments apply to their own costs. The absolute fixed cost change is added last. Margin changes are expressed in percentage points.

For example, the specification's reference case uses revenue of 240, variable cost of 153 and fixed cost of 68.40. Raising price by 5%, lowering volume by 2% and cutting variable unit costs by 4% gives revenue of 246.96, profit of 34.62 and margin of 14.02%. Profit increases by 16.02. This is a calculation example with user-supplied assumptions.

Cost-only datasets show cost projections and hide price and volume controls. Revenue-only datasets show sales projections. Profit needs both costs and revenue, and margin needs nonzero revenue. These are single-period projections with no estimated price elasticity.

## Read the sensitivity chart

Each row changes one modeled value by ±10% while holding the others constant. A price adjustment of +5% makes the modeled price 105% of baseline. The sensitivity test uses 90% and 110% of that modeled price. Volume also changes variable costs. Fixed cost total includes fixed categories and the absolute adjustment. Read the rows independently because some overlap.

The chart ranks the largest effects on profit, or on cost or revenue when only one is available. Use **Table** to inspect all inputs and exact effects.

## Save and compare

The address bar preserves the baseline dates and horizon. Enter a unique name and select **Save scenario** to retain assumptions and results. Saved columns use their own original baselines. Compare like periods and horizons, and expand **Assumptions** to review the inputs.

**Load** copies the saved inputs into the editor and recalculates with current category settings. The original column stays unchanged. Save under another name to keep the new projection. **Delete** requires confirmation and removes only that scenario.
