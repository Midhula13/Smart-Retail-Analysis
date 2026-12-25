import pandas as pd
import os

REQUIRED_COLUMNS = [
    "Transaction_ID", "Customer_ID", "Customer_Name", "Gender", "Age",
    "Product_ID", "Product_Name", "Category", "Quantity", "Unit_Price",
    "Discount", "Transaction_Date", "Store_ID", "Store_Location", "Payment_Method"
]

def extract(file_path="data/raw/retail_transactions.csv"):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Raw data file not found at: {file_path}")

    df = pd.read_csv(file_path)

    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df = df[REQUIRED_COLUMNS]

    print("=" * 50)
    print("EXTRACT PHASE SUMMARY")
    print("=" * 50)
    print(f"Total Records      : {len(df)}")
    print(f"Columns            : {list(df.columns)}")
    print(f"Data Types         :\n{df.dtypes}")
    print(f"Missing Values     :\n{df.isnull().sum()}")
    print(f"Duplicate Records  : {df.duplicated().sum()}")
    print("=" * 50)

    return df
