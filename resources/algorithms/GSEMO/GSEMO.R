library(tidyverse)

GSEMO <- function(fn, budget, frequency = NULL, N, mutator, mutBitflip_p = 1 / N, mutBitflipPower_beta = 1.5) {
    # mutation_probability int [1,n] 1
    col_names <- c(paste("X", 1:50, sep = ""), paste("Y", 1:2, sep = ""))
    x <- as_tibble((matrix(sample(c(0, 1), 50, replace = TRUE), ncol = 50)))
    y <- t(apply(x, 1, fn))
    archive <- as_tibble(cbind(x, y))
    colnames(archive) <- col_names

    if (!is.null(frequency)) {
        trajectory <- list()
        traj_i <- 1
    }

    for (i in 1:(budget - 1)) {
        parent <- archive[sample(1:nrow(archive), 1), ]
        parent_bits <- parent %>% select(X1:X50)

        mutation_probability <- getMutationProbability(mutator, mutBitflip_p, mutBitflipPower_beta, N)
        mut.idx <- runif(ncol(parent_bits)) < mutation_probability
        # if we do not mutate no need to evaluate
        if (sum(mut.idx) == 0) next

        offspring_bits <- parent_bits
        offspring_bits[mut.idx] <- 1 - offspring_bits[mut.idx]

        offspring_fitness <- t(fn(offspring_bits))
        offspring <- as_tibble(cbind(offspring_bits, offspring_fitness))
        colnames(offspring) <- col_names

        archive <- rbind(archive, offspring)
        archive <- dplyr::distinct(archive)
        popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))
        archive <- archive[popnondom, ]

        if (!is.null(frequency) && i %% frequency == 0) {
            trajectory[[traj_i]] <- archive
            traj_i <- traj_i + 1
        }
    }
    if (!is.null(frequency)) {
        trajectory[[traj_i]] <- archive
        return(list(archive = archive, trajectory = trajectory))
    }
    return(list(archive = archive))
}

getMutationProbability <- function(mutator, mutBitflip_p, mutBitflipPower_beta, N) {
    if (mutator == "mutBitflip") {
        return(mutBitflip_p)
    } else if (mutator == "mutBitflipPower") {
        return(sample_truncated_powerlaw(n = 1, xmin = 1, xmax = N / 2, beta = mutBitflipPower_beta) / N)
    }
}

sample_truncated_powerlaw <- function(n, xmin, xmax, beta = 1.5) {
    # sample random uniform number from U(0,1)
    u <- runif(n, min = 0, max = 1)
    # sample from truncated distribution via the inverse method
    fac <- (xmax / xmin)^(1 - beta) - 1
    xmin * (1 + u * fac)^(1 / (1 - beta))
}
