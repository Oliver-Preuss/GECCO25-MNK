import numpy as np
from nk_instance_handling import *
import random


n = 50
max_k = 10
n_instances = 2
# reduction_criteria=["max","mean","random"]
# here use random
reduction_criteria = ["random"]

folder = "instances"

# use this to generate all instances (singles objectives) with k between max_k and 1
# Create_and_Save_Testing_NK_Instances(n, max_k, n_instances, reduction_criteria, folder)


# Loading in npz
fname = "instances/NK_n_50_k_8_random_inst_0.npz"
L, T = Load_npz_NK_instance(fname)

# Loading in csv
fname = "instances/NK_n_50_k_3_random_inst_0"
L2, T2 = Load_NK_instance(fname)

vector = [random.randint(0, 1) for i in range(n)]
zeros = [0 for _ in range(n)]
print(zeros)
# print(EvaluateNK(ones, L, T))
print(EvaluateNK(zeros, L2, T2))
