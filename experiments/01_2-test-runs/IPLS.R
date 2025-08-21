library(smoof)
library(optparse)
library(tidyverse)
# library(ecr)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    setwd(wd)
}

source("../../resources/algorithms/IPLS/IPLS.R")
source("./utils.R")
# source("../utils.R")
# source("./experiments/04-algorithm-runs/utils.R")
# source("./loggingWrapper.R")
# source("./experiments/04-algorithm-runs/op.R")
# source("./experiments/04-algorithm-runs/loggingWrapper.R")

# library(devtools)

# ARGUMENTS
option_list <- list(
    make_option("--instance", type = "character", default = "NK_n_50_k_8_random_inst_4_NK_n_50_k_9_random_inst_4", help = "instance"),
    make_option("--instances_path", type = "character", default = "./instances_valid", help = "The path to the instances"),
    make_option("--budget", type = "numeric", default = 250000, help = "The number of function calls"),
    make_option("--seed", type = "numeric", default = 11, help = "The random seed"),
    make_option("--results_path", type = "character", default = "./", help = "The path to save the results"),
    ##### ARGS
    make_option("--mutator", type = "character", default = "mutBitflip", help = "mutBitflip mutBitflipPower"),
    make_option("--mutBitflip_p", type = "numeric", default = 0.1451531941200636, help = "The probability to flip every bit: mutation_probability/50"),
    make_option("--mutBitflipPower_beta", type = "numeric", default = 1.5, help = ""),
    make_option("--n_init_samples", type = "numeric", default = 1, help = "The random seed"),
    make_option("--pls_assure_n_rounds_type", type = "logical", default = FALSE, help = "The random seed"),
    make_option("--pls_assure_n_rounds", type = "numeric", default = 0, help = "The random seed"),
    make_option("--pls_max_rounds_type", type = "logical", default = FALSE, help = "The random seed"),
    make_option("--pls_max_rounds", type = "numeric", default = 0, help = "The random seed"),
    make_option("--neighbourhood_size", type = "numeric", default = 1, help = "The random seed"),
    make_option("--neighbourhood_with_replacement", type = "logical", default = TRUE, help = "The random seed"),
    make_option("--neighbourhood_sample_size_type", type = "logical", default = FALSE, help = "The random seed"),
    make_option("--neighbourhood_sample_size", type = "numeric", default = 0, help = "The random seed")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

writeLines("c OPTIONS")
print(opt)


budget <- opt$budget

fn <- parse_instance_file(paste(opt$instances_path, "/", opt$instance, sep = "")) # utils.R
fn <- smoof::addLoggingWrapper(fn)

writeLines("c ALGORITHM IPLS")

# GSEMO(fn, budget = 2500, frequency = frequency)

if (opt$pls_assure_n_rounds == 0) {
    pls_assure_n_rounds <- NULL
} else {
    pls_assure_n_rounds <- opt$pls_assure_n_rounds
}

if (opt$pls_max_rounds == 0) {
    pls_max_rounds <- NULL
} else {
    pls_max_rounds <- opt$pls_max_rounds
}

if (opt$neighbourhood_sample_size == 0) {
    neighbourhood_sample_size <- NULL
} else {
    neighbourhood_sample_size <- opt$neighbourhood_sample_size
}

# we need to reset the logging wraper
# wrappedFN <- loggingWrapper(fn)
wrappedFN <- minimizeWrapper(fn)

set.seed(opt$seed)
optimizer <- IPLS(
    wrappedFN,
    budget = budget,
    n_init_samples = opt$n_init_samples,
    mutator = opt$mutator,
    mutBitflip_p = opt$mutBitflip_p,
    mutBitflipPower_beta = opt$mutBitflipPower_beta,
    pls_assure_n_rounds = pls_assure_n_rounds,
    pls_max_rounds = pls_max_rounds,
    neighbourhood_size = opt$neighbourhood_size,
    neighbourhood_with_replacement = opt$neighbourhood_with_replacement,
    neighbourhood_sample_size = neighbourhood_sample_size,
    frequency = opt$population_frequency
)

# population <- do.call(rbind.data.frame, optimizer$last.population)
# for (dim in 1:length(population)) {
#     names(population)[dim] <- paste0("x", as.character(dim))
# }

population <- NULL

archive_fitness <- t(smoof::getLoggedValues(fn)$obj.vals)

measures <- compute_performance_metrics(population, archive_fitness, opt$instance) # utils
print_measures(measures) # utils

data <- abs(measures$HV)

# Create tibble with data and metadata
results_tibble <- tibble(
    data = data,
    algorithm = "IPLS",
    seed = opt$seed,
    instance = opt$instance
)

# Write tibble to CSV file
write.csv(results_tibble, file = file.path(opt$results_path, paste0("IPLS_", opt$instance, "_", opt$seed, ".csv")), row.names = FALSE)
