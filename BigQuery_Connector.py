from google.cloud import bigquery
from dotenv import load_dotenv
import os

class BigQueryConnector:
    def __init__(self):
        # Load environment variables from .env
        load_dotenv()

        creds_path = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")
        project_id = os.getenv("PROJECT_ID")
        dataset_id = os.getenv("DATASET_ID")
        

        # Apply the credentials path
        os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = creds_path

        # Initialize BigQuery client
        self.client = bigquery.Client(project=project_id)
        self.dataset_id = dataset_id
        self.project_id = project_id

        # Confirmation message
        print(f"✅ Authenticated successfully!\nProject ID: {self.client.project}")

        # list datasets
        # self._list_datasets()

        self._ensure_dataset()


    # ------------------------
    #   private 
    def _ensure_dataset(self):
        """Check if dataset exists; create if not."""
        dataset_ref = bigquery.DatasetReference(self.project_id, self.dataset_id)
        try:
            self.client.get_dataset(dataset_ref)
            print(f"✅ Dataset '{self.dataset_id}' found.")
        except Exception:
            dataset = bigquery.Dataset(dataset_ref)
            dataset.location = "US"
            self.client.create_dataset(dataset, exists_ok=True)
            print(f"🆕 Created dataset '{self.dataset_id}' successfully.")

    def ensure_table(self, table_name, schema_fields):
        """
        Ensure a table exists with a specific schema.

        schema_fields: list of bigquery.SchemaField objects
        """
        table_ref = self.client.dataset(self.dataset_id).table(table_name)
        try:
            self.client.get_table(table_ref)
            print(f"✅ Table '{table_name}' found.")
        except Exception:
            table = bigquery.Table(table_ref, schema=schema_fields)
            self.client.create_table(table)
            print(f"🆕 Created table '{table_name}' successfully.")
            

    # -------------------------------------
    #  Public
    def get_client(self):
        return self.client

    def list_tables(self):
        """List all tables inside the dataset."""
        print(f"\n📋 Tables in '{self.dataset_id}':")
        for table in self.client.list_tables(self.dataset_id):
            print(" -", table.table_id)

# uploada dataframe----------
    def load_dataframe(self, df, table_name):
        """Upload pandas DataFrame into BigQuery table."""
        table_id = f"{self.project_id}.{self.dataset_id}.{table_name}"

        job = self.client.load_table_from_dataframe(
            df, table_id, job_config=bigquery.LoadJobConfig(write_disposition="WRITE_TRUNCATE")
        )
        job.result()

        print(f"✅ Uploaded {len(df)} rows into table '{table_name}' successfully!")

    def list_tables(self):
        print(f"\n📋 Tables in '{self.dataset_id}':")
        for table in self.client.list_tables(self.dataset_id):
            print(" -", table.table_id)





# testing ----------------------------------------------------
# def _list_datasets(self):
#         """Private helper to show available datasets."""
#         try:
#             datasets = list(self.client.list_datasets())
#             if datasets:
#                 print("\nAvailable Datasets:")
#                 for ds in datasets:
#                     print(" -", ds.dataset_id)
#             else:
#                 print("\n No datasets found in this project.")
#         except Exception as e:
#             print("\n Error listing datasets:", e)