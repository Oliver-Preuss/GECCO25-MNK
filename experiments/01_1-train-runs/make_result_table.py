#!/usr/bin/env python3
import os
import pandas as pd
import joblib
import re
import json

#  configuration_id, seed, function_id


def get_instance_data():
    instances = []

    with open(f'../03-configuration-small/benchmark_order.json', "r") as f:
        instance_dict = json.load(f)

    for key, instance_data in instance_dict.items():
        instance = re.search(r"NK_n.*", instance_data)[0]
        k1 = re.findall(r"k_[0-9]", instance)[0]
        k1 = re.search(r"[0-9]", k1)[0]
        k2 = re.findall(r"k_[0-9]", instance)[1]
        k2 = re.search(r"[0-9]", k2)[0]
        inst1 = re.findall(r"inst_[0-9]+", instance)[0]
        inst1 = re.search(r"[0-9]+", inst1)[0]
        inst2 = re.findall(r"inst_[0-9]+", instance)[1]
        inst2 = re.search(r"[0-9]+", inst2)[0]
        instances.append({"k1": k1, "k2": k2, "inst1": inst1, "inst2": inst2})

    return instances


def make_result_table():
    instances = get_instance_data()

    from dotenv import dotenv_values
    config = dotenv_values("../../.env")
    exp_dir = config["exp_dir"]
    dest_wd = config["dest_wd"]
    config_dir = f"{dest_wd}/configure"
    output_dir = f"{dest_wd}/validate/"

    print(os.listdir(output_dir))
    scenarios = [scenario for scenario in os.listdir(output_dir)]
    scenarios = [scenario for scenario in scenarios if scenario != ".DS_Store"]
    scenarios = [scenario for scenario in scenarios if scenario != "test-runs"]
    scenarios = [scenario for scenario in scenarios if scenario != "train-runs"]

    print(scenarios)

    results = []
    for scenario in scenarios:
        if scenario == ".DS_Store":
            continue
        try:
            configurator = re.search(r'MO-SMAC|default|SMAC-HV|SMAC-HVN|SMAC-SPD|SMAC-IGDX|MO-ParamILS', scenario)[0]
            algorithm = re.search(r'_[a-zA-Z-]*_', scenario)[0][1:-1]
            fold_type = re.search(r'none|10-fold', scenario)[0]
        except:
            continue
        print(f'\tconfigurator: {configurator}')
        print(f'\tfold_type: {fold_type}')
        print(f'\t{algorithm}')

        for function_run in [p for p in os.listdir(f'{output_dir}/{scenario}')]:
            if function_run == ".DS_Store":
                continue

            config_seed = re.search(r'\d*_', function_run)[0][:-1]
            fold_id = re.search(r'_\d*_', function_run)[0][1:-1]
            instance_id = int(re.search(r'_\d*\.', function_run)[0][1:-1])
            result = joblib.load(f'{output_dir}/{scenario}/{function_run}')

            config_incumbent = joblib.load(f'{config_dir}/{scenario}/{config_seed}_{fold_id}.pickle')["run_result"]["incumbent"]
            config_incumbent_id = result["run_result"]["incumbent"].index(config_incumbent)

            config_incumbent_trajectory = result["run_result"]["incumbent"]
            run_result = result["run_result"]["run_result"]

            k1 = int(instances[instance_id]["k1"])
            k2 = int(instances[instance_id]["k2"])

            T = k1 + k2
            D = k2 - k1

            inst1 = instances[instance_id]["inst1"]
            inst2 = instances[instance_id]["inst2"]

            instance = f'NK_n_50_k_{k1}_random_inst_{inst1}_NK_n_50_k_{k2}_random_inst_{inst2}'

            for configID_validationSEED, metrics in run_result.items():
                config_id = configID_validationSEED[0]
                validation_seed = configID_validationSEED[1]

                HV = metrics

                results.append({"configurator": configurator,
                                "algorithm": algorithm,
                                "config_seed": config_seed,
                                "fold_id": fold_id,
                                "fold_type": fold_type,
                                "config_id": config_id,
                                "instance_id": instance_id,
                                "instance": instance,
                                "k1": k1,
                                "k2": k2,
                                "D": D,
                                "T": T,
                                "inst1": inst1,
                                "inst2": inst2,
                                "validation_seed": validation_seed,
                                "incumbent": config_id == config_incumbent_id,
                                "HV": HV,
                                "config": dict(config_incumbent_trajectory[config_id])})

    df = pd.DataFrame(results)
    df.to_csv(f'{dest_wd}/validate/results-valid-train.csv', index=False)


if __name__ == "__main__":
    # with Pool(2) as p:
    #     p.map(make_result_table, ["train", "valid"])

    make_result_table()
    # make_result_table("valid")
