import pandas as pd
import os

def load_warehouse():
    print("\n" + "=" * 60)
    print("       DATA WAREHOUSE POPULATION (CSV-BASED)")
    print("=" * 60 + "\n")

    staging_path = "data/warehouse/staging_sales.csv"
    if not os.path.exists(staging_path):
        raise FileNotFoundError(f"Staging file not found: {staging_path}. Run ETL pipeline first.")

    df = pd.read_csv(staging_path)
    print(f"Loaded staging data: {len(df)} rows")

    warehouse_dir = "data/warehouse"
    os.makedirs(warehouse_dir, exist_ok=True)

    print("Building dimension tables...")

    dim_customer = df[['Customer_ID', 'Customer_Name', 'Gender', 'Age']].drop_duplicates().reset_index(drop=True)
    dim_customer.index = dim_customer.index + 1
    dim_customer.index.name = 'Customer_Key'
    dim_customer = dim_customer.reset_index()
    dim_customer.to_csv(f"{warehouse_dir}/Dim_Customer.csv", index=False)
    print(f"  Dim_Customer: {len(dim_customer)} rows")

    dim_product = df[['Product_ID', 'Product_Name', 'Category']].drop_duplicates().reset_index(drop=True)
    dim_product.index = dim_product.index + 1
    dim_product.index.name = 'Product_Key'
    dim_product = dim_product.reset_index()
    dim_product.to_csv(f"{warehouse_dir}/Dim_Product.csv", index=False)
    print(f"  Dim_Product: {len(dim_product)} rows")

    df['Transaction_Date'] = pd.to_datetime(df['Transaction_Date'])
    dim_date = df[['Transaction_Date']].drop_duplicates().reset_index(drop=True)
    dim_date['Full_Date'] = dim_date['Transaction_Date']
    dim_date['Day'] = dim_date['Transaction_Date'].dt.day
    dim_date['Month'] = dim_date['Transaction_Date'].dt.month
    dim_date['Month_Name'] = dim_date['Transaction_Date'].dt.strftime('%B')
    dim_date['Quarter'] = dim_date['Transaction_Date'].dt.quarter
    dim_date['Year'] = dim_date['Transaction_Date'].dt.year
    dim_date = dim_date[['Full_Date', 'Day', 'Month', 'Month_Name', 'Quarter', 'Year']]
    dim_date.index = dim_date.index + 1
    dim_date.index.name = 'Date_Key'
    dim_date = dim_date.reset_index()
    dim_date['Full_Date'] = dim_date['Full_Date'].dt.strftime('%Y-%m-%d')
    dim_date.to_csv(f"{warehouse_dir}/Dim_Date.csv", index=False)
    print(f"  Dim_Date: {len(dim_date)} rows")

    dim_store = df[['Store_ID', 'Store_Location']].drop_duplicates().reset_index(drop=True)
    dim_store.index = dim_store.index + 1
    dim_store.index.name = 'Store_Key'
    dim_store = dim_store.reset_index()
    dim_store.to_csv(f"{warehouse_dir}/Dim_Store.csv", index=False)
    print(f"  Dim_Store: {len(dim_store)} rows")

    print("\nBuilding fact table...")

    df['Transaction_Date'] = pd.to_datetime(df['Transaction_Date']).dt.strftime('%Y-%m-%d')

    fact = df.merge(dim_customer[['Customer_Key', 'Customer_ID']], on='Customer_ID', how='left')
    fact = fact.merge(dim_product[['Product_Key', 'Product_ID']], on='Product_ID', how='left')
    fact = fact.merge(dim_date[['Date_Key', 'Full_Date']], left_on='Transaction_Date', right_on='Full_Date', how='left')
    fact = fact.merge(dim_store[['Store_Key', 'Store_ID']], on='Store_ID', how='left')

    fact_sales = fact[['Transaction_ID', 'Customer_Key', 'Product_Key', 'Date_Key', 'Store_Key',
                        'Quantity', 'Unit_Price', 'Discount', 'Total_Amount']].copy()
    fact_sales.index = fact_sales.index + 1
    fact_sales.index.name = 'Sales_Key'
    fact_sales = fact_sales.reset_index()
    fact_sales.to_csv(f"{warehouse_dir}/Fact_Sales.csv", index=False)
    print(f"  Fact_Sales: {len(fact_sales)} rows")

    print("\n" + "=" * 60)
    print("       WAREHOUSE LOAD COMPLETED")
    print("=" * 60 + "\n")

def run_warehouse_load():
    load_warehouse()

if __name__ == "__main__":
    load_warehouse()
