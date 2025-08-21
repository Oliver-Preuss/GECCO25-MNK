library(smoof)
library(optparse)
library(tidyverse)
library(devtools)
# library(ecr)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    setwd(wd)
}

source("utils.R")

load_all("../../resources/packages/ecr2/")
# load_all("./resources/packages/ecr2/")

# ARGUMENTS
option_list <- list(
    make_option("--instance", type = "character", default = "NK_n_50_k_5_random_inst_1_NK_n_50_k_8_random_inst_1", help = "instance"),
    make_option("--instances_path", type = "character", default = "./instances_train", help = "The path to the instances"),
    make_option("--budget", type = "numeric", default = 10000, help = "The number of function calls"),
    make_option("--seed", type = "numeric", default = 1, help = "The random seed"),
    make_option("--results_path", type = "character", default = "./", help = "The path to save the results"),
    ##### ARGS
    make_option("--population_size", type = "numeric", default = 4, help = ""),
    make_option("--mutator", type = "character", default = "mutBitflip", help = "mutBitflip mutBitflipPower"),
    make_option("--mutBitflip_p", type = "numeric", default = 0.02, help = ""),
    make_option("--mutBitflipPower_beta", type = "numeric", default = 10, help = ""),
    make_option("--recombinator", type = "character", default = "recCrossover", help = "recCrossover recUnifCrossover"),
    make_option("--recUnifCrossover_p", type = "numeric", default = 0.5, help = "")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

writeLines("c OPTIONS")
print(opt)

# SET SEED
set.seed(opt$seed)

M <- 2L
N <- 50L

fn <- parse_instance_file(paste(opt$instances_path, "/", opt$instance, sep = "")) # utils.R
fn <- smoof::addLoggingWrapper(fn)

fn.lower <- smoof::getLowerBoxConstraints(fn)
fn.upper <- smoof::getUpperBoxConstraints(fn)

if (opt$mutator == "mutBitflip") {
    mutator <- setup(mutBitflip, p = opt$mutBitflip_p)
} else if (opt$mutator == "mutBitflipPower") {
    mutator <- setup(mutBitflipPower, beta = opt$mutBitflipPower_beta)
}

if (opt$recombinator == "recUnifCrossover") {
    recombinator <- setup(recUnifCrossover, p = opt$recUnifCrossover_p)
} else {
    recombinator <- setup(recCrossover)
}

population_size <- opt$population_size

writeLines("c ALGORITHM NSGA-II")

# we need to reset the logging wraper
set.seed(opt$seed)

optimizer <- ecr::ecr(
    fn,
    representation = "binary",
    n.bits = N,
    n.objectives = M,
    lower = fn.lower,
    upper = fn.upper,
    terminators = list(stopOnEvals(max.evals = opt$budget)),
    # ADD parameters here
    mu = population_size,
    lambda = population_size,
    mutator = mutator,
    recombinator = recombinator,
    survival.strategy = "plus",
    parent.selector = selSimple,
    survival.selector = selNondom,
    log.pop = FALSE
)

population <- do.call(rbind.data.frame, optimizer$last.population)
for (dim in 1:length(population)) {
    names(population)[dim] <- paste0("x", as.character(dim))
}


archive_fitness <- t(smoof::getLoggedValues(fn)$obj.vals)

population.obj <- t(apply(population, 1, fn))

measures <- compute_performance_metrics(population, archive_fitness, opt$instance) # utils
print_measures(measures) # utils

data <- abs(measures$HV)

# Create tibble with data and metadata
results_tibble <- tibble(
    data = data,
    algorithm = "NSGA-II",
    seed = opt$seed,
    instance = opt$instance
)

# Write tibble to CSV file
write.csv(results_tibble, file = file.path(opt$results_path, paste0("NSGA-II_", opt$instance, "_", opt$seed, ".csv")), row.names = FALSE)
