import pandas as pd
import os

def load(df, table="staging_sales"):
    if df.empty:
        raise ValueError("DataFrame is empty. Nothing to load.")

    output_dir = "data/warehouse"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, f"{table}.csv")

    df.to_csv(output_path, index=False)
    print(f"Loaded {len(df)} rows into CSV: {output_path}")
