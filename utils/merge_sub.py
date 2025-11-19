import pandas as pd
import glob
# List of parts in order
parts = [f"merge/prompt_part_{i}.csv" for i in range(1, 5)]

# Read and concatenate all CSVs
dfs = [pd.read_csv(part) for part in parts]
merged_df = pd.concat(dfs, ignore_index=True)

# Sort by 'id'
merged_df = merged_df.sort_values(by='id')

# Save to a single CSV
merged_df.to_csv("prompt.csv", index=False)

print("Merged CSV saved as prompt.csv")
