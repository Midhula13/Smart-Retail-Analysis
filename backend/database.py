import pandas as pd
import os

WAREHOUSE_DIR = "data/warehouse"

def _load(table_name):
    path = os.path.join(WAREHOUSE_DIR, f"{table_name}.csv")
    if not os.path.exists(path):
        return pd.DataFrame()
    return pd.read_csv(path)

def _to_dicts(df):
    if df.empty:
        return []
    return df.to_dict(orient='records')

def get_kpis():
    fact = _load("Fact_Sales")
    if fact.empty:
        return {
            "total_revenue": 0,
            "total_customers": 0,
            "total_orders": 0,
            "total_products": 0,
            "avg_order_value": 0
        }

    total_revenue = round(fact['Total_Amount'].sum(), 2)
    total_orders = fact['Transaction_ID'].nunique()
    avg_order = round(fact.groupby('Transaction_ID')['Total_Amount'].sum().mean(), 2)

    customer = _load("Dim_Customer")
    product = _load("Dim_Product")

    return {
        "total_revenue": total_revenue,
        "total_customers": len(customer),
        "total_orders": total_orders,
        "total_products": len(product),
        "avg_order_value": avg_order
    }

def get_monthly_sales():
    fact = _load("Fact_Sales")
    date = _load("Dim_Date")
    if fact.empty or date.empty:
        return []

    df = fact.merge(date, on='Date_Key', how='left')
    result = df.groupby(['Year', 'Month', 'Month_Name']).agg({
        'Transaction_ID': 'nunique',
        'Quantity': 'sum',
        'Total_Amount': 'sum'
    }).reset_index()
    result.columns = ['Year', 'Month', 'Month_Name', 'Orders', 'Total_Quantity', 'Revenue']
    result['Avg_Order_Value'] = round(result['Revenue'] / result['Orders'], 2)
    result = result.sort_values(['Year', 'Month'])
    return _to_dicts(result)

def get_yearly_sales():
    fact = _load("Fact_Sales")
    date = _load("Dim_Date")
    if fact.empty or date.empty:
        return []

    df = fact.merge(date, on='Date_Key', how='left')
    result = df.groupby('Year').agg({
        'Transaction_ID': 'nunique',
        'Quantity': 'sum',
        'Total_Amount': 'sum'
    }).reset_index()
    result.columns = ['Year', 'Orders', 'Total_Quantity', 'Revenue']
    result['Avg_Order_Value'] = round(result['Revenue'] / result['Orders'], 2)
    result = result.sort_values('Year')
    return _to_dicts(result)

def get_category_sales():
    fact = _load("Fact_Sales")
    product = _load("Dim_Product")
    if fact.empty or product.empty:
        return []

    df = fact.merge(product, on='Product_Key', how='left')
    result = df.groupby('Category').agg({
        'Transaction_ID': 'nunique',
        'Quantity': 'sum',
        'Total_Amount': 'sum'
    }).reset_index()
    result.columns = ['Category', 'Orders', 'Total_Quantity', 'Revenue']
    result = result.sort_values('Revenue', ascending=False)
    return _to_dicts(result)

def get_store_sales():
    fact = _load("Fact_Sales")
    store = _load("Dim_Store")
    if fact.empty or store.empty:
        return []

    df = fact.merge(store, on='Store_Key', how='left')
    result = df.groupby('Store_Location').agg({
        'Transaction_ID': 'nunique',
        'Quantity': 'sum',
        'Total_Amount': 'sum',
        'Customer_Key': 'nunique'
    }).reset_index()
    result.columns = ['Store_Location', 'Orders', 'Total_Quantity', 'Revenue', 'Unique_Customers']
    result = result.sort_values('Revenue', ascending=False)
    return _to_dicts(result)

def get_top_products(limit=10):
    fact = _load("Fact_Sales")
    product = _load("Dim_Product")
    if fact.empty or product.empty:
        return []

    df = fact.merge(product, on='Product_Key', how='left')
    result = df.groupby(['Product_Name', 'Category']).agg({
        'Transaction_ID': 'nunique',
        'Quantity': 'sum',
        'Total_Amount': 'sum'
    }).reset_index()
    result.columns = ['Product_Name', 'Category', 'Order_Count', 'Total_Quantity', 'Total_Revenue']
    result = result.sort_values('Total_Revenue', ascending=False).head(limit)
    return _to_dicts(result)

def get_olap_rollup(level="monthly"):
    fact = _load("Fact_Sales")
    date = _load("Dim_Date")
    if fact.empty or date.empty:
        return []

    df = fact.merge(date, on='Date_Key', how='left')

    if level == "monthly":
        result = df.groupby(['Year', 'Month', 'Month_Name']).agg({
            'Transaction_ID': 'nunique',
            'Quantity': 'sum',
            'Total_Amount': 'sum'
        }).reset_index()
        result.columns = ['Year', 'Month', 'Month_Name', 'Total_Orders', 'Total_Quantity', 'Total_Revenue']
    else:
        result = df.groupby('Year').agg({
            'Transaction_ID': 'nunique',
            'Quantity': 'sum',
            'Total_Amount': 'sum'
        }).reset_index()
        result.columns = ['Year', 'Total_Orders', 'Total_Quantity', 'Total_Revenue']

    return _to_dicts(result)

def get_olap_drilldown(year=2024):
    fact = _load("Fact_Sales")
    date = _load("Dim_Date")
    if fact.empty or date.empty:
        return []

    df = fact.merge(date, on='Date_Key', how='left')
    df = df[df['Year'] == year]

    result = df.groupby(['Year', 'Month', 'Month_Name', 'Day']).agg({
        'Transaction_ID': 'nunique',
        'Total_Amount': 'sum'
    }).reset_index()
    result.columns = ['Year', 'Month', 'Month_Name', 'Day', 'Total_Orders', 'Daily_Revenue']
    result = result.sort_values(['Month', 'Day'])
    return _to_dicts(result)

def get_olap_slice(year=None, category=None):
    fact = _load("Fact_Sales")
    date = _load("Dim_Date")
    product = _load("Dim_Product")
    if fact.empty:
        return []

    df = fact.merge(date, on='Date_Key', how='left').merge(product, on='Product_Key', how='left')

    if year:
        df = df[df['Year'] == year]
    if category:
        df = df[df['Category'] == category]

    result = df.groupby(['Year', 'Month', 'Month_Name', 'Category', 'Product_Name']).agg({
        'Transaction_ID': 'nunique',
        'Total_Amount': 'sum'
    }).reset_index()
    result.columns = ['Year', 'Month', 'Month_Name', 'Category', 'Product_Name', 'Orders', 'Revenue']
    result = result.sort_values(['Year', 'Month', 'Revenue'], ascending=[True, True, False])
    return _to_dicts(result)

def get_olap_dice(years=None, categories=None, stores=None):
    fact = _load("Fact_Sales")
    date = _load("Dim_Date")
    product = _load("Dim_Product")
    store = _load("Dim_Store")
    if fact.empty:
        return []

    df = fact.merge(date, on='Date_Key', how='left') \
             .merge(product, on='Product_Key', how='left') \
             .merge(store, on='Store_Key', how='left')

    if years:
        year_list = [int(y.strip()) for y in years.split(",")]
        df = df[df['Year'].isin(year_list)]
    if categories:
        cat_list = [c.strip() for c in categories.split(",")]
        df = df[df['Category'].isin(cat_list)]
    if stores:
        store_list = [s.strip() for s in stores.split(",")]
        df = df[df['Store_Location'].isin(store_list)]

    result = df.groupby(['Year', 'Category', 'Store_Location']).agg({
        'Transaction_ID': 'nunique',
        'Total_Amount': 'sum'
    }).reset_index()
    result.columns = ['Year', 'Category', 'Store_Location', 'Orders', 'Revenue']
    result = result.sort_values(['Year', 'Category', 'Store_Location'])
    return _to_dicts(result)

def get_olap_pivot(rows="category", cols="month"):
    fact = _load("Fact_Sales")
    date = _load("Dim_Date")
    product = _load("Dim_Product")
    store = _load("Dim_Store")
    if fact.empty:
        return []

    df = fact.merge(date, on='Date_Key', how='left')

    if rows == "category" and cols == "month":
        df = df.merge(product, on='Product_Key', how='left')
        df['Month_Num'] = df['Month']
        pivot = df.pivot_table(index='Category', columns='Month_Num', values='Total_Amount', aggfunc='sum').fillna(0)
        month_names = {1:'Jan', 2:'Feb', 3:'Mar', 4:'Apr', 5:'May', 6:'Jun',
                       7:'Jul', 8:'Aug', 9:'Sep', 10:'Oct', 11:'Nov', 12:'Dec'}
        pivot = pivot.reindex(columns=range(1, 13), fill_value=0)
        pivot.columns = [month_names.get(c, c) for c in pivot.columns]
        pivot['Total'] = pivot.sum(axis=1)
        pivot = pivot.reset_index()
        return _to_dicts(pivot)

    elif rows == "store" and cols == "year":
        df = df.merge(store, on='Store_Key', how='left')
        pivot = df.pivot_table(index='Store_Location', columns='Year', values='Total_Amount', aggfunc='sum').fillna(0)
        pivot.columns = [f"Year_{int(c)}" for c in pivot.columns]
        pivot['Total_Revenue'] = pivot.sum(axis=1)
        pivot = pivot.reset_index()
        return _to_dicts(pivot)

    return []

def get_rfm():
    rfm = _load("Customer_RFM")
    customer = _load("Dim_Customer")
    if rfm.empty:
        return []
    df = rfm.merge(customer[['Customer_Key', 'Customer_ID']], on='Customer_Key', how='left')
    cols = ['Customer_ID', 'Recency', 'Frequency', 'Monetary', 'R_Score', 'F_Score', 'M_Score', 'RFM_Score']
    available_cols = [c for c in cols if c in df.columns]
    return _to_dicts(df[available_cols])

def get_clusters():
    cluster = _load("Customer_Cluster")
    customer = _load("Dim_Customer")
    if cluster.empty:
        return []
    df = cluster.merge(customer[['Customer_Key', 'Customer_Name', 'Customer_ID']], on='Customer_Key', how='left')
    cols = ['Customer_ID', 'Customer_Name', 'Cluster_ID', 'Cluster_Name']
    available_cols = [c for c in cols if c in df.columns]
    return _to_dicts(df[available_cols])

def get_cluster_summary():
    cluster = _load("Customer_Cluster")
    rfm = _load("Customer_RFM")
    if cluster.empty or rfm.empty:
        return []

    merged = cluster.merge(rfm[['Customer_Key', 'Recency', 'Frequency', 'Monetary']], on='Customer_Key', how='left')
    summary = merged.groupby('Cluster_Name').agg({
        'Customer_Key': 'count',
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean'
    }).reset_index()
    summary.columns = ['Cluster_Name', 'Customer_Count', 'Avg_Recency', 'Avg_Frequency', 'Avg_Monetary']
    summary = summary.sort_values('Avg_Monetary', ascending=False)
    return _to_dicts(summary)

def get_recommendations():
    cluster = _load("Customer_Cluster")
    rfm = _load("Customer_RFM")
    if cluster.empty or rfm.empty:
        return []

    merged = cluster.merge(rfm[['Customer_Key', 'Recency', 'Frequency', 'Monetary']], on='Customer_Key', how='left')
    summary = merged.groupby('Cluster_Name').agg({
        'Customer_Key': 'count',
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean'
    }).reset_index()
    summary.columns = ['Cluster_Name', 'Customer_Count', 'Avg_Recency', 'Avg_Frequency', 'Avg_Monetary']
    summary = summary.sort_values('Avg_Monetary', ascending=False)

    recommendations = []
    for _, row in summary.iterrows():
        name = row['Cluster_Name']
        count = int(row['Customer_Count'])
        avg_recency = round(float(row['Avg_Recency']), 1)
        avg_frequency = round(float(row['Avg_Frequency']), 1)
        avg_monetary = round(float(row['Avg_Monetary']), 2)

        action = recommend_action(name, avg_recency, avg_frequency, avg_monetary)
        recommendations.append({
            "Cluster_Name": name,
            "Customer_Count": count,
            "Avg_Recency": avg_recency,
            "Avg_Frequency": avg_frequency,
            "Avg_Monetary": avg_monetary,
            "Recommended_Action": action
        })

    return recommendations

def recommend_action(name, r, f, m):
    if "High-Value Loyal" in name:
        return "Provide exclusive loyalty rewards, early access to new products, and premium customer service. Create VIP programs."
    elif "Regular" in name:
        return "Offer bundled discounts, loyalty points, and personalized recommendations to increase basket size and frequency."
    elif "Occasional" in name:
        return "Send targeted promotions and reminders. Use email marketing with seasonal offers to increase visit frequency."
    elif "At-Risk" in name:
        return "Launch win-back campaigns with special discounts. Send personalized re-engagement emails and surveys."
    elif "High Spenders" in name:
        return "Offer premium product lines, exclusive collections, and personalized shopping experiences. Invite to special events."
    elif "Frequent Buyers" in name:
        return "Introduce subscription models, bulk purchase discounts, and loyalty programs to reward frequent visits."
    else:
        return "Analyze segment characteristics further and develop targeted marketing strategies."
