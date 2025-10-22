import pdfplumber
import pandas as pd
from tqdm import tqdm

# 1️. Extract tables from PDF

# uncomment
# pdf_path = "Airbnb Quarterly Metrics Cheatsheet - AI Generated.pdf"
# data = []

# with pdfplumber.open(pdf_path) as pdf:
#     print(f"📄 Total pages: {len(pdf.pages)}")

#     for page_num, page in enumerate(tqdm(pdf.pages, desc="Extracting tables")):
#         tables = page.extract_tables()

#         for table in tables:
#             if not table or len(table) < 2:
#                 continue

#             headers = table[0]
#             rows = table[1:]

#             df = pd.DataFrame(rows, columns=headers)
#             df = df.dropna(axis=1, how="all")
#             df["page_number"] = page_num + 1
#             data.append(df)

# # 2. Combine all tables
# if not data:
#     print("⚠️ No tabular data found in the PDF.")
#     exit()

# raw_df = pd.concat(data, ignore_index=True)
# print(f"\n✅ Raw Data Extracted: {len(raw_df)} rows")

# uncommnent


# -------------------------------------
# 3.  Data Cleaning & Normalization
# -------------------------------------

def clean_dataframe(df):
    # Remove columns that are unnamed or completely blank
    df = df.loc[:, ~df.columns.str.contains("^Unnamed")]
    df = df.dropna(how="all")

    # Strip extra spaces from headers and values
    df.columns = df.columns.str.strip()
    df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

    # Standardize quarter columns (like "Q1 2024" → "Q1_2024")
    df.columns = df.columns.str.replace(" ", "_", regex=False)


    # Fill missing metric headers from previous rows if blank
    if "Metric" in df.columns:
        df["Metric"] = df["Metric"].ffill()

    # Rename common patterns if present
    rename_map = {
        "Super Category": "super_category",
        "Sub-Category": "sub_category",
        "Metric": "metric",
        "Region": "region",
        "Q1_2024": "Q1_2024",
        "Q2_2024": "Q2_2024",
        "Q3_2024": "Q3_2024",
        "Q4_2024": "Q4_2024",
        "Q1_2025": "Q1_2025"
    }

    # df.rename(columns={c: rename_map.get(c, c) for c in df.columns}, inplace=True)
    df = df.applymap(lambda x: x.strip() if isinstance(x, str) else x)

    # Keep only relevant columns
    valid_cols = [c for c in df.columns if any(q in c for q in ["Q1", "Q2", "Q3", "Q4"]) or c in ["super_category", "sub_category", "metric", "region"]]
    df = df[valid_cols + ["page_number"]] if "page_number" in df.columns else df[valid_cols]

    # Sanitize column names for BigQuery
    df.columns = (
        df.columns.str.replace(r"[^a-zA-Z0-9_]", "_", regex=True)
                .str.strip("_")
                .str[:250]  # enforce <300 chars
    )


    return df

# cleaned_df = clean_dataframe(raw_df)

# see the result df
# print("\n🧹 Cleaned Data Sample:")
# print(cleaned_df.head(10))
# print(f"\n Final Shape: {cleaned_df.shape}")


# cleaned_df.to_csv("cleaned_airbnb_metrics.csv", index=False)
# print("\n Saved cleaned data → cleaned_airbnb_metrics.csv")
