import pandas as pd
import pickle
import json

df1 = pd.read_csv("results-valid-train.csv")
df2 = pd.read_csv("results-valid-train1.csv")
df2.rename(columns={"instance": "instance_id"}, inplace=True)
df2.rename(columns={"config_id": "config_seed"}, inplace=True)


df = pd.concat([df1, df2])
df["HV"] = abs(df["HV"])
print(df)
df.sample(20).head(20)

# Loop over unique algorithms
best_config_ids = {}
for algorithm in df["algorithm"].unique():
    print(f"\nAnalyzing {algorithm}:")

    # Filter data for current algorithm
    df_alg = df[df["algorithm"] == algorithm]

    # Group by instance_id, config_seed and validation_seed to get mean HV
    # Group by config_seed, instance_id and validation_seed to compare HV
    df_grouped = df_alg.groupby(["config_seed", "instance_id", "validation_seed"])["HV"].mean()

    # For each instance and validation seed combo, find best config_seed
    best_configs = {}
    for (instance, val_seed), group in df_grouped.groupby(level=[1, 2]):
        best_config = group.idxmax()[0]  # Get config_seed of max HV
        if best_config not in best_configs:
            best_configs[best_config] = 0
        best_configs[best_config] += 1

    print("\nNumber of times each config_seed was best:")
    best_config = None
    best_count = 0
    for config, count in sorted(best_configs.items(), key=lambda x: x[1], reverse=True):
        print(f"Config seed {config}: {count} times")
        if count > best_count:
            best_count = count
            best_config = config

    best_config_ids[algorithm] = best_config


best_config_ids = {}
for algorithm in df["algorithm"].unique():
    print(f"\n{algorithm}:")
    df_alg = df[df["algorithm"] == algorithm]
    df_grouped = df_alg.groupby(["algorithm", "config_seed", "instance_id"]).agg({"HV": "mean"})
    idx = df_grouped.unstack()["HV"].idxmax()
    counts = pd.value_counts(idx)
    best_config = counts.index[0]
    print(f"Best config seed: {best_config[1]} (used {counts[0]} times)")
    best_config_ids[algorithm] = best_config[1]


incumbent_configs = {}
for algorithm in best_config_ids.keys():
    with open(f"configs/{algorithm}/{best_config_ids[algorithm]}.pkl", "rb") as f:
        config = pickle.load(f)
        print(algorithm, config)
        incumbent_configs[algorithm] = config


with open("incumbent_configs.json", "w") as f:
    json.dump(incumbent_configs, f)


import shutil

# Copy incumbent_configs.json to 03_2-test-runs folder
shutil.copy("incumbent_configs.json", "../03_2-test-runs/incumbent_configs.json")
