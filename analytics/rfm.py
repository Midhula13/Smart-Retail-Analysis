import pandas as pd
import os

def calculate_rfm():
    print("Calculating RFM metrics...")

    warehouse_dir = "data/warehouse"

    fact = pd.read_csv(f"{warehouse_dir}/Fact_Sales.csv")
    customer = pd.read_csv(f"{warehouse_dir}/Dim_Customer.csv")
    date = pd.read_csv(f"{warehouse_dir}/Dim_Date.csv")

    fact = fact.merge(customer[['Customer_Key', 'Customer_ID']], on='Customer_Key', how='left')
    fact = fact.merge(date[['Date_Key', 'Full_Date']], on='Date_Key', how='left')
    fact['Full_Date'] = pd.to_datetime(fact['Full_Date'])

    max_date = fact['Full_Date'].max()

    rfm = fact.groupby('Customer_Key').agg({
        'Customer_ID': 'first',
        'Full_Date': lambda x: (max_date - x.max()).days,
        'Transaction_ID': 'nunique',
        'Total_Amount': 'sum'
    }).reset_index()

    rfm.columns = ['Customer_Key', 'Customer_ID', 'Recency', 'Frequency', 'Monetary']
    rfm = rfm.merge(customer[['Customer_Key', 'Customer_ID']], on=['Customer_Key', 'Customer_ID'], how='left')

    rfm['R_Score'] = pd.qcut(rfm['Recency'], 5, labels=[5, 4, 3, 2, 1]).astype(int)
    rfm['F_Score'] = pd.qcut(rfm['Frequency'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm['M_Score'] = pd.qcut(rfm['Monetary'].rank(method='first'), 5, labels=[1, 2, 3, 4, 5]).astype(int)
    rfm['RFM_Score'] = rfm['R_Score'].astype(str) + rfm['F_Score'].astype(str) + rfm['M_Score'].astype(str)

    rfm = rfm[['Customer_Key', 'Customer_ID', 'Recency', 'Frequency', 'Monetary', 'R_Score', 'F_Score', 'M_Score', 'RFM_Score']]
    rfm.to_csv(f"{warehouse_dir}/Customer_RFM.csv", index=False)

    print(f"  RFM records calculated: {len(rfm)}")
    print(rfm.head())
    print("RFM analysis completed.\n")

def run_rfm():
    print("\n" + "=" * 60)
    print("       RFM ANALYSIS")
    print("=" * 60 + "\n")
    calculate_rfm()
    print("=" * 60)
    print("       RFM ANALYSIS COMPLETED")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    run_rfm()
