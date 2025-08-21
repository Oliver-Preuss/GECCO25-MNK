import subprocess
from pathlib import Path
import copy
import re
import numpy as np
import ConfigSpace
import json
import os

from .base import ExpScenario


# MOEA algorithms

class AlgoRunner:

    def __init__(self, wrapper: Path):
        self.wrapper: Path = wrapper
        self.objectives = ["HV"]

    def run_ta(self, configuration, instance, seed):
        # Prepare command string
        pwd = os.getcwd()
        os.chdir(self.wrapper.parent)

        cmd = [f"./{self.wrapper.name}"]
        cmd += [instance, "0", "0", "0", str(seed)]
        if isinstance(configuration, dict):
            for k, v in configuration.items():
                cmd += [f"-{k}", f"{v}"]
        else:
            for k, v in configuration.get_dictionary().items():
                cmd += [f"-{k}", f"{v}"]

        # Run wrapper
        print(" ".join(cmd))
        output = subprocess.run(cmd, capture_output=True).stdout.decode('unicode_escape')
        print(f"{type(output)=}")
        # print(f"{output=}")
        # print(output)

        # Parse output
        results = None
        for line in output.split("\n"):
            m = re.search(r"RESULT JSON FILE AT: (.+)", line)
            if m is None:
                continue

            results_path = Path(m.group(1))
            with open(results_path, "r") as fh:
                results = json.load(fh)
            results_path.unlink()
            break

        if results is None:
            # Crash
            return None

        for k in self.objectives:
            if results["objectives"][k] is None:
                # Crash
                return None

        os.chdir(pwd)

        print(f"{results}")
        if len(self.objectives) == 1:
            return results["objectives"][self.objectives[0]]

        return {k: results["objectives"][k] for k in self.objectives}


def _MOEA_base(algoName: str):
    ta_dir = Path(f"resources/algorithms/{algoName}/")

    ta_wrapper = ta_dir.joinpath("sparkle_smac_wrapper.py").absolute()
    ta_class = AlgoRunner(wrapper=ta_wrapper)
    cs_file = list(ta_dir.glob("*.pcs"))[0].absolute()
    print(ta_wrapper, cs_file)

    scenario = ExpScenario(algoName,
                           objectives=[
                               {"name": "HV", "cost_for_crash": float(2 ** 32)}
                           ],
                           ta=ta_class.run_ta,
                           ta_class=ta_class,
                           cs=str(cs_file),
                           deterministic=True,
                           cutoff=None,
                           runcount_limit=5000,
                           #    wallclock_limit=600000
                           )

    return scenario


def HIGAMO():
    return _MOEA_base("higamo")


def MOEAD():
    return _MOEA_base("MOEAD")


def MOGSA():
    return _MOEA_base("MOGSA")


def MOLE():
    return _MOEA_base("MOLE")


def NSGAII():
    return _MOEA_base("NSGA-II")


def OmniOptimizer():
    return _MOEA_base("OmniOptimizer")


def SMSEMOA():
    return _MOEA_base("SMS-EMOA")


def IPLS():
    return _MOEA_base("IPLS")


def GSEMO():
    return _MOEA_base("GSEMO")
