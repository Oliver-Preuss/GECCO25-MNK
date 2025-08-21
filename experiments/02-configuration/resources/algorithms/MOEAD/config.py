
from ConfigSpace.read_and_write import json as cs_json

with open("moeadr-parameters.pcs", "r") as f:

    configspace = pcs_new.read(f.read())

print(configspace)
