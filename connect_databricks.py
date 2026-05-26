"""
Databricks Table Connection Script
Connects to: stable_classic_mj_12oq7r_catalog.geodata.pdr_frode_synth_train_dataset
"""

import pandas as pd
from pyspark.sql import SparkSession

class DatabricksConnector:
    """Handles connection to Databricks and table operations"""
    
    def __init__(self):
        # Target table details
        self.catalog = "stable_classic_mj_12oq7r_catalog"
        self.schema = "geodata"
        self.table = "pdr_frode_synth_train_dataset"
        self.full_table_name = f"{self.catalog}.{self.schema}.{self.table}"
        self.spark = None
        
    def connect(self):
        """Establish connection to Databricks"""
        # Get or create Spark session
        try:
            # Try to get existing spark session (works in notebooks)
            self.spark = SparkSession.getActiveSession()
            if self.spark is None:
                # Create new session if none exists (works in Python files)
                self.spark = SparkSession.builder.getOrCreate()
            print(f"✓ Using Spark session")
            return self.spark
        except Exception as e:
            print(f"✗ Error getting Spark session: {e}")
            raise
    
    def get_table_info(self):
        """Get information about the table"""
        if self.spark is None:
            self.connect()
            
        try:
            # Get table schema
            schema_df = self.spark.sql(f"DESCRIBE TABLE {self.full_table_name}")
            schema_info = schema_df.collect()
            
            print(f"\n📊 Table: {self.full_table_name}")
            print("\nSchema:")
            print("-" * 80)
            for row in schema_info:
                col_name = row.col_name
                data_type = row.data_type
                comment = row.comment if hasattr(row, 'comment') else ""
                print(f"  {col_name:<30} {data_type:<20} {comment}")
            
            # Get row count
            count_df = self.spark.sql(f"SELECT COUNT(*) as count FROM {self.full_table_name}")
            count = count_df.collect()[0].count
            print(f"\n📈 Total rows: {count:,}")
            
            return schema_info
        except Exception as e:
            print(f"✗ Error getting table info: {e}")
            raise
    
    def query_sample(self, limit=10):
        """Get a sample of data from the table"""
        if self.spark is None:
            self.connect()
            
        try:
            query = f"SELECT * FROM {self.full_table_name} LIMIT {limit}"
            print(f"\n🔍 Executing query: {query}")
            
            # Execute query and convert to pandas
            df = self.spark.sql(query).toPandas()
            
            print(f"\n📋 Sample data ({len(df)} rows):")
            print(df)
            
            return df
        except Exception as e:
            print(f"✗ Error querying table: {e}")
            raise
    
    def execute_query(self, query):
        """Execute a custom SQL query"""
        if self.spark is None:
            self.connect()
            
        try:
            print(f"\n🔍 Executing custom query...")
            
            # Execute query
            result_df = self.spark.sql(query)
            
            # Convert to pandas if results exist
            df = result_df.toPandas()
            print(f"\n✓ Query returned {len(df)} rows")
            return df
        except Exception as e:
            print(f"✗ Error executing query: {e}")
            raise
    
    def close(self):
        """Close the connection"""
        # No need to close spark session when running inside Databricks
        print("\n✓ Using managed Spark session (no close needed)")


def main():
    """Main execution function"""
    print("=" * 80)
    print("Databricks Table Connection")
    print("=" * 80)
    
    # Initialize connector
    connector = DatabricksConnector()
    
    try:
        # Connect to Databricks
        connector.connect()
        
        # Get table information
        connector.get_table_info()
        
        # Query sample data
        sample_df = connector.query_sample(limit=5)
        
        # You can execute custom queries here
        # Example:
        # custom_query = f"SELECT * FROM {connector.full_table_name} WHERE column_name = 'value'"
        # result_df = connector.execute_query(custom_query)
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
    finally:
        # Close connection
        connector.close()


if __name__ == "__main__":
    main()
