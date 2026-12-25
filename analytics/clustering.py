import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

def load_rfm_data():
    rfm = pd.read_csv("data/warehouse/Customer_RFM.csv")
    return rfm

def find_optimal_k(df_rfm, max_k=10):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df_rfm[['Recency', 'Frequency', 'Monetary']])

    sse = []
    silhouette_scores = []
    K_range = range(2, max_k + 1)

    for k in K_range:
        kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
        labels = kmeans.fit_predict(X_scaled)
        sse.append(kmeans.inertia_)
        silhouette_scores.append(silhouette_score(X_scaled, labels))

    return K_range, sse, silhouette_scores, scaler, X_scaled

def perform_clustering(df_rfm, n_clusters=4):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df_rfm[['Recency', 'Frequency', 'Monetary']])

    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    df_rfm['Cluster'] = kmeans.fit_predict(X_scaled)

    cluster_summary = df_rfm.groupby('Cluster').agg({
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean',
        'Customer_Key': 'count'
    }).rename(columns={'Customer_Key': 'Customer_Count'})

    return df_rfm, cluster_summary, kmeans, scaler

def save_clusters(df_rfm):
    cluster_labels = assign_cluster_names(df_rfm)

    df_rfm['Cluster_Name'] = df_rfm['Cluster'].map(cluster_labels)

    cluster_df = df_rfm[['Customer_Key', 'Customer_ID', 'Cluster', 'Cluster_Name']].copy()
    cluster_df.columns = ['Customer_Key', 'Customer_ID', 'Cluster_ID', 'Cluster_Name']
    cluster_df.to_csv("data/warehouse/Customer_Cluster.csv", index=False)
    print(f"Cluster assignments saved: {len(cluster_df)} rows")

def assign_cluster_names(df_rfm):
    summary = df_rfm.groupby('Cluster').agg({
        'Recency': 'mean',
        'Frequency': 'mean',
        'Monetary': 'mean'
    })

    names = {}
    for cluster_id, row in summary.iterrows():
        r, f, m = row['Recency'], row['Frequency'], row['Monetary']

        if r <= 30 and f >= 10 and m >= 1000:
            names[cluster_id] = "High-Value Loyal Customers"
        elif r <= 60 and f >= 5 and m >= 500:
            names[cluster_id] = "Regular Customers"
        elif r <= 90 and f >= 2:
            names[cluster_id] = "Occasional Customers"
        elif r > 120 and f <= 2 and m <= 200:
            names[cluster_id] = "At-Risk Customers"
        elif m >= 800:
            names[cluster_id] = "High Spenders"
        elif f >= 8:
            names[cluster_id] = "Frequent Buyers"
        else:
            names[cluster_id] = f"Segment {cluster_id}"

    return names

def run_clustering():
    print("\n" + "=" * 60)
    print("       K-MEANS CUSTOMER SEGMENTATION")
    print("=" * 60 + "\n")

    print("Loading RFM data...")
    df_rfm = load_rfm_data()
    print(f"  Loaded {len(df_rfm)} customer records")

    print("\nFinding optimal K using Elbow Method and Silhouette Score...")
    K_range, sse, silhouette_scores, scaler, X_scaled = find_optimal_k(df_rfm)

    best_k_silhouette = K_range[np.argmax(silhouette_scores)]
    print(f"  Best K by Silhouette Score: {best_k_silhouette}")
    print(f"  Silhouette Scores: {list(zip(K_range, [round(s, 4) for s in silhouette_scores]))}")

    print(f"\nPerforming K-Means with K={best_k_silhouette}...")
    df_rfm, cluster_summary, kmeans, scaler = perform_clustering(df_rfm, n_clusters=best_k_silhouette)

    print("\nCluster Summary:")
    print(cluster_summary)

    print("\nSaving cluster results...")
    save_clusters(df_rfm)

    print("\n" + "=" * 60)
    print("       CLUSTERING COMPLETED")
    print("=" * 60 + "\n")

    return df_rfm, cluster_summary, K_range, sse, silhouette_scores

if __name__ == "__main__":
    run_clustering()
