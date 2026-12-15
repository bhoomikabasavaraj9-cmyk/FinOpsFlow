
from pathlib import Path
import pandas as pd


def convert_to_parquet(df, output_path):

    output_path = Path(output_path)

    # Create the output folder if it doesn't exist
    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Convert DataFrame to Parquet
    df.to_parquet(
        output_path,
        engine="pyarrow",
        index=False
    )

    print("Parquet conversion completed!")
    print(f"File saved at: {output_path}")

    # Verify the saved Parquet file
    parquet_data = pd.read_parquet(
        output_path,
        engine="pyarrow"
    )

    print("\nParquet file verification:")
    print(f"Rows: {parquet_data.shape[0]}")
    print(f"Columns: {parquet_data.shape[1]}")

    return output_path
