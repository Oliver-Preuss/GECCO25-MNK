import os

N = 50
K = 9
function_seeds = [i for i in range(1, 11)]

single_instances_path = os.path.abspath(os.getcwd() + "/../../../instances/")
print(single_instances_path)
# single_instances = os.listdir(single_instances_path)
# print(single_instances)
# print(len(single_instances))
MNK_train_path = "./instances_train"
MNK_valid_path = "./instances_valid"

from pathlib import Path
Path(MNK_train_path).mkdir(parents=True, exist_ok=True)
Path(MNK_valid_path).mkdir(parents=True, exist_ok=True)

# os.mkdir(MNK_train_path)
# os.mkdir(MNK_valid_path)

train_instances = 0
valid_instances = 0
for k1 in range(1, K + 1):
    for k2 in range(k1, K + 1):
        for seed in function_seeds:
            if k1 == k2:
                seed1 = seed + seed - 2
                seed2 = seed + seed - 1
            else:
                seed1 = seed
                seed2 = seed

            instance1 = f'NK_n_50_k_{k1}_random_inst_{seed1}'
            instance2 = f'NK_n_50_k_{k2}_random_inst_{seed2}'

            instance1_path = single_instances_path + "/" + instance1
            instance2_path = single_instances_path + "/" + instance2

            fn = f'make_NK_for_smoof(c(\n"{instance1_path}", \n"{instance2_path}"))'
            # print(fn)

            if seed < 3:
                with open(f'{MNK_train_path}/{instance1}_{instance2}', "w") as f:
                    f.write(fn)
                train_instances += 1
            else:
                with open(f'{MNK_valid_path}/{instance1}_{instance2}', "w") as f:
                    f.write(fn)
                valid_instances += 1

print(f"Train instances: {train_instances}")
print(f"Valid instances: {valid_instances}")
