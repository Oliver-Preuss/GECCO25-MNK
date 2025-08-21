library(smoof)
library(optparse)
library(tidyverse)
library(devtools)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    print(wd)
    setwd(wd)
}

load_all("../../resources/algorithms/omnioptr/")

source("utils.R")

# ARGUMENTS
option_list <- list(
    make_option("--instance", type = "character", default = "NK_n_50_k_8_random_inst_4_NK_n_50_k_9_random_inst_4", help = "instance"),
    make_option("--instances_path", type = "character", default = "./instances_valid", help = "The path to the instances"),
    make_option("--budget", type = "numeric", default = 250000, help = "The number of function calls"),
    make_option("--seed", type = "numeric", default = 11, help = "The random seed"),
    make_option("--results_path", type = "character", default = "./", help = "The path to save the results"),
    ##### ARGS
    make_option("--population_size", type = "numeric", default = 1000, help = ""),
    make_option("--mutator", type = "character", default = "mutBitflip", help = "mutBitflip mutBitflipPower"),
    make_option("--mutBitflip_p", type = "numeric", default = 0.07434441104216559, help = ""),
    make_option("--mutBitflipPower_beta", type = "numeric", default = 1.5, help = ""),
    make_option("--p_cross_bin", type = "numeric", default = 0.6212851496064682, help = ""),
    make_option("--mate", type = "character", default = "normal", help = "[normal, restricted]"),
    make_option("--delta", type = "numeric", default = 0.00006611513561944693, help = ""),
    make_option("--space_niching", type = "character", default = "obj", help = "var, obj, both")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

writeLines("c OPTIONS")
print(opt)

set.seed(opt$seed)
source("utils.R")
fn <- parse_instance_file(paste(opt$instances_path, "/", opt$instance, sep = "")) # utils.R
wrappedFN <- minimizeWrapper(fn)

population_size <- round(opt$population_size / 4) * 4 # NOTE: requireed to always be a multiple of 4
print(population_size)
budget <- floor(opt$budget / population_size)

var.space.niching <- FALSE
if (opt$space_niching == "var" || opt$space_niching == "both") {
    var.space.niching <- TRUE
}

obj.space.niching <- FALSE
if (opt$space_niching == "obj" || opt$space_niching == "both") {
    obj.space.niching <- TRUE
}

if (opt$mutator == "mutBitflip") {
    p.mut.bin <- opt$mutBitflip_p
    mut.beta.bin <- opt$mutBitflipPower_beta
} else if (opt$mutator == "mutBitflipPower") {
    p.mut.bin <- 0
    mut.beta.bin <- opt$mutBitflipPower_beta
}

writeLines("c ALGORITHM OmniOptimizer")
optimizer <- omniopt(
    wrappedFN,
    pop.size = population_size, # 4 * opt$pop_size, # NOTE: requireed to always be a multiple of 4
    n.gens = budget,
    frequency = budget,
    seed = opt$seed / .Machine$integer.max, # omnioptimizer requires seed in [0,1]
    verbose = FALSE,
    # ARGS
    p.mut.bin = p.mut.bin,
    mut.beta.bin = mut.beta.bin,
    p.cross.bin = opt$p_cross_bin, # does not have any effect?
    delta = opt$delta,
    var.space.niching = var.space.niching,
    obj.space.niching = obj.space.niching,
    init = "random",
    mate = opt$mate
)

population <- as.data.frame(t(optimizer$dec))
population.obj <- abs(as.data.frame(t(optimizer$obj)))

measures <- compute_performance_metrics(population, population.obj, opt$instance) # utils
print_measures(measures) # utils

data <- abs(measures$HV)

# Create tibble with data and metadata
results_tibble <- tibble(
    data = data,
    algorithm = "OmniOptimizer",
    seed = opt$seed,
    instance = opt$instance
)

# Write tibble to CSV file
write.csv(results_tibble, file = file.path(opt$results_path, paste0("OmniOptimizer_", opt$instance, "_", opt$seed, ".csv")), row.names = FALSE)


population[985,]
population.obj[985,]

fn(population[985,])
