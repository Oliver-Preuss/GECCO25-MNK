import os
import pandas as pd
from dotenv import dotenv_values
from pathlib import Path
config = dotenv_values("../../.env")

current_wd = os.getcwd()
exp_dir = config["exp_dir"]
dest_wd = config["dest_wd"]
cluster = config["cluster"].lower() in ['true', '1', 't', 'y', 'yes']

if cluster:
    runs_dir = f"{dest_wd}/validate/test-runs"
    results_dir = f"{dest_wd}/validate"
else:
    runs_dir = f"{current_wd}/validate/test-runs"
    results_dir = f"{current_wd}"

# Get all RDS files in directory
rds_files = [f for f in os.listdir(runs_dir) if f.endswith('.rds')]

# Initialize empty list to store results
results = []

# Read each RDS file and combine results
for rds_file in rds_files:
    print(rds_file)
    # Extract algorithm and instance name from filename
    # Format: ALGORITHM_INSTANCE_SEED.rds
    parts = rds_file.split('_')
    algorithm = parts[0]
    seed = parts[-1].replace('.rds', '')
    instance = '_'.join(parts[1:-1])

    csv_path = os.path.join(runs_dir, rds_file.replace(".rds", "") + ".csv")
    if not os.path.exists(csv_path):
        # Convert RDS to CSV using R script
        os.system(f"Rscript convert_rds_to_csv.R --file {rds_file} --file_path {runs_dir} --algorithm {algorithm} --seed {seed} --instance {instance}")

    # Read the CSV file
    df = pd.read_csv(csv_path)
    results.append(df)


# Combine all results into single dataframe
results_df = pd.concat(results, ignore_index=True)

# Save to CSV
results_df.to_csv(os.path.join(results_dir, "results-valid-test.csv"), index=False)
