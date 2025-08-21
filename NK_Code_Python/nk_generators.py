import numpy as np
import csv
import copy as copy
from nk_toolbox import *


"""
% CreateListFactorsNK:   Creates the structure of an instance of the NK random landscape 
%                        The neihbors for each of the variables are
%                        randomly selected
% INPUTS
% n: Number of variables 
% k: Number of neighbors (0<k<n)
% OUTPUTS
% ListFactors: Each  element  stores the current variable (i), and its k neighbors
""" 
def CreateListFactorsNK(n,k):
    ListFactors = []
    for i in range(n):
        aux = np.setdiff1d(np.arange(n),i)
        PotentialNeighbors = np.random.permutation(n-1)
        PotentialNeighbors = aux[PotentialNeighbors][:k]
        
        ActualNeighbors = np.insert(PotentialNeighbors,0,i)
        ListFactors.append(ActualNeighbors) 
    return ListFactors


"""
% [ListFactors] =  CreateListFactorsCircularNK(n,k)
% CreateListFactorsCircularNK:   Creates the structure of an instance of the NK landscape 
%                                where each variable depends on its following k neighbors
% INPUTS
% NumbVar: Number of variables 
% k: Number of neighbors (0<k<NumbVar)
% OUTPUTS
% ListFactors: Each  cell {i} stores the current variable (i), and its k neighbors
"""    

def CreateListFactorsCircularNK(n,k):
    ListFactors = []    
    for i in range(n):
        neighbors = []
        for j in range(k+1):           
            if i+j>n-1:
                neighbors.append(i+j-n)
            else:
                neighbors.append(i+j)
        
        ListFactors.append(np.array(neighbors))
        
    return ListFactors
    


"""
CreateNKFunctions:    Generates random values for the table entries of the NK landscape  
% INPUTS
% ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%              current variable (i), and its k neighbors
% OUTPUTS
% Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor
"""
def CreateNKFunctions(ListFactors):
    Tables = []
    n_factors = len(ListFactors)
    n_configurations_per_factor = 2**len(ListFactors[0])
    for i in range(n_factors):
        factor_table = np.random.rand(n_configurations_per_factor)
        Tables.append(factor_table)
    return Tables


"""
Save_NK_instance:  Saves an NK instance
% INPUTS
% fname      : File name
% ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%              current variable (i), and its k neighbors
% Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor

"""
def Save_npz_NK_instance(fname,ListFactors, Tables):
    np.savez(fname, ListFactors, Tables)
def Save_NK_instance(fname,ListFactors, Tables):
  import csv
  with open(fname, 'w', newline='') as csvfile:
    wr = csv.writer(csvfile, delimiter=',')
    for row in ListFactors:
      wr.writerow(row)
    wr.writerow(["#"])
    for row in Tables:
      wr.writerow(row)

    
"""
Load_NK_instance:  Loads an NK instance
% INPUTS
% fname      : File name
% OUTPUTS
% ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%              current variable (i), and its k neighbors
% Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor

"""
def Load_npz_NK_instance(fname):
    npzfile = np.load(fname)
    ListFactors, Tables = npzfile[npzfile.files[0]], npzfile[npzfile.files[1]]
    return ListFactors, Tables
def Load_NK_instance(fname):
  with open(fname) as f:
    r=csv.reader(f, delimiter=',')
    lines=[row for row in r]
    i =0
    ListFactors=[]
    Tables=[]
    while(lines[i]!=["#"]): #read listfactors
      ListFactors.append([int(x) for x in lines[i]])
      i+=1
    i+=1
    while(i < len(lines)): #read Tables
      Tables.append([np.float64(x) for x in lines[i]])
      i+=1
    ListFactors=np.array(ListFactors)
    Tables=np.array(Tables)
    return ListFactors, Tables




"""
Load_Multiple_NK_instances:  Loads multiple NK-instances that form a MNK instance
% INPUTS
% list_fnames      : List with the file name of each (single-objective) NK instance
% OUTPUTS
% Multiple_ListFactors: A list of ListFactors, one for each objective
% Multiple_Tables:  A list of Tables, one for each objective

"""
def Load_Multiple_NK_instances(fname_list):
    Multiple_ListFactors = []
    Multiple_Tables = []
    for fname in fname_list:
        npzfile = np.load(fname)
        ListFactors, Tables = npzfile[npzfile.files[0]], npzfile[npzfile.files[1]]
        Multiple_ListFactors.append(ListFactors)
        Multiple_Tables.append(Tables)
    return Multiple_ListFactors, Multiple_Tables


"""
% Select_Variables_To_Remove: For a given NK-landscape, selects, for each factor a variable that will be
%                             removed to reduce the model from k to k-1 neighbors
%                             The criterion selected for removal is that the sum of the squared difference
%                             between the configurations when variabl i=0 and variable i=1 is minimized                       
% INPUTS
% Orig_ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%                   current variable (i), and its k neighbors
% Orig_Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor
% OUTPUTS
% indices_zeros:   A matrix with 2**(k) rows and k+1 columns. Cell (i,j) has the i-th index where variable j
%                  takes value zero
% indices_ones:    A matrix with 2**(k) rows and k+1 columns. Cell (i,j) has the i-th index where variable j
%                  takes value one
% vars_to_remove   List with one variable to remove for each factor (the variable should be one of the neighbors)
"""
def Select_Variables_To_Remove(Orig_ListFactors,Orig_Tables):
    n = len(Orig_ListFactors)
    Orig_k = len(Orig_ListFactors[0])-1
    local_table, indices_zeros, indices_ones = Create_Binary_Indices(Orig_k)
    
    vars_to_remove = []
    for i in range(n):
        Table = Orig_Tables[i]
        diff_fitness = np.zeros((Orig_k))
        for j in range(1,Orig_k+1):
            for l in range(2**Orig_k):
                diff_fitness[j-1] = diff_fitness[j-1] + (Table[indices_zeros[j][l]]-Table[indices_ones[j][l]])**2
                #print(i,j,l,diff_fitness[j-1])
        selected_var = np.argmin(diff_fitness)+1  
        #print(selected_var)
        vars_to_remove.append(selected_var)
    return indices_zeros, indices_ones, vars_to_remove



"""
% CreateListFactors_From_Reduction: For a given NK-landscape, creates a new NK-landscape with k-1 neighbors
%                                   in such a way that for each original factor i, k-1 of the neighbors will
%                                   be in the new model %                                   
%                                   The criterion selected for removal is that the sum of the squared difference
%                                   between the configurations when variabl i=0 and variable i=1 is minimized   
%                                   The tables for the new model can be created in three different ways according
%                                   to the type_reduction input parameter explained below
% INPUTS
% Orig_ListFactors: Each  row i stores the numb variables in the factor (k+1), the
%                   current variable (i), and its k neighbors
% Orig_Tables[i]:   Contains the values for each of the 2^(k+1) configurations of each factor
% type_reduction:   Criterion used to reduce the original model
%                   max: "maximum between the fitness two configurations"
%                   mean: "mean between the two configurations"
%                   random: "A completely new random value for the configuration, unrelated to the original table"
% OUTPUTS
% indices_zeros:   A matrix with 2**(k) rows and k+1 columns. Cell (i,j) has the i-th index where variable j
%                  takes value zero
% indices_ones:    A matrix with 2**(k) rows and k+1 columns. Cell (i,j) has the i-th index where variable j
%                  takes value one
% vars_to_remove   List with one variable to remove for each factor (the variable should be one of the neighbors)
"""
def CreateListFactors_From_Reduction(Orig_ListFactors,Orig_Tables, type_reduction):

    n = len(Orig_ListFactors)
    Orig_k = len(Orig_ListFactors[0])-1
    size_Table = 2**Orig_k
    
    indices_zeros, indices_ones, vars_to_remove = Select_Variables_To_Remove(Orig_ListFactors,Orig_Tables)
    ListFactors = []
    Tables = []                                                                               
    
    for i in range(n):
        j = vars_to_remove[i]
        ListFactors.append(np.delete(Orig_ListFactors[i],j))
        Orig_Table = Orig_Tables[i]
        Table = np.zeros((size_Table))
        for l in range(size_Table):
                if type_reduction=='max':
                    Table[l] = np.max([Orig_Table[indices_zeros[j][l]],Orig_Table[indices_ones[j][l]]])
                elif type_reduction=='mean':
                    #Table[l] = np.max([Orig_Table[indices_zeros[j][l]],Orig_Table[indices_ones[j][l]]])
                    Table[l] =  (Orig_Table[indices_zeros[j][l]]+Orig_Table[indices_ones[j][l]])/2.0
                    
                elif type_reduction=='random':                    
                    Table[l] = np.random.rand()
                #print(i,j,l,Orig_Table[indices_zeros[j][l]],Orig_Table[indices_ones[j][l]],Table[l])
        Tables.append(Table)
    return ListFactors, Tables, vars_to_remove







