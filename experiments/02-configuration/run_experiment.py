#!/usr/bin/env python
from __future__ import annotations

import json
import pathlib
from abc import ABC
import itertools
import argparse
import os
import pickle
import subprocess
import yaml
from pathlib import Path
import logging
import time
import tempfile
import copy
import uuid
import pandas as pd
import numpy as np
import logging
import shutil

# local imports

import configurators
import scenarios


class Action(ABC):

    def __init__(self,
                 name: str,
                 fn: callable,
                 callback: callable = None,
                 dependency: list | str = None,
                 reduce: list = None,
                 reduce_fn: callable = None,
                 expand: list = None,
                 expand_fn: callable = None,
                 chunk_size: int = 1,
                 check_complete: callable = None
                 ):
        self.name = name
        self.fn = fn
        self.callback = callback
        self.dependency = dependency if dependency is not None else []
        if not isinstance(self.dependency, list):
            self.dependency = [self.dependency]
        self.reduce = reduce if reduce is not None else []
        self.reduce_fn = reduce_fn
        self.expand = expand if expand is not None else []
        self.expand_fn = expand_fn
        self.chunk_size = chunk_size
        self.check_complete = check_complete

    def __str__(self):
        return self.name


class Experiment(ABC):

    def __init__(self, experiment_space: dict, action_space: dict, pipelines: dict = None):
        self.experiment_space = experiment_space
        self.action_space = action_space
        self.pipelines = pipelines

        self.args = None

        self.main()

    # MAIN
    def main(self):
        self.args = self._parse_arguments()

        if self.args.modus is None:
            raise ValueError("Unknown experimental action!")

        modus = self.args.modus
        if modus == "launch":
            self.launch()
        elif modus == "run":
            self.run()
        elif modus == "pipeline":
            self.pipeline()

    def _parse_arguments(self):
        parser = argparse.ArgumentParser(
            prog="Experiment Controller",
            description="Generate, launch, validate and analyse experiments"
        )

        parser.add_argument("-c", "--config", default="config.yaml")

        parser.add_argument("-d", "--expdir",
                            required=False,
                            default=None,
                            help="Base directory to store the experimental scripts in",
                            type=Path)

        parser.add_argument("-t", "--targetdir",
                            required=False,
                            default=None,
                            help="Base directory to store results of an experiment in",
                            type=Path)

        parser.add_argument("--sbatch", required=False, nargs=2, action="append", dest="sbatch_args", default=[])

        parser.add_argument("--sbatch-array-limit", required=False, type=int, dest="sbatch_array_limit")

        parser.add_argument("-n", "--name",
                            default=None,
                            required=False,
                            help="Name of the experiment",
                            )

        parser.add_argument("-a", "--action",
                            default=list(self.action_space.keys())[0],
                            choices=self.action_space.keys(),
                            help="Available actions",
                            dest="action")

        parser.set_defaults(dummy=True)
        parser.add_argument("--dummy", action="store_false")

        subparsers = parser.add_subparsers(
            help="The experiment modus: [launch, run]",
            dest="modus"
        )

        launch_parser = subparsers.add_parser("launch")
        run_parser = subparsers.add_parser("run")

        launch_parser.set_defaults(repair=False)
        launch_parser.add_argument("-r", "--replace",
                                   help="Replace existing results. TODO implement", action="store_true")

        launch_parser.set_defaults(repair=False)
        launch_parser.add_argument("-f", "--repair",
                                   help="Repair failed results", action="store_true")

        launch_parser.set_defaults(runlocal=False)
        launch_parser.add_argument("--local", action="store_true", dest="runlocal")

        for action_key, action in self.action_space.items():
            if len(action.expand) > 0:
                print(action)
                for argument in action.expand:
                    print(f"Adding the expand argument '{self.get_action_argument_name(action_key, argument)}'")
                    launch_parser.add_argument(f"--{self.get_action_argument_name(action_key, argument)}",
                                               required=False,  # Check after parsing if is needed
                                               action="append",
                                               nargs="+",
                                               default=[]
                                               )

                    run_parser.add_argument(f"--{self.get_action_argument_name(action_key, argument)}",
                                            required=False,  # Check after parsing if is needed
                                            default=None,
                                            )

        # # validation specific arguments
        # run_parser.add_argument("--instance", type=int, default=-1, dest="validation_instance_id", required=False)
        # run_parser.add_argument("--configuration", type=int, default=-1, dest="validation_config_id", required=False)

        for key, options in self.experiment_space.items():
            option_names = [str(o) for o in options]
            launch_parser.add_argument(f"--{key}", required=False, action="append", nargs="+", default=[],
                                       choices=option_names)
            run_parser.add_argument(f"--{key}", required=False,
                                    choices=option_names)  # TODO check required args for action

        args = parser.parse_args()
        action = self.action_space[args.action]

        if args.modus == "launch":
            for key, options in self.experiment_space.items():
                if not hasattr(args, key) or len(getattr(args, key)) == 0:
                    # All options
                    option_names = [str(o) for o in options]
                    setattr(args, key, option_names)
                elif isinstance(getattr(args, key), list):
                    option_names = []
                    for opt in getattr(args, key):
                        if isinstance(opt, str):
                            option_names.append(opt)
                        elif isinstance(opt, list):
                            option_names += opt
                    setattr(args, key, option_names)

            if len(action.expand) > 0:
                for argument in action.expand:
                    key = self.get_action_argument_name(args.action, argument)
                    if not hasattr(args, key):
                        continue
                    if isinstance(getattr(args, key), list):
                        option_names = []
                        for opt in getattr(args, key):
                            if isinstance(opt, str):
                                option_names.append(opt)
                            elif isinstance(opt, list):
                                option_names += opt
                        setattr(args, key, option_names)
                        if len(option_names) == 0:
                            delattr(args, key)

        print(args)

        # Configuration file
        if hasattr(args, "config"):
            config_file = Path(args.config)
            if config_file.exists():
                config = yaml.safe_load(config_file.read_text())
                for key, value in config.items():
                    if key == "sbatch":
                        print(config["sbatch"])
                        sbatchkeys = [a[0] for a in args.sbatch_args]
                        for sbatchkey, sbatchval in value.items():
                            if sbatchkey not in sbatchkeys:
                                logging.info(f"Read sbatch value for {sbatchkey}={sbatchval} from config file.")
                                args.sbatch_args.append((sbatchkey, sbatchval))
                    else:
                        if not hasattr(args, key) or getattr(args, key) is None:
                            logging.info(f"Read value for {key} from config file.")
                            setattr(args, key, value)

        # Set defaults if they are not set by now
        if args.expdir is None:
            args.expdir = "./output"
        args.expdir = Path(args.expdir)
        if args.targetdir is None:
            args.targetdir = "./results"
        args.targetdir = Path(args.targetdir)

        # Expand name with experiment settings
        basename = "" if args.name is None else args.name
        nameargs = [basename, args.modus, args.action]
        for key in self.experiment_space.keys():
            if key in action.reduce:
                continue
            if args.modus == "launch":
                if len(getattr(args, key)) == 1:
                    nameargs.append(getattr(args, key)[0])
                elif len(getattr(args, key)) == len(self.experiment_space[key]):
                    nameargs.append("all")
                else:
                    nameargs.append("multiple")
            elif args.modus == "run":
                nameargs.append(getattr(args, key))
        print(args.name)

        # Check if action arguments are met
        if args.modus == "run" and len(action.expand) > 0:
            for argument in action.expand:
                if not hasattr(args, self.get_action_argument_name(args.action, argument)):
                    raise ValueError(
                        f"action argument '{self.get_action_argument_name(args.action, argument)}' missing. Aborting run!")

        print(f"{args=}")

        return args

    # HELPER FUNCTIONS
    def get_action(self, action=None) -> Action:
        action = self.args.action if action is None else action
        return self.action_space[action]

    def _get_dir(self, directory: Path, action: str = None):
        action = self.args.action if action is None else action
        return directory.joinpath(f"{action}/")

    def get_expdir(self, action: str = None):
        return self._get_dir(self.args.expdir, action)

    def get_targetdir(self, action: str = None):
        return self._get_dir(self.args.targetdir, action)

    def get_action_argument_name(self, action: str, argument: str):
        return f"{action}_{argument}"

    def get_exp_run_name(self, **kwargs):
        # Make sure each option is in the kwargs
        # TODO assert that the experiment uses the string representation
        exp_name = []
        for key, item in kwargs.items():
            if key not in self.experiment_space.keys():
                raise ValueError(f"{key} not in experiment space!")
            exp_name.append(str(item).replace("_", "-"))
        exp_name = "_".join(exp_name)
        return exp_name

    def get_actual_experiment(self, experiment_string: dict) -> dict:
        """ Returns the experiment space objects from their names """
        experiment = {}
        for key, string_val in experiment_string.items():
            # print(f"{key=}, {string_val=}")
            option_names = [str(o) for o in self.experiment_space[key]]
            value_index = option_names.index(string_val)
            if isinstance(self.experiment_space[key], dict):
                experiment[key] = list(self.experiment_space[key].values())[value_index]
            else:
                experiment[key] = self.experiment_space[key][value_index]
        return experiment

    def get_experiment_string(self, experiment: dict) -> dict:
        experiment_string = {}
        for key, val in experiment.items():
            option_names = [str(o) for o in self.experiment_space[key]]
            # value_index = option_names.index(string_val)
            if isinstance(self.experiment_space[key], dict):
                for k, v in self.experiment_space[key].items():
                    if v == val:
                        experiment_string[key] = k
                        break
                # experiment_string[key] = list(self.experiment_space[key].values())[value_index]
            else:
                experiment_string[key] = str(experiment[key])
        return experiment_string

    def save_result(self, result: dict, experiment: dict, **expand_arguments):
        result = {
            "experiment": {k: str(v) for k, v in experiment.items()},
            "run_result": result,
            "action": self.args.action,
            "timestamp": time.time()
        }

        if len(expand_arguments) == 0:
            # Save in pickle
            result_file = self.get_targetdir().joinpath(f"{self.get_exp_run_name(**experiment)}.pickle")
        else:
            result["expand_arguments"] = expand_arguments
            # Directory
            result_dir = self.get_targetdir().joinpath(f"{self.get_exp_run_name(**experiment)}/")
            result_dir.mkdir(parents=True, exist_ok=True)
            filename = "_".join([str(v) for v in expand_arguments.values()])
            filename = f"{filename}.pickle"
            result_file = result_dir.joinpath(filename)

        print(f"Writing results to {result_file.absolute()}")
        with open(result_file, "wb") as fh:
            pickle.dump(result, fh, protocol=5)
        print(f"> written to file complete... : {result_file.exists()=}")

    def get_result(self, experiment: dict, action: str, **expand_args):
        action = self.get_action(action)
        experiment_string = self.get_experiment_string(experiment)
        exp_name = self.get_exp_run_name(**experiment_string)
        print(f"{experiment=}")
        print(f"{experiment_string=}")
        print(f"{exp_name=}")

        if len(expand_args) > 0:
            expand_args = {k: v if isinstance(v, list) else list(v) for k, v in expand_args.items()}

        if len(action.expand) == 0:
            # Get pickle
            result_file = self.get_targetdir(action.name).joinpath(f"{exp_name}.pickle")
            if not result_file.exists():
                message = f"File '{result_file}' does not exist. Please launch the action {action.name} on {exp_name} first."
                raise FileExistsError(message)
            with open(result_file, "rb") as fh:
                result = pickle.load(fh)

            # Legacy
            if "run_result" not in result.keys():
                result = {
                    "experiment": {k: str(v) for k, v in experiment.items()},
                    "run_result": result,
                    "action": action,
                }
            return result
        else:
            result_dir = self.get_targetdir(action.name).joinpath(f"{exp_name}/")
            if not result_dir.exists():
                message = f"Directory '{result_dir}' does not exist. Please launch the action {action.name} on {exp_name} first."
                raise FileExistsError(message)
            result = None
            for result_file in result_dir.iterdir():
                with open(result_file, "rb") as fh:
                    res = pickle.load(fh)

                if len(expand_args) > 0:
                    rea = res["expand_arguments"]
                    if not all([str(rea[k]) in expand_args[k] for k in rea.keys() if k in expand_args.keys()]):
                        continue

                if result is None:
                    result = copy.copy(res)
                    result["expand_arguments"] = list(result["expand_arguments"].keys())
                    result["run_result"] = {}

                result["run_result"][tuple(res["expand_arguments"].items())] = res["run_result"]

            # TODO check if all expand options are in
            # for expand_arguments in action.expand_fn(experiment, self):
            #     result_file = result_dir.joinpath("_".join([str(v) for v in expand_arguments.values()]))
            print(result)

            return result

    # Actions
    def launch(self):
        """Launches the execution of a series of experiments"""
        args = self.args
        print("Launch experiment!!")

        combinations = []
        experiment_space_keys = []
        reduce_combinations = {}
        for key in self.experiment_space.keys():
            # if "reduce" in self.get_action().keys():
            if len(self.get_action().reduce) > 0:
                if key in self.get_action().reduce:
                    reduce_combinations[key] = getattr(args, f"{key}")
                    continue
            combinations.append(getattr(args, key))
            experiment_space_keys.append(key)

        print(f"{combinations=}")
        print(f"{reduce_combinations=}")

        action = self.get_action()

        # Filter
        kwarg_filter = {}
        for arg in action.expand:
            expand_key = self.get_action_argument_name(str(action), arg)
            if hasattr(args, expand_key):
                kwarg_filter[arg] = getattr(args, expand_key)

        possible_runs = 0
        actual_runs = 0

        # Argument lines
        run_arguments = []
        for run in itertools.product(*combinations):
            run_args = " ".join([f"--{k} {v}" for k, v in zip(experiment_space_keys, run)])
            # TODO Add inquiry data and expand on the combinations
            # if "inquiry" in self.action_space[args.action].keys():

            # TODO Add constraints to the experimental space
            experiment = {k: v for k, v in zip(experiment_space_keys, run)}
            experiment = self.get_actual_experiment(experiment)

            # Clear previous results
            print(f"{run=}")
            if len(action.expand) > 0:
                # Remove dir if exists
                # TODO remove only expand field
                result_dir = self.get_targetdir().joinpath(f"{self.get_exp_run_name(**experiment)}/")
                print(f"> {result_dir=}")
                kwargs_runs = action.expand_fn(experiment, self)
                for kwarg_run in kwargs_runs:
                    if not all(
                            [str(v) in kwarg_filter[k] for k, v in zip(action.expand, kwarg_run) if k in kwarg_filter]):
                        continue

                    possible_runs += 1

                    if result_dir.exists():
                        filename = "_".join([str(v) for v in kwarg_run])
                        filename = f"{filename}.pickle"
                        result_file = result_dir.joinpath(filename)
                        if args.repair and action.check_complete is not None and result_file.exists():
                            with open(str(result_file), "rb") as fh:
                                result = pickle.load(fh)
                                if action.check_complete(result["run_result"]):
                                    continue
                                else:
                                    print(f"Incomplete results found in {result_file}")
                        elif args.repair and result_file.exists():
                            # If there is no check only queue missing files
                            continue

                        if args.dummy and result_file.exists():
                            print(f"Removing {result_file}")
                            result_file.unlink(missing_ok=True)

                    kwarg_args = " ".join([f"--{self.get_action_argument_name(args.action, k)} {v}" for k, v in
                                           zip(action.expand, kwarg_run)])
                    run_arguments.append(f"{run_args} {kwarg_args}")
                    actual_runs += 1
            else:
                possible_runs += 1
                # Remove file if exists
                result_file = self.get_targetdir().joinpath(f"{self.get_exp_run_name(**experiment)}.pickle")
                if result_file.exists():
                    if args.repair and action.check_complete is not None:
                        print(f"Checking {result_file}")
                        with open(str(result_file), "rb") as fh:
                            result = pickle.load(fh)
                            if action.check_complete(result["run_result"]):
                                print("> File is incomplete!")
                                continue
                    if args.dummy:
                        print(f"Removing {result_file}")
                        result_file.unlink()
                run_arguments.append(run_args)
                actual_runs += 1

            # if len(action.expand) > 0:
            #     experiment = self.get_actual_experiment(experiment)
            #     # TODO make nicer:
            #     # experiment_name = self.get_exp_run_name(**experiment)
            #     # setattr(args, "experiment_name", experiment_name)
            #     #
            #     # if len(reduce_combinations) == 0:
            #     #     experiment = self.get_actual_experiment(experiment)
            #     # else:
            #     #     experiments = []
            #     #     for reduce_runs in itertools.product(*reduce_combinations.values()):
            #     #         for rkey, rval in zip(reduce_combinations.keys(), reduce_runs):
            #     #             experiment[rkey] = rval
            #     #
            #     #         experiments.append(self.get_actual_experiment(experiment))
            #     #     experiment = experiments
            #
            #     kwargs_runs = action.expand_fn(experiment, self)
            #
            #     for kwarg_run in kwargs_runs:
            #         if not all([str(v) in kwarg_filter[k] for k, v in zip(action.expand, kwarg_run) if k in kwarg_filter]):
            #             continue
            #         kwarg_args = " ".join([f"--{self.get_action_argument_name(args.action, k)} {v}" for k, v in zip(action.expand, kwarg_run)])
            #         run_arguments.append(f"{run_args} {kwarg_args}")
            # else:
            #     run_arguments.append(run_args)

        print(f"Total number of independent runs={len(run_arguments)}")

        # Create dest dir
        exp_dir_path = Path(args.expdir).joinpath(args.action)
        exp_dir_path.mkdir(parents=True, exist_ok=True)

        # Create target dir
        target_dir_path = Path(args.targetdir).joinpath(args.action)
        target_dir_path.mkdir(parents=True, exist_ok=True)

        log_dir_path = Path(args.logdir).joinpath(args.action)
        log_dir_path.mkdir(parents=True, exist_ok=True)

        chunksize = 1800
        chunkid = 0
        timestamp = int(time.time())
        while chunkid * chunksize < len(run_arguments):

            # Create file
            launch_name = f"launch_{args.name}.sh"
            launch_name = f"launch_{uuid.uuid4().hex}.sh"
            launch_name = f"launch_{timestamp}_{chunkid}.sh"

            chunk_start = chunkid * chunksize
            chunk_end = min(chunk_start + chunksize - 1, len(run_arguments) - 1)
            print(chunk_start, chunk_end)

            # SLURM lines
            sbatch_args = []
            sbatch_args.append(f"--job-name=exp_{args.name}_{chunkid}")
            for sbatchkey, sbatchval in args.sbatch_args:
                sbatch_args.append(f"--{sbatchkey}={sbatchval}")
            logoutput = log_dir_path.joinpath(f"{args.name}_{chunkid}_%a.out")
            sbatch_args.append(f"--output={logoutput}")
            sbatch_args.append(f"--array=0-{chunk_end - chunk_start}")
            if hasattr(args, "sbatch_array_limit"):
                sbatch_args[-1] += f"%{args.sbatch_array_limit}"

            # Pulling it all together
            script = ["#!/usr/bin/bash"]
            script += [f"#SBATCH {line}" for line in sbatch_args]
            script.append("")
            print(script)
            script.append("experiment=( \"" + "\" \\\n\"".join(run_arguments[chunk_start:chunk_end + 1]) + "\" )")
            script.append("")
            pass_args_on = f"--name {args.name} --expdir {args.expdir} --targetdir {args.targetdir} --config {args.config}"
            script.append(
                f"python3 ./run_experiment.py --action {args.action} {pass_args_on} run ${{experiment[$SLURM_ARRAY_TASK_ID]}}")
            if len(run_arguments) > chunk_end + 1:
                script.append("")
                script.append(f"if [[ \"$SLURM_ARRAY_TASK_ID\" -eq {chunk_end - chunk_start} ]]\nthen")
                script.append(f"\tsbatch launch_{timestamp}_{chunkid + 1}.sh")
                script.append("fi")

            # TODO save jobids for pipelines
            if args.dummy:
                print(launch_name)
                # Write to file
                with open(launch_name, "w") as fh:
                    fh.write("\n".join(script) + "\n")

                os.chmod(launch_name, 0o755)
                if chunkid == 0:
                    subprocess.run(["sbatch", launch_name])
            else:
                print("\n".join(script))
                print(script[-1][:-35] + run_arguments[-1])

            # print("\n".join(script))
            chunkid += 1
        print(f"There were {possible_runs} possible runs of which {actual_runs} were queued.")

    def run(self):
        """ Runs one specific experiment """
        args = self.args
        action = self.get_action()

        experiment = {k: getattr(args, f"{k}") for k in self.experiment_space.keys() if k not in action.reduce}
        experiment_name = self.get_exp_run_name(**experiment)
        setattr(self.args, "experiment_name", experiment_name)

        # Retrieve experiment
        experiment_labels = experiment
        experiment = self.get_actual_experiment(experiment)

        # TODO retrieve dependency
        # previous_results = {}
        # for dependency in action.dependency:
        #     if len(action.reduce) == 0:
        #         # No reduce
        #
        #     else:
        #         # Reduce

        # Attach action specific arguments
        action_arguments = {}
        action_data = self.action_space[args.action]
        # if "kwargs" in action_data.keys():
        if len(action.expand) > 0:
            for argument in action.expand:
                argument_name = self.get_action_argument_name(action.name, argument)
                if not hasattr(args, argument_name):
                    raise ValueError(f"Expected the argument '{argument_name}'.")
                action_arguments[argument] = getattr(args, argument_name)

        result = action.fn(experiment, self, **action_arguments)

        self.save_result(result, experiment_labels, **action_arguments)

        if action.callback is not None:
            action.callback(experiment, self, **action_arguments)

    def pipeline(self):
        args = self.args
        raise NotImplementedError


if __name__ == "__main__":
    # EXPERIMENTAL SPACE

    # MO configurators
    configurator_list = []
    # configurator_list.append(configurators.Default())
    # configurator_list.append(configurators.MOSMAC())
    # configurator_list.append(configurators.MOParamILS())
    configurator_list.append(configurators.SMAC(objective="HV"))
    # configurator_list.append(configurators.SMAC(objective="HVN"))
    # configurator_list.append(configurators.SMAC(objective="IGDX"))
    # configurator_list.append(configurators.SMAC(objective="SPD"))

    # Algorithms
    algorithms = [
        scenarios.MOEAD(),
        scenarios.NSGAII(),
        scenarios.OmniOptimizer(),
        scenarios.SMSEMOA(),
        scenarios.IPLS(),
        scenarios.GSEMO(),
    ]

    # Benchmarks
    benchmarks = {
        "MNK_train": Path("./resources/instances_train/").absolute().resolve(),
        # "MNK_valid": Path("./resources/instances_valid/").absolute().resolve(),
    }  # Use expand function to get the individual instances

    # Cross-Validation
    # folds = ["none", "lof", "10-fold"]
    folds = ["none"]

    exp_space = {"configurator": configurator_list,
                 "algorithm": algorithms,
                 "benchmark": benchmarks,
                 "foldtype": folds,
                 }

    # Expand sub spaces
    config_runs = list(range(10))
    validation_runs = list(range(20))

    actions = {}

    def configure_action(experiment, expclass: Experiment, seed, fold_id):
        """ Configure a scenario with a seed """

        splits = get_fold_splits(experiment)[int(fold_id)]

        seed = int(seed)

        train_instances = splits[0]
        test_instances = splits[0]

        args = expclass.args
        # Set outdir
        output_dir = expclass.get_expdir().joinpath(f"{args.experiment_name}/")
        # TODO add additional folders for each expand function
        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"{output_dir=}")
        experiment["algorithm"].outputdir = output_dir

        # Set instances
        experiment["algorithm"].instances = train_instances
        experiment["algorithm"].val_instances = train_instances
        experiment["algorithm"].test_instances = test_instances
        # experiment["algorithm"].instance_features = {i: [f"{n}"] for n, i in enumerate(train_instances)}

        experiment["algorithm"].make_scenario(seed=seed)

        scenario = experiment["algorithm"]

        # TEST TA
        # try:
        # result = scenario.ta(scenario.get_cs().get_default_configuration(), scenario.instances[0], 1)
        # print(result)

        pwd = os.getcwd()
        os.chdir(str(output_dir))  # Move to execdir to handle logfiles created in wrappers better...

        result = experiment["configurator"].run(experiment["algorithm"], seed)

        os.chdir(pwd)

        return result

    def get_benchmark_instances(benchmark: Path) -> list[str]:
        """ Helper function that retrieves the list of """
        instances = [str(Path(i).absolute()) for i in benchmark.iterdir()]
        return sorted(instances)

    def get_fold_splits(experiment) -> list[(list, list)]:
        folds = []
        instances = get_benchmark_instances(experiment["benchmark"])
        with open("benchmark_order.json", "w") as fh:
            json.dump({id: inst for id, inst in enumerate(instances)}, fh)
        if experiment["foldtype"] == "lof":
            instances = set(instances)
            for test in instances:
                test = [test]
                train = list(copy.copy(instances).difference(test))
                folds.append((train, test))
        elif experiment["foldtype"] == "10-fold":
            np.random.seed(0)
            splits = np.array_split(np.random.permutation([i for i in range(len(instances))]), 10)
            for split in splits:
                test = [instances[i] for i in split]
                train = list(set(instances).difference(test))
                folds.append((train, test))
            pass
        else:
            folds = [(instances, instances)]
        return folds

    def configure_expand_fn(experiment, expclass: Experiment):
        """ Expand the configuration experiments by means of the folds """
        # TODO fold id instead of splits..
        folds = get_fold_splits(experiment)

        return itertools.product(config_runs, range(len(folds)))

    ##

    def configure_callback(experiment, expclass: Experiment, **expend_kwargs):
        # TODO make more elegant...
        args = expclass.args

        exp_dir_path = args.expdir  # "/".join(exp_dir_path.split("/")[:-1])
        target_dir_path = args.targetdir  # "/".join(target_dir_path.split("/")[:-1])
        pass_args_on = f"./run_experiment.py --name {args.name} --expdir {exp_dir_path} --targetdir {target_dir_path} " \
                       f"--config {args.config} --action validate " \
                       f"launch " \
                       f"--configurator {experiment['configurator']} " \
                       f"--algorithm {experiment['algorithm']} " \
                       f"--benchmark traditional " \
                       f"--foldtype {experiment['foldtype']} " \
                       f"--validate_config_seed {expend_kwargs['seed']} " \
                       f"--validate_fold_id {expend_kwargs['fold_id']}"
        print(pass_args_on)
        # TODO: turned off for now..
        # subprocess.run(pass_args_on.split(" "))

    actions["configure"] = Action("configure",
                                  configure_action,
                                  callback=configure_callback,
                                  expand=["seed", "fold_id"],
                                  expand_fn=configure_expand_fn,
                                  )

    def validate_action(experiment, expclass: Experiment, config_seed, fold_id, instance):
        full_result = expclass.get_result(experiment, "configure", seed=config_seed, fold_id=fold_id)
        result = full_result["run_result"][(("seed", config_seed), ("fold_id", fold_id))]

        if str(experiment["configurator"]) != "default":

            incumbent_config_ids = list(set(itertools.chain(*[i["config_ids"] for i in result["trajectory"]["trajectory"]])))
            incumbent = [result["runhistory"].ids_config[i] for i in incumbent_config_ids]
        else:
            if "incumbent" in result:
                incumbent = result["incumbent"]
            else:
                incumbent = result["trajectory"][-1].incumbent

        incumbent = result["incumbent"]

        if not isinstance(incumbent, list):
            incumbent = [incumbent]

        print(f"{len(incumbent)} configurations found")

        scenario = experiment["algorithm"]

        instances = get_benchmark_instances(experiment["benchmark"])
        print(f"{instances}")
        instance = instances[int(instance)]
        train_split, test_split = get_fold_splits(experiment)[int(fold_id)]

        run_results = {}
        for config_id, configuration in enumerate(incumbent):
            for seed in validation_runs:
                print(config_id, instance, config_id, seed)
                run_result = scenario.ta(configuration, instance, int(seed))
                if run_result is None:
                    run_result = {k: 0 for k in scenario.ta_class.objectives}
                print(f"{run_result}")
                run_results[(config_id, seed)] = run_result

        result = {
            "incumbent": incumbent,
            "run_result": run_results,
            "train": instance in train_split,
            "test": instance in test_split,
        }

        return result

    def validate_check_complete(result: dict) -> bool:
        for key in ["incumbent", "run_result", "train", "test"]:
            if key not in result:
                return False
        if len(result["run_result"]) % len(validation_runs) != 0:
            return False
        return True

    def validate_expand_fn(experiment, expclass: Experiment):
        instances = range(len(get_benchmark_instances(experiment["benchmark"])))
        for config_seed, fold_id in configure_expand_fn(experiment, expclass):
            for instance in instances:
                yield config_seed, fold_id, instance

    actions["validate"] = Action("validate",
                                 validate_action,
                                 expand=["config_seed", "fold_id", "instance"],
                                 expand_fn=validate_expand_fn,
                                 check_complete=validate_check_complete,
                                 )

    # # Expand functions
    # def benchmark_expand_fn(experiment, expclass: Experiment, instance_set: str) -> iter:
    #     """ Retrieves the extra kwargs and add them to the launch """
    #     args = expclass.args
    #
    #     full_result = expclass.get_result(experiment, "configure")
    #     result = full_result["run_result"]
    #
    #     if "incumbent" in result:
    #         incumbent = result["incumbent"]
    #     else:
    #         incumbent = result["trajectory"][-1].incumbent
    #     if not isinstance(incumbent, list):
    #         incumbent = [incumbent]
    #     incumbent = list(range(len(incumbent)))
    #
    #     seeds = [0]
    #
    #     return itertools.product(incumbent, seeds)
    #
    # def validate_expand_fn(experiment, expclass: Experiment) -> iter:
    #     return benchmark_expand_fn(experiment, expclass, "instances_val")
    #
    # def test_expand_fn(experiment, expclass: Experiment) -> iter:
    #     return benchmark_expand_fn(experiment, expclass, "instances_test",)
    #
    # # Run instances
    # def run_action(experiment, expclass: Experiment, configuration, seed, instance_set):
    #     """ Run the target algorithm with a configuration with an instance """
    #     args = expclass.args
    #
    #     # get configuration results pickle
    #     full_result = expclass.get_result(experiment, action="configure")
    #     result = full_result["run_result"]
    #
    #     if "incumbent" in result:
    #         incumbent = result["incumbent"]
    #     else:
    #         incumbent = result["trajectory"][-1].incumbent
    #
    #     if not isinstance(incumbent, list):
    #         incumbent = [incumbent]
    #     configuration = incumbent[int(configuration)]
    #
    #     scenario = experiment["scenarios"]
    #     instance_set = getattr(scenario, instance_set)
    #     instances = scenario.get_instance_list(instance_set) if isinstance(instance_set, str) else instance_set
    #     run_results = []
    #     for iid, instance in enumerate(instances):
    #         print(iid, instance, configuration, seed)
    #
    #
    #         pwd = os.getcwd()
    #         tempdir = tempfile.mkdtemp()
    #         print(tempdir)
    #         os.chdir(tempdir)
    #         run_result = scenario.run_configuration(configuration, instance, seed, scenario.cutoff)
    #         os.chdir(pwd)
    #         os.system(f"rm -r {tempdir}")
    #
    #         print(run_result)
    #         run_results.append(run_result)
    #
    #     result = {
    #         "seed": seed,
    #         "configuration": configuration,
    #         "run_result": run_results
    #     }
    #
    #     return result
    #
    # def validate_action(*args, **kwargs):
    #     return run_action(*args, **kwargs, instance_set="instances_val")
    #
    #
    # def test_action(*args, **kwargs):
    #     return run_action(*args, **kwargs, instance_set="instances_test")
    #
    #
    # actions["validate"] = Action("validate",
    #                              validate_action,
    #                              expand=["configuration", "seed"],
    #                              expand_fn=validate_expand_fn)
    #
    # actions["test"] = Action("test",
    #                          test_action,
    #                          expand=["configuration", "seed"],
    #                          expand_fn=test_expand_fn)
    #
    # ## Get Performance Tables
    # def collect_performance(base_exp, expclass: Experiment):
    #     def make_df(results):
    #         #Check if it is old or new procedure
    #         if isinstance(list(results["run_result"].values())[0]["run_result"], dict):
    #             print("Instances are in ran in parallel")
    #             df = []
    #             for expand_args, result in results["run_result"].items():
    #                 res = {"action": results["action"]}
    #                 res.update(results["experiment"])
    #                 res.update({k: v for k, v in expand_args})
    #                 res.update(result["run_result"])
    #                 del res["cost"]
    #                 res.update(result["run_result"]["cost"])
    #
    #                 df.append(res)
    #         else:
    #             print("Instances are in ran in sequence")
    #             df = []
    #             for expand_args, result in results["run_result"].items():
    #                 for iid, instance_result in enumerate(result["run_result"]):
    #                     res = {"action": results["action"]}
    #                     res.update(results["experiment"])
    #                     res.update({k: v for k, v in expand_args})
    #                     res.update(instance_result)
    #                     res["instance"] = iid
    #                     del res["cost"]
    #                     res.update(instance_result["cost"])
    #
    #                     df.append(res)
    #
    #         df = pd.DataFrame(df)
    #
    #         return df
    #
    #     df = None
    #
    #     reduce_options = [expclass.experiment_space[dim] for dim in ["configurators", "seeds"]]
    #     for configurator, seed in itertools.product(*reduce_options):
    #         print(configurator, seed)
    #         experiment = copy.copy(base_exp)
    #         experiment["configurators"] = configurator
    #         experiment["seeds"] = seed
    #
    #         # get run results
    #         for a in ["validate", "test"]:
    #             try:
    #                 validate_result = expclass.get_result(experiment, action=a)
    #             except:
    #                 print("No results yet!")
    #                 continue
    #             val_df = make_df(validate_result)
    #
    #             if df is None:
    #                 df = val_df
    #             else:
    #                 df = pd.concat([df, val_df])
    #
    #             print(f"Df has {len(df)} rows now")
    #
    #     print(df.head())
    #     print(f"{len(df)} rows")
    #     return df
    #
    # actions["collect"] = Action("collect",
    #                             collect_performance,
    #                             reduce=["configurators", "seeds"],
    #                             reduce_fn=lambda x: x)

    Experiment(exp_space, actions)
