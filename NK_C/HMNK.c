#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include "HMNK.h"


//precomputed power of 2
static const int pre_computed_power_of_2[25]={1,2,4,8,16,32,64,128,256,512,1024,2048,4096,8192,16384,32768,65536,131072,262144,524288,1048576,2097152,4194304,8388608,16777216};

void extract_param(char * fi, int * n, int * k, int * inst){
  sscanf(fi,"../NK_Code_Python/instances/NK_n_%d_k_%d_random_inst_%d",n,k,inst);
}

//objective value already allocated
void evaluate(hmnk * pr, SOLUTION s,  long double * objective_value){
  int n=pr->n;
  int n_obj=pr->m;
  int bit;
  for(int l=0;l<n_obj;l++){
    int k = (pr->k)[l];
    for(int i=0; i <n;i++){
      int ind=0;
      for(int j=0;j<k+1;j++){
        bit=pr->List_Factors[l][i][j];
        ind = ind+s[bit]*(pre_computed_power_of_2[k-j]);
//printf("(%d %d)\n",bit,ind);
//printf("i %d \n",ind);
      }
      objective_value[l]=objective_value[l]+pr->Tables[l][i][ind];
//printf("%Lf \n",objective_value[l]);
    }
  }
  for(int l=0;l<n_obj;l++){
    objective_value[l]=objective_value[l]/n;
  }
}
int read_int(FILE * fp,int * num){
  char * buff=malloc(sizeof(char)*100);
  int i =0;
  char c;
  do{
    c=fgetc(fp);
    buff[i]=c;
    i++;
  }while(c!=',' && c !='\n');
  buff[i-1]='\0';
  sscanf(buff,"%d", num);
//  printf("-- %s -- %d --\n",buff,*num);
  free(buff);
  return c;
}
int read_double(FILE * fp,double *num){
  char * buff=malloc(sizeof(char)*100);
  int i =0;
  char c;
  do{
    c=fgetc(fp);
    buff[i]=c;
    i++;
  }while(c!=',' && c !='\n');
  buff[i-1]='\0';
  sscanf(buff,"%lf", num);
  free(buff);
  return c;
}
void free_mop(hmnk* pr){
  for(int i =0;i<pr->m;i++){
    for(int j =0;j<pr->n;j++){
      free(pr->List_Factors[i][j]);
      free(pr->Tables[i][j]);
    }
    free(pr->List_Factors[i]);
    free(pr->Tables[i]);
  }
  free(pr->List_Factors);
  free(pr->Tables);
  free(pr->k);
  free(pr->inst);
//  free(pr);
}
void print_mop(hmnk pr){
  printf("nb_obj %d\n",pr.m);
  for(int i =0;i<pr.m;i++){
    printf("k%d %d\n",i, pr.k[i]);
    printf("inst%d %d\n",i, pr.inst[i]);
  }
}
void read_hmnk(char* file, int k, int n,int inst,hmnk* pr,int ind){
  pr->k[ind]=k;
  pr->inst[ind]=inst;
  FILE * fp = fopen(file, "r");
  if (fp == NULL)
    exit(EXIT_FAILURE);
  char c;
  int ** ListFactor=malloc(sizeof(int*)*n);
  double ** Table=malloc(sizeof(int*)*n);
  for(int i =0; i<n;i++){
    ListFactor[i]=malloc(sizeof(int)*(k+1));
    for(int j =0; j<k+1;j++){
      c=read_int(fp,&(ListFactor[i][j]));
      if (j<k && c!=','){printf("error file %s\n", file); exit(2);}
      if (j==k && c!='\n'){printf("error file %s\n", file); exit(2);}
    }
  }
  c=fgetc(fp);

  if (c!='#'){printf("error 1.1 file %s\n", file); exit(2);}
  c=fgetc(fp);
  c=fgetc(fp);
  if (c!='\n'){printf("error 1.2 file %s\n", file); exit(2);}
  for(int i =0; i<n;i++){
    Table[i]=malloc(sizeof(double)*pre_computed_power_of_2[k+1]);
    for(int j =0; j<pre_computed_power_of_2[k+1];j++){
      c=read_double(fp,&(Table[i][j]));
      if (j<k && c!=','){printf("error 2 file %s\n", file); exit(2);}
      if (j==pre_computed_power_of_2[k+1]-1 && c!='\n'){printf("error 3 file %s\n", file); exit(2);}
    }
  }
  pr->List_Factors[ind]=ListFactor;
  pr->Tables[ind]=Table;
}

hmnk load_multiobjective_NK_instance(char ** list_files,int nb_obj){
  hmnk pr;
  pr.m=nb_obj;
  pr.k=malloc(sizeof(int)*nb_obj);
  pr.inst=malloc(sizeof(int)*nb_obj);
  pr.List_Factors=malloc(sizeof(int **)*nb_obj);
  pr.Tables=malloc(sizeof(double **)*nb_obj);
  int n,k,inst;
  for(int ind=0;ind<nb_obj;ind++){
//    printf("load %s \n",list_files[ind]);
    extract_param(list_files[ind],&n,&k,&inst);
//    printf("param %d %d %d \n",n,k,inst);
    pr.n=n;
    read_hmnk(list_files[ind], k, n,inst,&pr,ind);
  }
//  printf("end loading\n");
  return pr;
}

