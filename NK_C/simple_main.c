#include<stdio.h>
#include<stdlib.h>
#include "HMNK.h"

static const char file1[]="../NK_Code_Python/instances/NK_n_50_k_10_random_inst_0";
static const char file2[]="../NK_Code_Python/instances/NK_n_50_k_8_random_inst_0";
const int m=2;
const int n=50;

void main(int argc, char ** argv){
char ** fi = malloc(sizeof(char *)*2);
fi[0]=file1;
fi[1]=file2;


printf("loading problem : \n");
printf("%s\n%s\n",fi[0],fi[1]);
hmnk pr =  load_multiobjective_NK_instance(fi,m);
printf("ok \n");
long double * objective_value=calloc(sizeof(long double),m);
printf("test solution : ");
static int  sol[50]={0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0, 1, 0, 0};
//(0.5006180647409167, 0.4544965577276179)
evaluate(&pr, sol,  objective_value);
printf("%Lf %Lf\n",objective_value[0],objective_value[1]);
printf("ok \n");
static int sol2[50]={1, 0, 0, 0, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 1, 1, 1, 1, 1, 0, 1, 0, 0, 1, 1, 1, 0, 0, 0, 0, 0, 1, 0, 1, 1, 0, 0, 0, 0, 0, 1, 0, 0, 1, 1, 1};
//(0.5229322185809273, 0.48456002200319714)
objective_value[0]=0;objective_value[1]=0;
evaluate(&pr, sol2,  objective_value);
printf("%Lf %Lf\n",objective_value[0],objective_value[1]);
static int sol3[50]={1, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 1, 1, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0, 0, 0, 0, 1, 0, 0};
//(0.5102133190432812, 0.48708026296306306)
objective_value[0]=0;objective_value[1]=0;
evaluate(&pr, sol3,  objective_value);
printf("%Lf %Lf\n",objective_value[0],objective_value[1]);
static int sol4[50]={0, 1, 1, 1, 0, 0, 1, 1, 0, 1, 0, 0, 1, 0, 0, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0, 0, 0, 1, 1, 1, 1, 0, 1, 0, 0, 1, 1, 1, 1, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1};
//(0.43828277872198385, 0.5305344372156705)
objective_value[0]=0;objective_value[1]=0;
evaluate(&pr, sol4,  objective_value);
printf("%Lf %Lf\n",objective_value[0],objective_value[1]);
static int sol5[50]={0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 1, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 1, 0, 0};
//(0.4133924912393986, 0.5776703917930488)
objective_value[0]=0;objective_value[1]=0;
evaluate(&pr, sol5,  objective_value);
printf("%Lf %Lf\n",objective_value[0],objective_value[1]);
}
