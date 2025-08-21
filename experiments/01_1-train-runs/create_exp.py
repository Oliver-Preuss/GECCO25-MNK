import os
import pickle
import json
from dotenv import dotenv_values
from pathlib import Path
config = dotenv_values("../../.env")

current_wd = os.getcwd()
exp_dir = config["exp_dir"]
dest_wd = config["dest_wd"]
cluster = config["cluster"].lower() in ['true', '1', 't', 'y', 'yes']

if cluster:
    logs_path = os.path.join(dest_wd, "logs/train-runs")
    results_path = os.path.join(dest_wd, "validate/train-runs")
    instances_path = os.path.join(current_wd, "instances_train")
else:
    logs_path = os.path.join(current_wd, "logs/train-runs")
    results_path = os.path.join(current_wd, "validate/train-runs")
    instances_path = os.path.join(current_wd, "instances_train")

Path(logs_path).mkdir(parents=True, exist_ok=True)
Path(results_path).mkdir(parents=True, exist_ok=True)

config_path = current_wd + "/configs"

algorithms = ["SMS-EMOA", "MOEAD", "NSGA-II", "OmniOptimizer", "IPLS", "GSEMO"]
algorithms = ["SMS-EMOA"]
seeds = [i for i in range(1, 21)]
instances = os.listdir("instances_train")

budget = 250000

algo_calls = []
for algorithm in algorithms:
    configs = os.listdir(f"{config_path}/{algorithm}")
    for run_id in configs:
        # Extract number from config_id by removing .pkl extension
        with open(f"{config_path}/{algorithm}/{run_id}", "rb") as f:
            config = pickle.load(f)

        config_str = json.dumps(config)

        run_id = run_id.replace(".pkl", "")
        for instance in instances:
            for seed in seeds:
                if os.path.exists(f"{results_path}/{algorithm}_{instance}_seed-{seed}_config-{run_id}.rds"):
                    continue
                algo_call = f"{algorithm}.R --instance {instance} --instances_path {instances_path} --budget {budget} --seed {seed} --results_path {results_path} --config_id {run_id}"
                for key, value in config.items():
                    algo_call += f" --{key} {value}"
                algo_calls.append(algo_call)

print(len(algo_calls))

from sbatch_job_creator import create_jobs

create_jobs(
    fn_calls=algo_calls,
    file_name="MNK-train-runs",
    logs_path=logs_path,
    script_call="Rscript",
    PARTITION="normal",
    TIMELIMIT="05:00:00",
    job_array_length=1800,
    NODES=1,
    NTASKS=1,
    cpus_per_task=1,
    mem=1,
    mail_type="FAIL",
    mail_user="oliver.preuss@uni-paderborn.de",
)
