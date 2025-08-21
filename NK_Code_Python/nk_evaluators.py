import numpy as np
import copy as copy
import matplotlib.pyplot as plt


# PE is used as a global variable to reduce the computational cost
# of computing the local configuration of the NK solutions
# It contains the powers of 2
global PE
#n = 20
aux_PE = np.hstack((1,2*np.ones((24))))
PE = np.cumprod(aux_PE).astype(int)
    



"""
EvaluateNK:    Evaluates the fitness value of a binary solution from the NK model 
% INPUTS
% vector :     The binary solution to be evaluated
% ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%              current variable (i), and its k neighbors
% Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor
% OUTPUTS
% val      : Evaluation of the solution  
"""

def  EvaluateNK(vector, ListFactors, Tables):
    n = len(ListFactors)
    k = len(ListFactors[0])
    val = 0
    for i in range(n):
        ind = 0
        for j in range(k):
               ind = ind +  vector[ListFactors[i][j]]*PE[k-j-1]        
        val = val + Tables[i][ind]  
        #print(i,ind,val)
        
    return val/n


"""
MO_EvaluateNK:    Evaluates the fitness value of a binary solution from the NK model 
                  for multiple objectives
% INPUTS
% vector :     The binary solution to be evaluated
% Multiple_ListFactors: A list of matrices where  each  row i stores the numb variables in the 
%                       factor (k+1), the  current variable (i), and its k neighbors
% Multiple_Tables:      A list of lists of matrices, where each matrix contains the values for
%                       each of the 2^(k+1) configurations of each factor
% OUTPUTS
% vals      : Vector with evaluation of the solution for each objective
"""

def  MO_EvaluateNK(vector, Multiple_ListFactors, Multiple_Tables):
    n = len(vector)
    n_obj = len(Multiple_ListFactors)  
    vals = np.zeros((n_obj))
    #print(n_obj,n,k,vals.shape)
    for l in range(n_obj):
        k = len(Multiple_ListFactors[l][0])
        for i in range(n):
            ind = 0
            for j in range(k):                
                ind = ind +  vector[Multiple_ListFactors[l][i][j]]*PE[k-j-1]   
            vals[l] = vals[l] + Multiple_Tables[l][i][ind]
            #print(l,n,i,ind,Multiple_Tables[l][i][ind],vals[l])
        
            
    return vals/n


"""
EvaluatePopNK:     Evaluates the fitness value of a multiple solutions from the NK model 
% INPUTS
% pop :        A matrix where each row corresponds to a solution 
% ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%              current variable (i), and its k neighbors
% Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor

% OUTPUTS
% evaluations  : Evaluations of the solutions  
"""

def  EvaluatePopNK(pop, ListFactors, Tables):
    N = pop.shape[0]   
    evaluations = np.zeros((N))
    for i in range(N):
        evaluations[i] = EvaluateNK(pop[i], ListFactors, Tables)
        
    return evaluations

                    
"""
MO_EvaluatePopNK:     Evaluates the fitness value of multiple solutions from the NK model for various
%                     objectives
% INPUTS
% pop :        A matrix where each row corresponds to a solution 
% Multiple_ListFactors: A list of matrices where  each  row i stores the numb variables in the 
%                       factor (k+1), the  current variable (i), and its k neighbors
% Multiple_Tables:      A list of lists of matrices, where each matrix contains the values for
%                       each of the 2^(k+1) configurations of each factor

% OUTPUTS
% evaluations  : Matrix with the evaluations of the solutions  
"""

def  MO_EvaluatePopNK(pop, Multiple_ListFactors, Multiple_Tables):
    N = pop.shape[0]   
    n_obj = len(Multiple_ListFactors)
    evaluations = np.zeros((N,n_obj))
    for i in range(N):
        evaluations[i,:] = MO_EvaluateNK(pop[i], Multiple_ListFactors, Multiple_Tables)
        
    return evaluations



"""
Compute_Neighbor_Fitness: Compute the fitness of all the neighbors of a given vector
%                         considering as the neihborhood relationship 1-flip mutation                           
% INPUTS
% vector :     The starting binary solution to be considered
% ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%              current variable (i), and its k neighbors
% Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor
% OUTPUTS
% neighbor_evaluations : A vector which, for each position i, has the evaluation of the neighbor i
"""

def Compute_Neighbor_Fitness(vector,ListFactors, Tables):
    n = len(vector)
    neighbor_evaluations = np.zeros((n))
    for i in range(n):
        neighbor = copy.copy(vector)
        neighbor[i] = 1-vector[i]
        neighbor_evaluations[i] = EvaluateNK(neighbor, ListFactors, Tables)
    return neighbor_evaluations


"""
MO_Compute_Neighbor_Fitness: Compute the objective values of all the neighbors of a given vector
%                            considering as the neihborhood relationship 1-flip mutation                           
% INPUTS
% vector :     The starting binary solution to be considered
% ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%              current variable (i), and its k neighbors
% Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor
% OUTPUTS
% neighbor_evaluations : A vector which, for each position i, has the evaluation of the neighbor i
"""

def MO_Compute_Neighbor_Fitness(vector,Multiple_ListFactors, Multiple_Tables):
    n = len(vector)
    n_obj = len(Multiple_ListFactors)
    neighbor_evaluations = np.zeros((n,n_obj))
    for i in range(n):
            neighbor = copy.copy(vector)
            neighbor[i] = 1-vector[i]
            neighbor_evaluations[i,:] = MO_EvaluateNK(neighbor, Multiple_ListFactors, Multiple_Tables)
    return neighbor_evaluations




