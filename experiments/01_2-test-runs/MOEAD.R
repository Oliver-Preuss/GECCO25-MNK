library(smoof)
library(devtools)
library(optparse)
library(tidyverse)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    setwd(wd)
}

load_all("../../resources/algorithms/MOEADr/")
source("utils.R")


make_vectorized_smoof_fun <- function(myfun, ...) {
    force(myfun)
    function(X, ...) {
        t(apply(X, MARGIN = 1, FUN = myfun))
    }
}

# ARGUMENTS
option_list <- list(
    make_option("--instance", type = "character", default = "NK_n_50_k_5_random_inst_1_NK_n_50_k_8_random_inst_1", help = "instance"),
    make_option("--instances_path", type = "character", default = "./instances_train", help = "The path to the instances"),
    make_option("--budget", type = "numeric", default = 10000L, help = "The number of function calls"),
    make_option("--seed", type = "numeric", default = 1, help = "The random seed"),
    make_option("--results_path", type = "character", default = "./", help = "The path to save the results"),
    ##### ARGS
    make_option("--population_size", type = "numeric", default = 200, help = ""),
    make_option("--recombinator", type = "character", default = "recCrossover", help = "recCrossover recUnifCrossover"),
    make_option("--recUnifCrossover_p", type = "numeric", default = 0.5, help = "used in recUnifCrossover"),
    make_option("--mutator", type = "character", default = "mutBitflip", help = "mutBitflip mutBitflipPower"),
    make_option("--mutBitflip_p", type = "numeric", default = 1 / 50, help = "used in bitflip"),
    make_option("--mutBitflipPower_beta", type = "numeric", default = 2.5, help = "used in bitflipPower"),
    make_option("--neighbor", type = "character", default = "x", help = "lambda, x"),
    ##### We do not configure these parameters
    make_option("--decomp", type = "character", default = "SLD", help = "SLD, Uniform"),
    make_option("--T", type = "numeric", default = 20, help = "used in neighbor"),
    make_option("--deltap", type = "numeric", default = 1, help = "used in neighbor"),
    make_option("--aggfunction", type = "character", default = "wt", help = "wt, awt, pbi"),
    make_option("--theta", type = "numeric", default = 17, help = "used in pbi"),
    make_option("--update", type = "character", default = "best", help = "standard, best, restricted"),
    make_option("--archive", type = "numeric", default = 0, help = "used in update"),
    make_option("--nr", type = "numeric", default = 1L, help = "used in update: best, restricted"),
    make_option("--Tr", type = "numeric", default = 5L, help = "used in update: best"),
    make_option("--scale", type = "character", default = "simple", help = "none, simple")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

writeLines("c OPTIONS")
print(opt)

writeLines("c ALGORITHM MOEAD")

set.seed(opt$seed)

M <- 2L
N <- 50L

fn <- parse_instance_file(paste(opt$instances_path, "/", opt$instance, sep = "")) # utils.R
fn <- smoof::addLoggingWrapper(fn)

population_size <- opt$population_size

problem <- list(
    name = "objfun",
    xmin = rep(0, N),
    xmax = rep(1, N),
    m = M,
    binary = TRUE
)

decomp <- list(name = opt$decomp)
if (decomp$name == "SLD") decomp$H <- population_size - 1 # <-- yields N = 100
if (decomp$name == "Uniform") decomp$N <- population_size

neighbors <- list(
    name = opt$neighbor,
    T = opt$T,
    delta.p = opt$deltap # only used for lambda and x, but does not seem to have effect
)

aggfun <- list(name = opt$aggfunction)
if (aggfun$name == "pbi") aggfun$theta <- opt$theta

# variation
recombinator <- list(
    name = opt$recombinator
)
if (opt$recombinator == "recUnifCrossover") {
    recombinator$p <- opt$recUnifCrossover_p
}

if (opt$mutator == "mutBitflip") {
    mutator <- list(
        name = "bitflip",
        p = opt$mutBitflip_p
    )
} else if (opt$mutator == "mutBitflipPower") {
    mutator <- list(
        name = "bitflipPower",
        beta = opt$mutBitflipPower_beta
    )
}

variation <- list(
    recombinator,
    mutator
)


# catch forbidden parameter combinations
if (opt$Tr > opt$T) {
    opt$Tr <- opt$T
}
update <- list(
    name = opt$update,
    UseArchive = as.logical(opt$archive)
)
if (update$name != "standard") update$nr <- opt$nr
if (update$name == "best") update$Tr <- opt$Tr

scaling <- list(name = opt$scale)
constraint <- list(name = "none")
stopcrit <- list(list(
    name = "maxeval",
    maxeval = opt$budget
))
showpars <- list(
    show.iters = "none"
)

wrappedFN <- minimizeWrapper(fn)
objfun <- make_vectorized_smoof_fun(wrappedFN)
optimizer <- moead(
    problem = problem,
    decomp = decomp,
    aggfun = aggfun,
    neighbors = neighbors,
    variation = variation,
    update = update,
    constraint = constraint,
    scaling = scaling,
    stopcrit = stopcrit,
    showpars = showpars,
    seed = opt$seed
)

population <- as.data.frame(optimizer$X)
population.obj <- abs(as.data.frame(optimizer$Y))

archive_fitness <- t(smoof::getLoggedValues(fn)$obj.vals)

measures <- compute_performance_metrics(population, archive_fitness, opt$instance) # utils
print_measures(measures) # utils

data <- abs(measures$HV)

# Create tibble with data and metadata
results_tibble <- tibble(
    data = data,
    algorithm = "MOEAD",
    seed = opt$seed,
    instance = opt$instance
)

# Write tibble to CSV file
write.csv(results_tibble, file = file.path(opt$results_path, paste0("MOEAD_", opt$instance, "_", opt$seed, ".csv")), row.names = FALSE)
