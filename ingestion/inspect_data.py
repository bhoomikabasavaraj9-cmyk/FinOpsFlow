
import pandas as pd


def inspect_dataset(df):

    print("\n========== DATASET INSPECTION ==========")

    # 1. Dataset dimensions
    print("\n1. Dataset Shape:")
    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])

    # 2. Column names
    print("\n2. Column Names:")
    print(df.columns.tolist())

    # 3. Data types
    print("\n3. Data Types:")
    print(df.dtypes)

    # 4. Missing values
    print("\n4. Missing Values:")
    print(df.isnull().sum())

    # 5. Duplicate rows
    print("\n5. Duplicate Rows:")
    print(df.duplicated().sum())

    # 6. Blank values
    print("\n6. Blank Values:")
    print((df.astype("string").apply(
        lambda col: col.str.strip().eq("")
    )).sum())

    # 7. Unique values
    print("\n7. Unique Values:")
    print(df.nunique())


# Read sample dataset
file_path = "data/raw/sample_billing.csv"

df = pd.read_csv(file_path)

# Inspect dataset
inspect_dataset(df)
