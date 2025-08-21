import pickle
import os
import re


def parse_solution_set(output_list):
    measure = {"HV": None, "IGDP": None, "SP": None}
    do_match = False
    for line in output_list:
        line = line.strip()
        print(line)

        if line == "s MEASURES":
            do_match = True
        m = re.match(r"s HV ([\d\.e-]+)", line)
        if do_match and m is not None:
            measure["HV"] = float(m.group(1))
        m = re.match(r"s HVN ([\d\.e-]+)", line)
        if do_match and m is not None:
            measure["HVN"] = float(m.group(1))
        m = re.match(r"s IGD ([\d\.e-]+)", line)
        if do_match and m is not None:
            measure["IGD"] = float(m.group(1))
        m = re.match(r"s IGDP ([\d\.e-]+)", line)
        if do_match and m is not None:
            measure["IGDP"] = float(m.group(1))
        m = re.match(r"s IGDX ([\d\.e-]+)", line)
        if do_match and m is not None:
            measure["IGDX"] = float(m.group(1))

    # if measure["HV"] is None:
    #     status = "CRASHED"
    #     measure["HV"] = 0
    #     measure["HVN"] = 0
    #     measure["IGD"] = 2 ** 32 - 1
    #     measure["IGDP"] = 2 ** 32 - 1
    #     measure["IGDX"] = 2 ** 32 - 1
    return measure


if __name__ == "__main__":
    with open("../../../configure/SMAC-HVN_MOEAD_MNK_none/0_0.pickle", "rb") as f:
        scenario = pickle.load(f)

    config = scenario["run_result"]["incumbent"]
    params = ""

    for param, value in config.items():
        params += f' --{param} {value}'


    command = f'Rscript algorithm.R {params}'
    print(command)
    output_list = os.popen(command).readlines()
    print(parse_solution_set(output_list))
