library(tidyverse)
library(optparse)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
    wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
    setwd(wd)
}

# ARGUMENTS
option_list <- list(
    make_option("--file", type = "character", default = "NSGA-II_NK_n_50_k_7_random_inst_4_NK_n_50_k_7_random_inst_5_1.rds", help = "instance"),
    make_option("--file_path", type = "character", default = "./validate/test-runs", help = "The path to the instances"),
    make_option("--algorithm", type = "character", default = "NSGA-II", help = ""),
    make_option("--seed", type = "character", default = "1", help = ""),
    make_option("--instance", type = "character", default = "NK_n_50_k_7_random_inst_4_NK_n_50_k_7_random_inst_5", help = "")
)

opt_parser <- OptionParser(option_list = option_list)
opt <- parse_args(opt_parser)

# Load RDS file
rds_file <- file.path(opt$file_path, paste0(opt$file))
data <- abs(readRDS(rds_file)$HV)

# Create tibble with data and metadata
results_tibble <- tibble(
    data = data,
    algorithm = opt$algorithm,
    seed = opt$seed,
    instance = opt$instance
)

# Write tibble to CSV file
write.csv(results_tibble, file = file.path(opt$file_path, paste0(opt$file, ".csv")), row.names = FALSE)

