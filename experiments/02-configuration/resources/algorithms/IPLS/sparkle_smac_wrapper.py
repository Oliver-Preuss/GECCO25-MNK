#!/usr/bin/env python3
# -*- coding: UTF-8 -*-

import os
import sys
import time
import tempfile
import json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

from utils import *

# Exemplary manual call
# ./sparkle_smac_wrapper.py ../../instances_train/NK_n_50_k_1_random_inst_0_NK_n_50_k_1_random_inst_1 dummy 3 10 123 -p_mut_p 0.03

if __name__ == "__main__":
    assert (len(sys.argv) >= 6)

    # Argument parsing
    instance = sys.argv[1]
    specifics = sys.argv[2]  # not used
    cutoff_time = int(float(sys.argv[3]) + 1)
    run_length = int(sys.argv[4])  # not used
    seed = int(sys.argv[5])
    params = sys.argv[6:]
    print(params)

    # Constants
    solver_binary = r'./algorithm.R'

    # Build command
    print(len(params))
    assert (len(params) % 2 == 0)  # require even number of parameters
    paramstring = build_param_string(params)

    command = f"Rscript {solver_binary} --instance {instance} --seed {seed} --budget 250000 {paramstring}"
    print(command)

    # get output
    start_time = time.time()
    output_list = os.popen(command).readlines()
    end_time = time.time()
    run_time = end_time - start_time  # Wallclock time

    # parse output
    measures = parse_solution_set(output_list)
    status = "SUCCESS"
    if measures["HV"] is None:
        status = "CRASHED"
        measures["HV"] = 0
        measures["HVN"] = 0
        measures["IGD"] = 2 ** 32 - 1
        measures["IGDP"] = 2 ** 32 - 1
        measures["IGDX"] = 2 ** 32 - 1
    target = "HV"

    # Create temporary file to write results to
    _, result_path = tempfile.mkstemp(text=True)
    results = {
        "status": status,
        "runtime": run_time,
        "objectives": measures,
        "seed": seed,
        "command": command,
    }
    with open(result_path, "w") as fh:
        json.dump(results, fh)
        fh.close()
    print(f"RESULT JSON FILE AT: {result_path}")

    # TARGET-REPLACE
    result_line = "Result for SMAC: {}, {}, 0, {}, {}".format(status, run_time, measures[target], seed)
    print(result_line)

    with open("log.txt", "a") as f:
        f.write("\n")
        f.write(command)
        f.write("\n")
        f.write(result_line)
        f.write("\n\n")
