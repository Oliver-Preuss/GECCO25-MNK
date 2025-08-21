library(smoof)
library(optparse)
library(tidyverse)
# library(ecr)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    setwd(wd)
}

source("../../../../../resources/algorithms/GSEMO/GSEMO.R")
source("./utils.R")
# source("./experiments/04-algorithm-runs/utils.R")
# source("./loggingWrapper.R")
# source("./experiments/04-algorithm-runs/op.R")
# source("./experiments/04-algorithm-runs/loggingWrapper.R")

# library(devtools)

# ARGUMENTS
option_list <- list(
    make_option("--instance", type = "character", default = "../../../resources/instances_train/NK_n_50_k_4_random_inst_2_NK_n_50_k_7_random_inst_2", help = "instance"),
    make_option("--budget", type = "numeric", default = 2500L, help = "The number of function calls"),
    make_option("--seed", type = "numeric", default = 1, help = "The random seed"),
    ##### ARGS
    make_option("--mutator", type = "character", default = "mutBitflipPower", help = "mutBitflip mutBitflipPower"),
    make_option("--mutBitflip_p", type = "numeric", default = 0.02, help = "The probability to flip every bit: mutation_probability/50"),
    make_option("--mutBitflipPower_beta", type = "numeric", default = 1.5, help = "")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

writeLines("c OPTIONS")
print(opt)

fn <- parse_instance_file(opt$instance) # utils.R

M <- 2L
N <- 50L

n.objectives <- getNumberOfObjectives(fn)
n.dim <- getNumberOfParameters(fn)

writeLines("c ALGORITHM GSEMO")

# we need to reset the logging wraper
# wrappedFN <- loggingWrapper(fn)
wrappedFN <- minimizeWrapper(fn)

set.seed(opt$seed)
optimizer <- GSEMO(
    wrappedFN,
    budget = opt$budget,
    mutator = opt$mutator,
    mutBitflip_p = opt$mutBitflip_p,
    mutBitflipPower_beta = opt$mutBitflipPower_beta,
    N = N
)


archive <- optimizer$archive

population <- archive %>% select(X1:X50)
population.obj <- abs(archive %>% select(Y1:Y2))

measures <- compute_performance_metrics(population, population.obj, opt$instance) # utils
print_measures(measures) # utils
