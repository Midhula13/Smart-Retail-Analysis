"""
Master runner script for Smart Retail Analytics Project (CSV Mode).
Executes all modules in sequence: ETL -> Warehouse -> RFM -> Clustering.
No MySQL required - all data stored as CSV files.
"""
import sys
import os

def run_module(module_path, description):
    print(f"\n{'='*60}")
    print(f"  RUNNING: {description}")
    print(f"{'='*60}\n")
    try:
        module = __import__(module_path, fromlist=[''])
        if hasattr(module, 'run_pipeline'):
            module.run_pipeline()
        elif hasattr(module, 'load_warehouse'):
            module.load_warehouse()
        elif hasattr(module, 'run_rfm'):
            module.run_rfm()
        elif hasattr(module, 'run_clustering'):
            module.run_clustering()
        else:
            print(f"[!] No runner function found in {module_path}")
        print(f"\n[OK] {description} completed successfully.\n")
        return True
    except Exception as e:
        print(f"\n[ERROR] {description} failed: {str(e)}\n")
        return False

def main():
    print("\n" + "=" * 60)
    print("       SMART RETAIL ANALYTICS - MASTER RUNNER (CSV MODE)")
    print("=" * 60)

    steps = [
        ("etl.etl_pipeline", "ETL Pipeline (Generate -> Extract -> Transform -> Load)"),
        ("etl.load_warehouse", "Data Warehouse Population (Star Schema CSVs)"),
        ("analytics.rfm", "RFM Analysis"),
        ("analytics.clustering", "K-Means Customer Segmentation"),
    ]

    results = {}
    for module_path, description in steps:
        success = run_module(module_path, description)
        results[description] = success

    print("\n" + "=" * 60)
    print("       EXECUTION SUMMARY")
    print("=" * 60)
    for desc, success in results.items():
        status = "[PASS]" if success else "[FAIL]"
        print(f"  {status} {desc}")
    print("=" * 60 + "\n")

    if all(results.values()):
        print("All modules completed successfully!")
        print("\nNext steps:")
        print("  1. Start FastAPI backend: python -m backend.main")
        print("  2. Open frontend/index.html in your browser")
        print("  3. Test API endpoints at http://localhost:8000/docs")
    else:
        print("Some modules failed. Please check the errors above.")
        sys.exit(1)

if __name__ == "__main__":
    main()
