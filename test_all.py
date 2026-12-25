#!/usr/bin/env python3
"""
Verification and Testing Script for Smart Retail Analytics (CSV Mode)
Tests ETL, Warehouse, OLAP, RFM, Clustering, API, and Dashboard.
"""
import os
import sys

def test_etl():
    print("\n[TEST 1] ETL Pipeline")
    print("-" * 40)
    try:
        from etl.generate_data import generate_retail_dataset
        from etl.extract import extract
        from etl.transform import transform
        from etl.load import load

        df = generate_retail_dataset()
        assert len(df) >= 5000, "Dataset too small"
        print(f"  [PASS] Generated {len(df)} transactions")

        df_raw = extract()
        assert "Transaction_ID" in df_raw.columns
        print(f"  [PASS] Extract validated {len(df_raw)} records")

        df_clean = transform(df_raw)
        assert len(df_clean) > 0, "Transform returned empty data"
        assert "Total_Amount" in df_clean.columns, "Total_Amount missing"
        print(f"  [PASS] Transform produced {len(df_clean)} cleaned records")

        load(df_clean)
        assert os.path.exists("data/warehouse/staging_sales.csv")
        print(f"  [PASS] Loaded to CSV staging")

        from etl.load_warehouse import load_warehouse
        load_warehouse()
        print(f"  [PASS] Warehouse populated from staging")
        return True
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def test_warehouse():
    print("\n[TEST 2] Data Warehouse (CSV)")
    print("-" * 40)
    try:
        warehouse_dir = "data/warehouse"
        tables = ["Dim_Customer", "Dim_Product", "Dim_Date", "Dim_Store", "Fact_Sales"]
        for table in tables:
            path = os.path.join(warehouse_dir, f"{table}.csv")
            if os.path.exists(path):
                df = __import__('pandas').read_csv(path)
                print(f"  {table}: {len(df)} rows")
            else:
                print(f"  [FAIL] {table}.csv not found")
                return False

        print("  [PASS] Star schema CSV files present")
        return True
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def test_olap():
    print("\n[TEST 3] OLAP Queries")
    print("-" * 40)
    try:
        from backend.database import get_olap_rollup, get_olap_drilldown, get_olap_slice, get_olap_dice, get_olap_pivot

        rollup = get_olap_rollup("monthly")
        print(f"  [PASS] Roll-up: {len(rollup)} rows")

        drilldown = get_olap_drilldown(2024)
        print(f"  [PASS] Drill-down: {len(drilldown)} rows")

        slice_result = get_olap_slice(2024, "Electronics")
        print(f"  [PASS] Slice: {len(slice_result)} rows")

        dice = get_olap_dice("2023,2024", "Electronics,Clothing", None)
        print(f"  [PASS] Dice: {len(dice)} rows")

        pivot = get_olap_pivot("category", "month")
        print(f"  [PASS] Pivot: {len(pivot)} rows")

        return True
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def test_rfm():
    print("\n[TEST 4] RFM Analysis")
    print("-" * 40)
    try:
        from analytics.rfm import run_rfm
        run_rfm()

        rfm_path = "data/warehouse/Customer_RFM.csv"
        if os.path.exists(rfm_path):
            df = __import__('pandas').read_csv(rfm_path)
            print(f"  RFM records: {len(df)}")
            print(f"  Columns: {list(df.columns)}")
            print("  [PASS] RFM analysis completed")
            return True
        else:
            print("  [FAIL] Customer_RFM.csv not found")
            return False
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def test_clustering():
    print("\n[TEST 5] K-Means Clustering")
    print("-" * 40)
    try:
        from analytics.clustering import run_clustering
        df_rfm, summary, K_range, sse, sil_scores = run_clustering()

        cluster_path = "data/warehouse/Customer_Cluster.csv"
        if os.path.exists(cluster_path):
            df = __import__('pandas').read_csv(cluster_path)
            print(f"  Clustered customers: {len(df)}")
            print(f"  Clusters: {df['Cluster_Name'].nunique()}")
            for name, count in df['Cluster_Name'].value_counts().items():
                print(f"    {name}: {count}")
            print("  [PASS] Clustering completed")
            return True
        else:
            print("  [FAIL] Customer_Cluster.csv not found")
            return False
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def test_api():
    print("\n[TEST 6] FastAPI Endpoints")
    print("-" * 40)
    try:
        from fastapi.testclient import TestClient
        from backend.main import app

        client = TestClient(app)

        endpoints = [
            "/health",
            "/api/dashboard/kpis",
            "/api/sales/monthly",
            "/api/sales/yearly",
            "/api/sales/category",
            "/api/sales/store",
            "/api/sales/top",
            "/api/olap/rollup?level=monthly",
            "/api/olap/drilldown?year=2024",
            "/api/olap/slice?year=2024",
            "/api/olap/dice?years=2023,2024&categories=Electronics,Clothing",
            "/api/olap/pivot?rows=category&cols=month",
            "/api/customers/rfm",
            "/api/customers/clusters",
            "/api/customers/clusters/summary",
            "/api/recommendations"
        ]

        passed = 0
        for ep in endpoints:
            resp = client.get(ep)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, list):
                    print(f"  [PASS] {ep}: {len(data)} records")
                else:
                    print(f"  [PASS] {ep}: {list(data.keys())[:5]}...")
                passed += 1
            else:
                print(f"  [FAIL] {ep}: Status {resp.status_code}")

        if passed == len(endpoints):
            print(f"\n  All {len(endpoints)} endpoints working!")
            return True
        else:
            print(f"\n  {passed}/{len(endpoints)} endpoints passed")
            return False
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def test_dashboard():
    print("\n[TEST 7] Dashboard Files")
    print("-" * 40)
    try:
        files = {
            "frontend/index.html": False,
            "frontend/css/style.css": False,
            "frontend/js/dashboard.js": False
        }

        for path in files:
            if os.path.exists(path):
                with open(path, 'r') as f:
                    content = f.read()
                    if len(content) > 100:
                        files[path] = True
                        print(f"  [PASS] {path} exists ({len(content)} bytes)")
                    else:
                        print(f"  [FAIL] {path} is empty")
            else:
                print(f"  [FAIL] {path} not found")

        all_exist = all(files.values())
        if all_exist:
            print("  [PASS] All dashboard files present")
            return True
        else:
            print("  [FAIL] Some dashboard files missing")
            return False
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def test_end_to_end():
    print("\n[TEST 8] End-to-End Data Flow")
    print("-" * 40)
    try:
        staging = os.path.exists("data/warehouse/staging_sales.csv")
        fact = os.path.exists("data/warehouse/Fact_Sales.csv")
        customers = os.path.exists("data/warehouse/Dim_Customer.csv")
        rfm = os.path.exists("data/warehouse/Customer_RFM.csv")
        clusters = os.path.exists("data/warehouse/Customer_Cluster.csv")

        print(f"  Staging CSV: {'Found' if staging else 'Missing'}")
        print(f"  Fact CSV: {'Found' if fact else 'Missing'}")
        print(f"  Customers CSV: {'Found' if customers else 'Missing'}")
        print(f"  RFM CSV: {'Found' if rfm else 'Missing'}")
        print(f"  Clusters CSV: {'Found' if clusters else 'Missing'}")

        if staging and fact and customers and rfm and clusters:
            print("  [PASS] Complete data flow verified")
            return True
        else:
            print("  [FAIL] Incomplete data flow")
            return False
    except Exception as e:
        print(f"  [FAIL] {str(e)}")
        return False

def main():
    print("\n" + "=" * 60)
    print("       SMART RETAIL ANALYTICS - TEST SUITE (CSV MODE)")
    print("=" * 60)

    tests = [
        ("ETL Pipeline", test_etl),
        ("Data Warehouse (CSV)", test_warehouse),
        ("OLAP Queries", test_olap),
        ("RFM Analysis", test_rfm),
        ("K-Means Clustering", test_clustering),
        ("FastAPI Endpoints", test_api),
        ("Dashboard Files", test_dashboard),
        ("End-to-End Flow", test_end_to_end),
    ]

    results = {}
    for name, test_func in tests:
        try:
            results[name] = test_func()
        except Exception as e:
            print(f"  [ERROR] {name} encountered an exception: {e}")
            results[name] = False

    print("\n" + "=" * 60)
    print("       TEST RESULTS SUMMARY")
    print("=" * 60)
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    for name, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {status} {name}")
    print("-" * 60)
    print(f"  Total: {passed}/{total} tests passed")
    print("=" * 60 + "\n")

    if passed == total:
        print("ALL TESTS PASSED! Project is ready for demonstration.")
        print("\nNext steps:")
        print("  1. Start backend: python -m backend.main")
        print("  2. View dashboard: Open frontend/index.html")
        print("  3. Test APIs: http://localhost:8000/docs")
    else:
        print("Some tests failed. Please review the errors above.")

if __name__ == "__main__":
    main()
