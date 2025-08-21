import numpy as np
import copy as copy
import matplotlib.pyplot as plt

# PE is used as a global variable to reduce the computational cost
# of computing the local configuration of the NK solutions
# It contains the powers of 2
global PE
n = 20   # MAXIMUM SIZE OF n CONSIDERED
aux_PE = np.hstack((1,2*np.ones((n))))
PE = np.cumprod(aux_PE).astype(int)


def safe_div(x,y):
    if y==0: return 0
    return x/y



"""
% Create_Full_Population: For a given n, creates a full binary population with all possible configurations

% INPUTS
% n:             dimension
% OUTPUTS
% pop:        A matrix of 2**(n) rows and (n) columns with all binary configurations
"""
def Create_Full_Population(n):
    popsize = 2**(n)
    pop = np.zeros((popsize,n)).astype(int)
    for i in range(popsize):
        i_as_binary_string = '{0:0b}'.format(i).zfill(n)
        pop[i,:] = np.array([int(x) for x in i_as_binary_string])
   
    return pop


"""
% Create_Binary_Indices: For a given dimension k, creates a table with all 2**(k+1) binary configuration
%                        and the indices where each of the k+1 variables take value 0 and 1
% INPUTS
% k:             dimension
% OUTPUTS
% local_table:     A matrix of 2**(k+1) rows and (k+1) columns with all binary configurations
% indices_zeros:   A matrix with 2**(k) rows and k+1 columns. Cell (i,j) has the i-th index where variable j
%                  takes value zero
% indices_ones:   A matrix with 2**(k) rows and k+1 columns. Cell (i,j) has the i-th index where variable j
%                  takes value one
"""
def Create_Binary_Indices(k):
    table_size = 2**(k+1)
    local_table = np.zeros((table_size,k+1)).astype(int)
    for i in range(table_size):
        i_as_binary_string = '{0:0b}'.format(i).zfill(k+1)
        local_table[i,:] = np.array([int(x) for x in i_as_binary_string])
    indices_zeros = [np.where(local_table[:,i]==0)[0] for i in range(k+1)]
    indices_ones = [np.where(local_table[:,i]==1)[0] for i in range(k+1)]
    return local_table, indices_zeros, indices_ones

"""
%get_index_from_vector:  Transfors a binary vector to its ordinal base-10 representation
%                        
% INPUTS
% vector:      binary vector 
% OUTPUTS
% ind   :      number in ordinal representation
%            
"""
def get_index_from_vector(vector):
    n = len(vector)
    ind = 0
    for j in range(n):
        ind = ind + vector[j]*PE[n-j-1]    
    return ind


"""
%Compute_Neighbors:  Given an n-dimensional binary vector, outputs the indices in the ordinal representation of
%                    all its n neighbors according to 1-flip mutation
%                        
% INPUTS
% vector:      binary vector
% OUTPUTS
% neighbors  :      An n-dimensional vector with the indices of the n neighbors
%            
"""
def Compute_Neighbors(vector):
    n = len(vector)
    neighbors = np.zeros(n).astype(int)
    for i in range(n):
        aux_vector = copy.copy(vector)
        aux_vector[i] = 1-vector[i]
        ind = 0
        for j in range(n):
            ind = ind + aux_vector[j]*PE[n-j-1] 
        neighbors[i] = ind
    return neighbors


"""
%Compute_Pop_Neighbors:  Given the 2^n binary vectors for a given n outputs the indices 
%                        of all the neighbors for each vector 
%                        
% INPUTS
% pop :             Full set of binary vectors for a given n, matrix with 2^n rows and n columns
% OUTPUTS
% all_neighbors  :  All neighbors for each vector, matrix with 2^n rows and n columns
%            
"""

def Compute_Pop_Neighbors(pop):
    N,n = pop.shape
    all_neighbors = np.zeros((N,n)).astype(int)
    for i in range(N):
        neighbors = Compute_Neighbors(pop[i,:])
        all_neighbors[i,:] = neighbors
    return all_neighbors
    
    
    
def Visualize_Path_Lenghts(average_path_length,possible_Walks):    
    max_k = average_path_length.shape[1]-1
    symbols = ['ko-','kv-','k*-','kp-']
    fig, ax = plt.subplots()
    x = np.arange(0, max_k+1, 1)
    
    for i,AW in enumerate(possible_Walks):
        ax.plot(x, average_path_length[i,:], symbols[i], label=AW)


    legend = ax.legend(loc='upper right', bbox_to_anchor=(1.5, 0.5), shadow=True, fontsize='x-large')

    # Put a nicer background color on the legend.
    legend.get_frame().set_facecolor('C0')
    plt.show()
