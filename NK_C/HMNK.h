#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#ifndef HMNK_H
#define HMNK_H

#define SOLUTION int* 

struct hmnk{
  int m;
  int n;
  int *k;
  int *inst;
  int ***List_Factors;//malloc(sizeof(int *)*m)
	//each List_Factors[i]=malloc(sizeof(int*)*(n))
	//each List_Factors[i][j]=malloc(sizeof(int)*(k[i]+1))

  double ***Tables;//malloc(sizeof(int *)*m)
	//each Tables[i]=malloc(sizeof(int*)*(n))
	//each Tables[i][j]=malloc(sizeof(int)*(2**(k+1))
};typedef struct hmnk hmnk;

hmnk load_multiobjective_NK_instance(char ** list_files,int nb_obj);
void print_mop(hmnk pr);
void evaluate(hmnk * pr, SOLUTION s,  long double * objective_value);
void free_mop(hmnk*);
#endif
