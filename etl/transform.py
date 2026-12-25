import pandas as pd
import numpy as np
from datetime import datetime

def transform(df):
    df = df.copy()

    print("=" * 50)
    print("TRANSFORM PHASE")
    print("=" * 50)

    initial_count = len(df)
    df = df.drop_duplicates()
    print(f"Duplicates Removed : {initial_count - len(df)}")

    df["Quantity"] = pd.to_numeric(df["Quantity"], errors="coerce")
    df["Unit_Price"] = pd.to_numeric(df["Unit_Price"], errors="coerce")
    df["Discount"] = pd.to_numeric(df["Discount"], errors="coerce")
    df["Age"] = pd.to_numeric(df["Age"], errors="coerce")

    df = df.dropna(subset=["Transaction_ID", "Customer_ID", "Product_ID", "Transaction_Date"])
    df = df[df["Quantity"] > 0]
    df = df[df["Unit_Price"] > 0]
    df = df[(df["Discount"] >= 0) & (df["Discount"] <= 100)]
    df = df.dropna(subset=["Gender", "Age", "Product_Name", "Category", "Store_Location"])

    df["Transaction_Date"] = pd.to_datetime(df["Transaction_Date"], errors="coerce")
    df = df.dropna(subset=["Transaction_Date"])
    df["Transaction_Date"] = df["Transaction_Date"].dt.strftime("%Y-%m-%d")

    df["Total_Amount"] = (df["Quantity"] * df["Unit_Price"] * (1 - df["Discount"] / 100)).round(2)

    df["Customer_Name"] = df["Customer_Name"].str.strip().str.title()
    df["Product_Name"] = df["Product_Name"].str.strip().str.title()
    df["Category"] = df["Category"].str.strip().str.title()
    df["Store_Location"] = df["Store_Location"].str.strip().str.title()
    df["Gender"] = df["Gender"].str.strip().str.title()

    df = df.reset_index(drop=True)

    print(f"Final Cleaned Rows : {len(df)}")
    print(f"Total Amount Range : {df['Total_Amount'].min():.2f} - {df['Total_Amount'].max():.2f}")
    print("=" * 50)

    return df
