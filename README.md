# ABC stock analysis

A small Python tool that grades stock items (SKUs) A, B or C by how much they contribute to total sales. Warehouses use ABC analysis to decide which items to keep in the easiest-to-reach pick locations and which to count most often.

## What it does

1. Reads sales data from an Excel file
2. Stops with a clear message if any needed cells are blank
3. Adds up the value of each SKU (quantity x unit cost, or units sold if no cost is given)
4. Sorts SKUs from highest to lowest value and works out the cumulative total
5. Grades each SKU by its cumulative total

| Grade | Running share of total value |
|-------|------------------------------|
| A     | Up to 80%                    |
| B     | Over 80% and up to 95%       |
| C     | Over 95%                     |

## How to run it

You need Python 3. In the project folder, run:

```
pip install -r requirements.txt
python example.py
```

## Example output

Using `sample_sales.xlsx`, which contains made-up data:

```
    SKU  Value  Cumulative % Grade
SKU-001 1350.0          36.9     A
SKU-003  900.0          61.5     A
SKU-002  758.4          82.3     B
SKU-004  250.0          89.1     B
SKU-005  156.6          93.4     B
SKU-006  120.0          96.7     C
SKU-007   55.5          98.2     C
SKU-008   36.0          99.2     C
SKU-009   20.0          99.7     C
SKU-010    9.6         100.0     C

Grade  SKU Count
    A          2
    B          3
    C          5
```

## Use your own data

```python
from sku_grading import grade_skus, grade_summary

abc = grade_skus("my_file.xlsx", sku_col="Item", qty_col="Units", cost_col="Cost")
print(abc)
print(grade_summary(abc))
```

Leave out `cost_col` to grade by units sold instead of value.

## Known limitation: dominating SKUs

This tool is aimed at varied sales data, where no single SKU makes up most of the total.

A SKU's running share includes its own value. If one SKU makes up more than 80% of the total by itself, it is graded B, or C if it makes up more than 95%, even though it is the top seller. For example, sales of 96, 3 and 1 are all graded C.

If your data has a dominating SKU, remove it before using the function and treat it as an A. The remaining SKUs are then graded against each other, which gives a more useful split.

## Other limitations

- Reads only the first sheet of the Excel file
- Expects sales quantities of zero or more, so remove returns (negative quantities) first and treat separately
- The 80% and 95% limits are fixed in the code, to change this, you can specify different ranges on line 54 (in the pd.cut stage)
