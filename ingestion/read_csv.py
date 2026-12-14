
import pandas as pd

# Read the CSV file
file_path = "data/raw/sample_billing.csv"

df = pd.read_csv(file_path)

# Display the dataset
print("Billing Dataset:")
print(df)

# Display the number of rows and columns
print("\nDataset Shape:")
print(df.shape)

# Display column names
print("\nColumn Names:")
print(df.columns.tolist())
