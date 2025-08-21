import json
import os
import re
from pathlib import Path
import pickle

result_path = "../03-configuration-small/configure"

Path("configs").mkdir(parents=True, exist_ok=True)


algorithm_scenarios = os.listdir(result_path)

results = []

for algorithm_scenario in algorithm_scenarios:
    algorithm = re.search(r"MOEAD|NSGA-II|OmniOptimizer|SMS-EMOA|IPLS|GSEMO", algorithm_scenario)[0]
    print(algorithm)
    Path(f"configs/{algorithm}").mkdir(parents=True, exist_ok=True)
    runs = os.listdir(f"{result_path}/{algorithm_scenario}/{algorithm}")
    for run in runs:
        with open(f"{result_path}/{algorithm_scenario}/{algorithm}/{run}/intensifier.json", "r") as f:
            intensifier = json.load(f)
        incumbent_id = intensifier["incumbent_ids"][0]

        with open(f"{result_path}/{algorithm_scenario}/{algorithm}/{run}/runhistory.json", "r") as f:
            run_history = json.load(f)

        incumbent_config = run_history["configs"][str(incumbent_id)]

        with open(f"configs/{algorithm}/{run}.pkl", "wb") as f:
            pickle.dump(incumbent_config, f)

        print(incumbent_config)
