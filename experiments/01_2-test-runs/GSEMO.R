library(smoof)
library(optparse)
library(tidyverse)
# library(ecr)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    setwd(wd)
}

source("../../resources/algorithms/GSEMO/GSEMO.R")
source("./utils.R")
# source("./experiments/04-algorithm-runs/utils.R")
# source("./loggingWrapper.R")
# source("./experiments/04-algorithm-runs/op.R")
# source("./experiments/04-algorithm-runs/loggingWrapper.R")

# library(devtools)

# ARGUMENTS
option_list <- list(
    make_option("--instance", type = "character", default = "NK_n_50_k_5_random_inst_1_NK_n_50_k_8_random_inst_1", help = "instance"),
    make_option("--instances_path", type = "character", default = "./instances_train", help = "The path to the instances"),
    make_option("--budget", type = "numeric", default = 10000, help = "The number of function calls"),
    make_option("--seed", type = "numeric", default = 1, help = "The random seed"),
    make_option("--results_path", type = "character", default = "./", help = "The path to save the results"),
    make_option("--config_id", type = "character", default = "0", help = "The config id"),
    ##### ARGS
    make_option("--mutator", type = "character", default = "mutBitflipPower", help = "mutBitflip mutBitflipPower"),
    make_option("--mutBitflip_p", type = "numeric", default = 0.02, help = "The probability to flip every bit: mutation_probability/50"),
    make_option("--mutBitflipPower_beta", type = "numeric", default = 1.5, help = "")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

writeLines("c OPTIONS")
print(opt)

fn <- parse_instance_file(paste(opt$instances_path, "/", opt$instance, sep = "")) # utils.R
fn <- smoof::addLoggingWrapper(fn)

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


population <- NULL

archive_fitness <- t(smoof::getLoggedValues(fn)$obj.vals)

measures <- compute_performance_metrics(population, archive_fitness, opt$instance) # utils
print_measures(measures) # utils

data <- abs(measures$HV)

# Create tibble with data and metadata
results_tibble <- tibble(
    data = data,
    algorithm = "GSEMO",
    seed = opt$seed,
    instance = opt$instance
)

# Write tibble to CSV file
write.csv(results_tibble, file = file.path(opt$results_path, paste0("GSEMO_", opt$instance, "_", opt$seed, ".csv")), row.names = FALSE)
