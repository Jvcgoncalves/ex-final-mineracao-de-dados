import pandas as pd
from typing import List, Dict

def validate_data_quality(csv_paths: List[str]) -> Dict:
    results = {}
    total_valid = 0
    total_cells = 0

    for path in csv_paths:
        print(f"\n📂 Analyzing file: {path}")
        print("-" * 80)

        try:
            df = pd.read_csv(path)
        except Exception as e:
            print(f"❌ Error reading {path}: {e}")
            results[path] = {"error": str(e)}
            continue

        column_quality = {}
        for col in df.columns:
            if col in ["show_id", "type"]: continue

            valid_count = df[col].notna().sum()
            empty_count = (df[col] == "").sum() if df[col].dtype == "object" else 0
            valid_data = valid_count - empty_count
            total = len(df[col])
            quality_percent = (valid_data / total * 100) if total > 0 else 0

            column_quality[col] = {
                "valid_data": int(valid_data),
                "missing_data": int(total - valid_data),
                "valid_percent": round(quality_percent, 2)
            }

            total_valid += valid_data
            total_cells += total

            print(f"{col:<30} | {valid_data:<6} valid | {total - valid_data:<6} missing | {quality_percent:>6.2f}% valid")

        results[path] = column_quality

    return results


csv_files = [
    "data/amazon_prime_titles.csv",
    "data/disney_plus_titles.csv",
    "data/netflix_titles.csv",
]

validate_data_quality(csv_files)
