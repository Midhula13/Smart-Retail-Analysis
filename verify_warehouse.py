import os
import pandas as pd

def verify_warehouse():
    print("=" * 60)
    print("       DATA WAREHOUSE VERIFICATION (CSV MODE)")
    print("=" * 60 + "\n")

    warehouse_dir = "data/warehouse"
    tables = ["Dim_Customer", "Dim_Product", "Dim_Date", "Dim_Store", "Fact_Sales", "Customer_RFM", "Customer_Cluster"]

    for table in tables:
        path = os.path.join(warehouse_dir, f"{table}.csv")
        if os.path.exists(path):
            df = pd.read_csv(path)
            print(f"  {table:20s} : {len(df):6d} rows")
        else:
            print(f"  {table:20s} : {'MISSING':>6s}")

    print("\n" + "-" * 60)
    print("STAR SCHEMA VALIDATION")
    print("-" * 60)

    fact_path = os.path.join(warehouse_dir, "Fact_Sales.csv")
    if os.path.exists(fact_path):
        fact = pd.read_csv(fact_path)
        print(f"  Fact rows: {len(fact)}")
        print(f"  Unique customers in fact: {fact['Customer_Key'].nunique()}")
        print(f"  Unique products in fact: {fact['Product_Key'].nunique()}")
        print(f"  Unique dates in fact: {fact['Date_Key'].nunique()}")
        print(f"  Unique stores in fact: {fact['Store_Key'].nunique()}")

    print("\n" + "-" * 60)
    print("SAMPLE DATA PREVIEW")
    print("-" * 60)
    if os.path.exists(fact_path):
        fact = pd.read_csv(fact_path)
        print("  Columns:", list(fact.columns))
        print("  Sample rows:")
        print(fact.head(3).to_string(index=False))

    print("\n" + "=" * 60)
    print("       VERIFICATION COMPLETE")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    verify_warehouse()
