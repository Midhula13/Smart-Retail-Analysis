import pandas as pd

def generate_recommendations():
    cluster = pd.read_csv("data/warehouse/Customer_Cluster.csv")
    rfm = pd.read_csv("data/warehouse/Customer_RFM.csv")

    merged = cluster.merge(rfm[['Customer_Key', 'Recency', 'Frequency', 'Monetary']], on='Customer_Key', how='left')

    summary = merged.groupby('Cluster_Name').agg({
        'Customer_Key': 'count',
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean'
    }).reset_index()
    summary.columns = ['Cluster_Name', 'Customer_Count', 'Avg_Recency', 'Avg_Frequency', 'Avg_Monetary']

    recommendations = []
    for _, row in summary.iterrows():
        name = row['Cluster_Name']
        count = int(row['Customer_Count'])
        avg_recency = round(float(row['Avg_Recency']), 1)
        avg_frequency = round(float(row['Avg_Frequency']), 1)
        avg_monetary = round(float(row['Avg_Monetary']), 2)

        business_interp = interpret_cluster(name, avg_recency, avg_frequency, avg_monetary)
        action = recommend_action(name, avg_recency, avg_frequency, avg_monetary)

        recommendations.append({
            "Cluster_Name": name,
            "Customer_Count": count,
            "Avg_Recency": avg_recency,
            "Avg_Frequency": avg_frequency,
            "Avg_Monetary": avg_monetary,
            "Business_Interpretation": business_interp,
            "Recommended_Action": action
        })

    return recommendations

def interpret_cluster(name, r, f, m):
    if "High-Value Loyal" in name:
        return f"These are the most valuable customers. They buy frequently, spend generously, and have purchased recently. Average spend: ₹{m:.2f}."
    elif "Regular" in name:
        return f"Consistent customers with moderate spending patterns. They shop regularly but could be encouraged to spend more. Average spend: ₹{m:.2f}."
    elif "Occasional" in name:
        return f"Customers who shop infrequently with moderate transaction values. Average spend: ₹{m:.2f}."
    elif "At-Risk" in name:
        return f"Customers who haven't purchased in a long time and have low engagement. Last purchase was {r:.0f} days ago on average. At risk of churn."
    elif "High Spenders" in name:
        return f"Customers who make large purchases but may not buy frequently. Average spend: ₹{m:.2f}."
    elif "Frequent Buyers" in name:
        return f"Customers who shop very often but with moderate basket sizes. Average frequency: {f:.1f} purchases."
    else:
        return f"Customer segment with Recency: {r:.0f} days, Frequency: {f:.1f}, Monetary: ₹{m:.2f}."

def recommend_action(name, r, f, m):
    if "High-Value Loyal" in name:
        return "Provide exclusive loyalty rewards, early access to new products, and premium customer service. Create VIP programs."
    elif "Regular" in name:
        return "Offer bundled discounts, loyalty points, and personalized recommendations to increase basket size and frequency."
    elif "Occasional" in name:
        return "Send targeted promotions and reminders. Use email marketing with seasonal offers to increase visit frequency."
    elif "At-Risk" in name:
        return "Launch win-back campaigns with special discounts. Send personalized re-engagement emails and surveys to understand why they left."
    elif "High Spenders" in name:
        return "Offer premium product lines, exclusive collections, and personalized shopping experiences. Invite to special events."
    elif "Frequent Buyers" in name:
        return "Introduce subscription models, bulk purchase discounts, and loyalty programs to reward their frequent visits."
    else:
        return "Analyze segment characteristics further and develop targeted marketing strategies."

if __name__ == "__main__":
    recs = generate_recommendations()
    for r in recs:
        print(f"\nSegment: {r['Cluster_Name']}")
        print(f"  Customers: {r['Customer_Count']}")
            print(f"  Avg Recency: {r['Avg_Recency']}, Frequency: {r['Avg_Frequency']}, Monetary: ₹{r['Avg_Monetary']}")
        print(f"  Action: {r['Recommended_Action']}")
