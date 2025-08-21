# MMMOO moconfig experiments

## Installation

```
conda install -c conda-forge botorch pygmo pymoo pandas numpy seaborn matplotlib

cd resources
git submodule add https://github.com/jeroenrook/SMAC3.git
git submodule update --init --recursive
cd SMAC3
git checkout mosmac
pip install -e .
cd ..

git submodule add https://jrook@bitbucket.org/sparkle-ai/pcsparser.git
git submodule update --init --recursive
cd pcsparser
pip install -e .
```

## Execution

- Check if the settings in `config.yaml` are correct.

`./run_experiment.py launch --help` shows the experimental pipeline

Run configurations:

`python ./run_experiment.py -a configure launch --configurator MO-SMAC default --benchmark traditional --foldtype none`

Run validation (after all configurations have completed):

`python ./run_experiment.py -a validate launch --configurator MO-SMAC default --benchmark traditional --foldtype none`