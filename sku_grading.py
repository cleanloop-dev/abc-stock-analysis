import pandas as pd

def grade_skus(filePath, sku_col="SKU", qty_col="Qty Sold", cost_col=None):
    """Grade each SKU A, B or C by its share of total value (quantity x unit cost).

    filePath: path to an Excel file.
    sku_col, qty_col: names of the SKU and quantity columns in that file.
    cost_col: name of the unit cost column. If not given, a cost of 1 is
        used, so SKUs are graded by units sold.
    Returns a table of SKU, Value, Cumulative % and Grade, highest value first.
    """
    # Load the first sheet of the Excel file into a table
    rawtable = pd.read_excel(filePath)

    # Copy the columns we need into a new table with fixed names, so the rest
    # of the function works whatever the columns are called in your file
    salestable = pd.DataFrame({
        "SKU": rawtable[sku_col],
        "Qty Sold": rawtable[qty_col],
    })

    # If no cost column was given, use a cost of 1 so Value equals units sold
    if cost_col is None:
        salestable["Unit Cost"] = 1
    else:
        salestable["Unit Cost"] = rawtable[cost_col]

    #flags blank cells-----------------------------------------------------
    blanks = salestable.isna().sum()
    if blanks.sum() > 0:
        raise ValueError(f"Blank cells found, fix these first:\n{blanks}")
    #----------------------------------------------------------------------
    
    # Work out the value of each row (each sale)
    salestable["Value"] = salestable["Qty Sold"] * salestable["Unit Cost"]

    # A SKU can appear on many rows, so add them up to get one total per SKU,
    # then sort so the most valuable SKUs are at the top
    groupedsalestable: pd.DataFrame = salestable.groupby(["SKU"],as_index=False)["Value"].sum()
    groupedsalestable = groupedsalestable.sort_values("Value",ascending=False)

    # Keep a running total down the table, then turn it into a % of the
    # overall total. For example, 75 means this SKU and all those above it
    # make up 75% of the total value
    groupedsalestable["Cumulative Value"] = groupedsalestable["Value"].cumsum()
    totalsales = groupedsalestable["Value"].sum()
    groupedsalestable["Cumulative %"] = (groupedsalestable["Cumulative Value"] / totalsales) * 100

    # Give each SKU a grade based on its cumulative %:
    # A = up to 80%, B = over 80% and up to 95%, C = over 95%
    # float("inf") means "no upper limit", so everything over 95% is a C
    groupedsalestable["Grade"] = pd.cut(
        groupedsalestable["Cumulative %"],
        bins=[0, 80, 95, float("inf")],
        labels=["A", "B", "C"]
    )

    # Keep only the columns needed in the final table
    abc: pd.DataFrame = groupedsalestable[["SKU", "Value", "Cumulative %", "Grade"]]
    return abc

def grade_summary(abc):
    """Count the SKUs in each grade.

    Takes the table returned by grade_SKUs.
    Returns a table of Grade and SKU Count.
    """
    # Count the SKUs in each grade. observed=True leaves out any grade that
    # has no SKUs
    summary = abc.groupby("Grade", as_index=False, observed=True)["SKU"].count()

    # The counts are in a column called "SKU", so give it a clearer name
    return summary.rename(columns={"SKU": "SKU Count"})