#!/usr/bin/env python3
"""
Run complete analytics pipeline: RFM + K-Means Clustering
"""
import sys
import os

def run_rfm():
    print("\n" + "=" * 60)
    print("       MODULE 3A: RFM ANALYSIS")
    print("=" * 60 + "\n")
    try:
        from analytics.rfm import run_rfm
        run_rfm()
        print("[OK] RFM Analysis completed successfully.")
        return True
    except Exception as e:
        print(f"[ERROR] RFM Analysis failed: {e}")
        return False

def run_clustering():
    print("\n" + "=" * 60)
    print("       MODULE 3B: K-MEANS CLUSTERING")
    print("=" * 60 + "\n")
    try:
        from analytics.clustering import run_clustering
        df_rfm, cluster_summary, K_range, sse, silhouette_scores = run_clustering()
        print("[OK] K-Means Clustering completed successfully.")
        return True
    except Exception as e:
        print(f"[ERROR] K-Means Clustering failed: {e}")
        return False

def run_recommendations():
    print("\n" + "=" * 60)
    print("       MODULE 3C: BUSINESS RECOMMENDATIONS")
    print("=" * 60 + "\n")
    try:
        from analytics.recommendations import generate_recommendations
        recs = generate_recommendations()
        print("\nGenerated Recommendations:")
        print("-" * 60)
        for r in recs:
            print(f"\nSegment: {r['Cluster_Name']}")
            print(f"  Customers: {r['Customer_Count']}")
            print(f"  Avg Recency: {r['Avg_Recency']} days")
            print(f"  Avg Frequency: {r['Avg_Frequency']}")
            print(f"  Avg Monetary: ₹{r['Avg_Monetary']}")
            print(f"  Action: {r['Recommended_Action']}")
        print("[OK] Recommendations generated successfully.")
        return True
    except Exception as e:
        print(f"[ERROR] Recommendations generation failed: {e}")
        return False

def main():
    print("\n" + "=" * 60)
    print("       SMART RETAIL - ANALYTICS PIPELINE")
    print("=" * 60)

    results = []
    results.append(("RFM Analysis", run_rfm()))
    results.append(("K-Means Clustering", run_clustering()))
    results.append(("Recommendations", run_recommendations()))

    print("\n" + "=" * 60)
    print("       ANALYTICS PIPELINE SUMMARY")
    print("=" * 60)
    for name, success in results:
        status = "[PASS]" if success else "[FAIL]"
        print(f"  {status} {name}")
    print("=" * 60 + "\n")

    if all(r[1] for r in results):
        print("All analytics modules completed successfully!")
        print("\nNext steps:")
        print("  1. Start backend: python -m backend.main")
        print("  2. View dashboard: Open frontend/index.html")
        print("  3. Test APIs: http://localhost:8000/docs")
    else:
        print("Some analytics modules failed. Check errors above.")

if __name__ == "__main__":
    main()
