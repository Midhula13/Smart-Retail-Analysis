from etl.generate_data import generate_retail_dataset
from etl.extract import extract
from etl.transform import transform
from etl.load import load

def run_pipeline():
    print("\n" + "=" * 60)
    print("       SMART RETAIL ANALYTICS - ETL PIPELINE")
    print("=" * 60 + "\n")

    print("[1/4] Generating realistic retail dataset...")
    generate_retail_dataset()

    print("\n[2/4] Extracting raw data...")
    df_raw = extract()

    print("\n[3/4] Transforming data...")
    df_clean = transform(df_raw)

    processed_path = "data/processed/cleaned_retail.csv"
    df_clean.to_csv(processed_path, index=False)
    print(f"Cleaned data saved to: {processed_path}")

    print("\n[4/4] Loading cleaned data into CSV staging...")
    load(df_clean)

    print("\n" + "=" * 60)
    print("       ETL PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    run_pipeline()
