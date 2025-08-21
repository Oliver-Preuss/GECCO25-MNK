import numpy as np
import copy as copy
import matplotlib.pyplot as plt
from nk_toolbox import *
from nk_generators import *
from nk_evaluators import *

"""
%Create_and_Save_Testing_NK_Instances: Creates Instances by reducing and original NK-instance of K=K1
%                                      The reduced instances have values in (K1-1, K1-2, ...,  1)
%                                      There are n_instances repetitions of this generation process
                    
% INPUTS
% n :          Number of variables
% max_k:       Original (maximum) K value
% n_instances: How many original instances are (for each of the original instances, (max_k new instances are created)
% reduction_criteria:  {"max","mean","random"}

% OUTPUTS
%              The files with names: fname = "NK_n_"+str(n)+"_k_"+str(k)+"_"+type_reduction+"_inst_"+str(i)
%              are saved. Each of them contains a ListFactors, with the neighbors of each variables
%              and Tables, a list with a Table for each factor
"""

def Create_and_Save_Testing_NK_Instances(n,max_k,n_instances,reduction_criteria,folder):
    for i in range(n_instances):
        Orig_ListFactors = CreateListFactorsNK(n,max_k)
#        print(Orig_ListFactors[:10])
        #Orig_ListFactors = CreateListFactorsCircularNK(n,max_k)
        Orig_Tables = CreateNKFunctions(Orig_ListFactors)
        fname = "NK_n_"+str(n)+"_k_"+str(max_k)+"_original_inst_"+str(i)
#        Save_NK_instance(fname,Orig_ListFactors, Orig_Tables)    
        for type_reduction in reduction_criteria:
            ListFactors = copy.deepcopy(Orig_ListFactors)
            Tables = copy.deepcopy(Orig_Tables)
            for k in range(max_k,0,-1):
                print(i, type_reduction,k)
                if k<max_k:
                    ListFactors, Tables, _ = CreateListFactors_From_Reduction(ListFactors,Tables, type_reduction)    
                fname = folder+"/NK_n_"+str(n)+"_k_"+str(k)+"_"+type_reduction+"_inst_"+str(i)
                Save_NK_instance(fname,ListFactors, Tables)
                Save_npz_NK_instance(fname,ListFactors, Tables)

"""
%Compute_K_correlations: Compute correlations between the fitness functions of each pair of reduced instances 
%                        (K1,K2) for a given repetition number "instance". It allows to check the correlations
%                        between instances with different values of K
% INPUTS
% n :          Number of variables
% max_k:       Original (maximum) K value
% type_reduction:  {"max","mean","random"}
% instance: A number for one of the n_instances repetitions made (in the paper, n_instances=50)

% OUTPUTS
%              A matrix of correlations between for each pair of (K1,K2) in (max_K, max_K-1, ...,  1)
"""
def Compute_K_correlations(n,max_k,type_reduction, instance):
        i = instance
        pop = Create_Full_Population(n)
        Evaluations = np.zeros((2**n,max_k))
        fname = "NK_n_"+str(n)+"_k_"+str(max_k)+"_original_inst_"+str(i)+'.npz'
        ListFactors, Tables =  Load_NK_instance(fname) 
        Evaluations[:,max_k-1] =  EvaluatePopNK(pop, ListFactors, Tables)
        for k in range(max_k-1,0,-1):
            #print(i, type_reduction,k)
            fname = "NK_n_"+str(n)+"_k_"+str(k)+"_"+type_reduction+"_inst_"+str(i)+'.npz'
            ListFactors, Tables =  Load_NK_instance(fname)   
            Evaluations[:,k-1] =  EvaluatePopNK(pop, ListFactors, Tables)    
        return Evaluations
