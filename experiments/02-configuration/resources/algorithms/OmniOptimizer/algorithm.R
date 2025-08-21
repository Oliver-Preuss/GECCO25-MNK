library(smoof)
library(optparse)
library(tidyverse)
library(devtools)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    setwd(wd)
}

load_all("../../../../../resources/algorithms/omnioptr/")

source("../utils.R")

# ARGUMENTS
option_list <- list(
    make_option("--instance", type = "character", default = "../../../resources/instances_train/NK_n_50_k_5_random_inst_1_NK_n_50_k_8_random_inst_1", help = "instance"),
    make_option("--budget", type = "numeric", default = 2500L, help = "The number of function calls"),
    make_option("--seed", type = "numeric", default = 2, help = "The random seed"),
    ##### ARGS
    make_option("--population_size", type = "numeric", default = 100, help = ""),
    make_option("--mutator", type = "character", default = "mutBitflip", help = "mutBitflip mutBitflipPower"),
    make_option("--mutBitflip_p", type = "numeric", default = 0.02, help = ""),
    make_option("--mutBitflipPower_beta", type = "numeric", default = 1.5, help = ""),
    make_option("--p_cross_bin", type = "numeric", default = 0.6, help = ""),
    make_option("--mate", type = "character", default = "normal", help = "[normal, restricted]"),
    make_option("--delta", type = "numeric", default = 0.001, help = ""),
    make_option("--space_niching", type = "character", default = "obj", help = "var, obj, both")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

writeLines("c OPTIONS")
print(opt)

set.seed(opt$seed)

fn <- parse_instance_file(opt$instance) # utils.R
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
