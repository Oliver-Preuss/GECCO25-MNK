library(tidyverse)

results_path <- "/scratch/hpc-prf-moaacs/opreuss/mnk-aas/validate/train-runs"
csv_path <- "/scratch/hpc-prf-moaacs/opreuss/mnk-aas/validate"

results <- list.files(results_path)

df <- list()
i = 1
for (result in results) {
    print(paste(i, "/", length(results), sep = ""))
    instance <- str_extract(result, "NK_n_50_k_[0-9]+_random_inst_[0-9]+_NK_n_50_k_[0-9]+_random_inst_[0-9]+")
    algorithm <- str_extract(result, "(SMS-EMOA|MOEAD|GSEMO|NSGA-II|OmniOptimizer|IPLS)")
    validation_seed <- str_extract(str_extract(result, "seed-[0-9]+"), "[0-9]+")
    config_id <- str_extract(str_extract(result, "config-[0-9]+"), "[0-9]+")

    measures <- readRDS(paste(results_path, "/", result, sep = ""))
    HV <- abs(measures$HV)

    data <- data.frame(
        algorithm = algorithm,
        instance = instance,
        validation_seed = validation_seed,
        config_id = config_id,
        HV = HV
    )

    df[[i]] <- data
    i = i + 1
}

df <- as.data.frame(do.call(rbind, df))

write.csv(df, file = paste(csv_path, "/results-valid-train1.csv", sep = ""), row.names = FALSE)

