from BigQuery_Connector import BigQueryConnector
from pdf_to_pandaDF import clean_dataframe
import pandas as pd
import pdfplumber



# 1️ Extract + Clean PDF Data
pdf_path = "Airbnb Quarterly Metrics Cheatsheet - AI Generated.pdf"
data = []

with pdfplumber.open(pdf_path) as pdf:
    for page in pdf.pages:
        tables = page.extract_tables()
        for table in tables:
            if not table or len(table) < 2:
                continue
            headers = table[0]
            rows = table[1:]
            df = pd.DataFrame(rows, columns=headers)
            df = df.dropna(axis=1, how="all")
            data.append(df)

raw_df = pd.concat(data, ignore_index=True)
cleaned_df = clean_dataframe(raw_df)  

print(f"✅ Cleaned Data Ready: {len(cleaned_df)} rows")


# 2️ Connect to BigQuery
bq = BigQueryConnector()

# 3️ Ensure table exists (optional schema setup)
from google.cloud import bigquery
schema = [
    bigquery.SchemaField("super_category", "STRING"),
    bigquery.SchemaField("sub_category", "STRING"),
    bigquery.SchemaField("metric", "STRING"),
    bigquery.SchemaField("quarter", "STRING"),
    bigquery.SchemaField("value", "STRING"),
]
bq.ensure_table("metrics", schema)

# 4️ Upload DataFrame to BigQuery
bq.load_dataframe(cleaned_df, "metrics")

# 5️ Confirm upload
bq.list_tables()




# pipeline------------
# PDF → Extract → Clean → BigQuery Upload → Ready for modle Querying
