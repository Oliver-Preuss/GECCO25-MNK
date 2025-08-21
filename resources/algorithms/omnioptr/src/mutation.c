#include <stdio.h>
#include <stdlib.h>
#include <math.h>

#include "global.h"
#include "rand.h"

#include <R.h>
#include <Rinternals.h>

void mutation_pop(population *pop)
{
    int i;
    for (i = 0; i < popsize; i++)
    {
        mutation_ind(&(pop->ind[i]));
    }
    return;
}

void mutation_ind(individual *ind)
{
    if (nreal != 0)
    {
        real_mutate_ind(ind);
    }
    if (nbin != 0)
    {
        if (pmut_bin == 0)
        {
            sample_truncated_powerlaw(1, 1, floor(nbin / 2), mut_bin_beta);
            bin_mutate_power_ind(ind);
        }
        else
        {
            bin_mutate_ind(ind);
        }
    }
    return;
}

void bin_mutate_power_ind(individual *ind)
{
    int j, k;
    double prob;
    for (j = 0; j < nbin; j++)
    {
        for (k = 0; k < nbits[j]; k++)
        {
            prob = randomperc();
            if (prob <= pmut_bin_power)
            {
                if (ind->gene[j][k] == 0)
                {
                    ind->gene[j][k] = 1;
                }
                else
                {
                    ind->gene[j][k] = 0;
                }
                nbinmut += 1;
            }
        }
    }
    return;
}

void sample_truncated_powerlaw(int n, int xmin, int xmax, double beta)
{
    double u = randomperc();
    double fac = pow((double)xmax / xmin, 1 - beta) - 1;
    double result = xmin * pow(1 + u * fac, 1 / (1 - beta));
    pmut_bin_power = result / nbin;
    return;
}

void bin_mutate_ind(individual *ind)
{
    int j, k;
    double prob;
    for (j = 0; j < nbin; j++)
    {
        for (k = 0; k < nbits[j]; k++)
        {
            prob = randomperc();
            if (prob <= pmut_bin)
            {
                if (ind->gene[j][k] == 0)
                {
                    ind->gene[j][k] = 1;
                }
                else
                {
                    ind->gene[j][k] = 0;
                }
                nbinmut += 1;
            }
        }
    }
    return;
}

void real_mutate_ind(individual *ind)
{
    int j;
    double rnd, delta1, delta2, mut_pow, deltaq;
    double y, yl, yu, val, xy;
    for (j = 0; j < nreal; j++)
    {
        if (randomperc() <= pmut_real)
        {
            y = ind->xreal[j];
            yl = min_realvar[j];
            yu = max_realvar[j];
            delta1 = (y - yl) / (yu - yl);
            delta2 = (yu - y) / (yu - yl);
            rnd = randomperc();
            mut_pow = 1.0 / (eta_m + 1.0);
            if (rnd <= 0.5)
            {
                xy = 1.0 - delta1;
                val = 2.0 * rnd + (1.0 - 2.0 * rnd) * (pow(xy, (eta_m + 1.0)));
                deltaq = pow(val, mut_pow) - 1.0;
            }
            else
            {
                xy = 1.0 - delta2;
                val = 2.0 * (1.0 - rnd) + 2.0 * (rnd - 0.5) * (pow(xy, (eta_m + 1.0)));
                deltaq = 1.0 - (pow(val, mut_pow));
            }
            y = y + deltaq * (yu - yl);
            if (y < yl)
                y = yl;
            if (y > yu)
                y = yu;
            ind->xreal[j] = y;
            nrealmut += 1;
        }
    }
    return;
}
