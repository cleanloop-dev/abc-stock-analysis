from abc_analysis import grade_skus, grade_summary

# Grade the made-up sample data by value (quantity x unit cost)
abc = grade_skus("sample_sales.xlsx", cost_col="Unit Cost")

print(abc.round(1).to_string(index=False))
print()
print(grade_summary(abc).to_string(index=False))
