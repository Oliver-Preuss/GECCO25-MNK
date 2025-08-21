library(tidyverse)
library(bit64)

# Restart probability: Fixed, None (when no improvement), Temperature
# Neighbourhood definition/generataion
# Greedy/Exhaustive
# Stopping criterium IPLS

# Helper functions
# Convert bitstrings (rows) to integer64
bv2i <- function(bit_vectors) {
    bit_vectors <- t(apply(bit_vectors, 1, rev))
    return(as.integer64(apply(bit_vectors, 1, function(bv) sum(bv * 2^(seq_along(bv) - 1)))))
}

# DEVELOPMENT Test function
# fn  <- function(x){
#     vals <- c(bit_vector_to_int(x), sum(!x))
#     return(vals)
# }

# Neighbourhood function (Hamming Distance k-neighbourhood (with sampling))
hamming_neighbourhood <- function(n = 1, size = NULL, with_replacement = TRUE) {
    inner_function <- function(x) {
        cnames <- NULL
        if (is.tibble(x)) {
            cnames <- colnames(x)
            x <- as.vector(as.matrix(x))
        }

        # Find all neighbours of a solution
        neighbours <- combn(seq_along(1:length(x)), n)
        rownames(neighbours) <- NULL

        ## Mutate actual parent
        nsize <- ncol(neighbours)
        if (n == 1) {
            indices <- cbind(1:nsize, as.vector(neighbours))
        } else {
            indices <- cbind(rep(1:nsize, each = nrow(neighbours)), as.vector(neighbours)) # Create index list
        }
        x_n <- matrix(rep(x, nsize), nrow = nsize, byrow = T)
        x_n[indices] <- !x_n[indices] # Flip the bits

        # Recursively find closer neighbourhoods
        if (n > 1 && with_replacement) {
            x_n <- rbind(x_n, hamming_neighbourhood(n - 1, NULL)(x))
        }

        # Shuffle neighbourhood (and limit size)
        if (is.null(size) || size > nrow(x_n)) {
            size <- nrow(x_n)
        }
        x_n <- x_n[sample(nrow(x_n), size), ]

        if (!is.null(cnames)) {
            colnames(x_n) <- cnames
            x_n <- as_tibble(x_n)
        }

        return(x_n)
    }

    return(inner_function)
}

# TODO Block-Flip Neighbourhood: Flip consequtive bits of length n
# TODO Swap Bits: Switch around two bits

IPLS <- function(fn,
                 budget,
                 dimensions = 50,
                 n_init_samples = 1,
                 mutator = "mutBitflip",
                 mutBitflip_p = 0.02,
                 mutBitflipPower_beta = 1.5,
                 pls_assure_n_rounds = NULL,
                 pls_max_rounds = NULL,
                 neighbourhood_size = 1,
                 neighbourhood_with_replacement = TRUE,
                 neighbourhood_sample_size = NULL,
                 frequency = 1000) {
    neighbourhood_fn <- hamming_neighbourhood(
        n = neighbourhood_size,
        size = neighbourhood_sample_size,
        with_replacement = neighbourhood_with_replacement
    )

    total_n_evals <- 0

    seen <- bit64::integer64(0) # Keeps track of evaluated solutions
    explored <- bit64::integer64(0) # Keeps track of explored solutions

    PLS <- function(x,
                    budget,
                    max_rounds = NULL) {
        writeLines("\t > PLS round")
        # TODO allow input candidate,
        # list of explored and
        # archive (can also handle this in wrapper that keeps archive and fn_calls)
        y <- t(apply(x, 1, fn))
        n_evals <- nrow(x)
        # numeric_values <- rlapply(x,  bit_vector_to_int)
        numeric_values <- bv2i(x)
        archive <- as_tibble(cbind(x, y, numeric_values))
        colnames(archive) <- col_names

        statistics <- list(rounds = 0, visited = 1, improvements = 0, skipped = 0)

        seen <<- c(seen, numeric_values)

        while (TRUE) {
            statistics$rounds <- statistics$rounds + 1
            # Stopping criteria
            if (n_evals >= budget) break
            if (!is.null(max_rounds) && statistics$rounds >= max_rounds) break
            candidates <- archive
            if (length(explored) > 0) {
                candidates <- candidates %>% dplyr::filter(!(NUMVAL %in% explored))
            }
            # PLS exhausted
            if (nrow(candidates) == 0) break

            # Get a candidate
            candidate <- candidates %>%
                sample_n(size = 1) %>%
                select(dim_names)
            # Look at neighbours
            neighbours <- neighbourhood_fn(candidate)
            # numeric_values <- rlapply(neighbours, bit_vector_to_int)
            numeric_values <- bv2i(neighbours)

            to_consider <- !(numeric_values %in% seen) # Only consider unvisted
            statistics$skipped <- statistics$skipped + sum(!to_consider)

            if (sum(to_consider) == 0) next # Stop if all seen already
            neighbours <- neighbours[to_consider, ]
            numeric_values <- numeric_values[to_consider]

            # Cutoff to maintain within budget
            if (n_evals + length(numeric_values) > budget) {
                remaining_evals <- budget - n_evals
                neighbours <- neighbours[1:remaining_evals, ]
                numeric_values <- numeric_values[1:remaining_evals]
            }

            # Evaluate
            y <- t(apply(neighbours, 1, fn))
            n_evals <- n_evals + nrow(neighbours)
            seen <<- c(seen, numeric_values[!(numeric_values %in% seen)]) # Register new solutions as seen
            offspring_archive <- as_tibble(cbind(neighbours, y, numeric_values))
            colnames(offspring_archive) <- col_names

            # TODO in a (n-)greedy approach check for for dominance every round
            # This cannot be done post-hoc as later candidates might dominate ealier ones

            # Add Candidates to archive and to ND sorting
            previous_archive_size <- nrow(archive)
            archive <- rbind(archive, offspring_archive)
            # archive <- dplyr::distinct(archive) #This should not happen so we can skip
            popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))

            statistics$visited <- statistics$visited + nrow(offspring_archive)
            statistics$improvements <- statistics$improvements + sum(popnondom[previous_archive_size:length(popnondom)])

            archive <- archive[popnondom, ]

            # TODO in (n-)greedy either set explored when full neighbourhood is explored, or do not allow revisit
            explored <<- c(explored, bv2i(candidate))
        }

        # Repeat until stopping criterium is met  %>% select(where(~NUMVAL))
        # archive <- archive %>% mutate(as.numeric(dim_names))

        # Remove unexplored solutions in archive from seen (which can happen due to early stopping)
        unexplored <- archive$NUMVAL[!(archive$NUMVAL %in% explored)]
        if (length(unexplored) > 0) seen <<- seen[!(seen %in% unexplored)]

        # Print some statistics!
        writeLines(paste("\t\t LS steps", statistics$rounds))
        writeLines(paste("\t\t Evaluations", statistics$visited))
        writeLines(paste("\t\t Improvements", statistics$improvements, ", ratio:", (statistics$improvements / statistics$visited)))
        writeLines(paste("\t\t Skipped (seen) solutions", statistics$skipped, ", ratio:", (statistics$skipped / statistics$visited)))
        writeLines(paste("\t\t Returned archive size", nrow(archive)))
        writeLines(paste("\t\t Unexplored solutions in final archive", length(unexplored)))

        return(list(archive = archive, evals = n_evals))
    }


    # Random initial point(s)
    dim_names <- paste("X", 1:dimensions, sep = "")
    col_names <- c(dim_names, paste("Y", 1:2, sep = ""), "NUMVAL")
    x <- as_tibble((matrix(replicate(n_init_samples, sample(c(T, F), dimensions, replace = T)), ncol = dimensions)))
    archive <- NULL
    iteration <- 0
    while (total_n_evals < budget) {
        iteration <- iteration + 1

        # Compute budget
        pls_budget <- budget - total_n_evals # Remaining budget
        if (!is.null(pls_assure_n_rounds)) {
            if (iteration < pls_assure_n_rounds) {
                pls_budget <- pls_budget %/% (pls_assure_n_rounds + 1 - iteration)
            }
        }

        # Do PLS
        pls_result <- PLS(x, pls_budget, max_rounds = pls_max_rounds)

        total_n_evals <- total_n_evals + pls_result$evals

        # Merge with existing archive
        if (is.null(archive)) {
            archive <- pls_result$archive
        } else {
            archive <- rbind(archive, pls_result$archive)
        }

        old_size <- nrow(archive)
        archive <- dplyr::distinct(archive)
        writeLines(paste(" > Rediscovered ", old_size - nrow(archive), " solutions"))
        popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))
        archive <- archive[popnondom, ]
        writeLines(paste(" > New global archive size", nrow(archive)))

        n_init_samples <- n_init_samples - 1
        if (n_init_samples >= 1) {
            # Use a new random point
            x <- as_tibble((matrix(replicate(n_init_samples, sample(c(T, F), dimensions, replace = T)), ncol = dimensions)))
        } else {
            # Mutate random point from archive (mutation strength)
            repeat{
                x <- archive %>%
                    sample_n(size = 1) %>%
                    select(dim_names)
                mutation_probability <- getMutationProbability(mutator, mutBitflip_p, mutBitflipPower_beta, dimensions)
                flips <- rbinom(dimensions, 1, prob = mutation_probability) == 1
                x[flips] <- !x[flips]
                if (!(bv2i(x) %in% explored)) break # Prevent on revisiting
            }
        }
    }

    archive

    return(list(archive = archive %>% select(!(NUMVAL)), trajectory = list()))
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


# IPLS(fn, 2048, dimensions=50)

# IPLS <- function(fn, budget, n_init_samples, parent_mutation = 5, frequency = 1000) {
#     col_names <- c(paste("X", 1:50, sep = ""), paste("Y", 1:2, sep = ""))
#     x <- as_tibble((matrix(replicate(n_init_samples, sample(c(T, F), 50, replace = T)), ncol = 50)))
#     y <- t(apply(x, 1, fn))
#     archive <- as_tibble(cbind(x, y))
#     colnames(archive) <- col_names
#
#     archive <- dplyr::distinct(archive)
#
#     visited <- apply(archive %>% select(X1:X50), 1, bit_vector_to_int)
#
#     popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))
#     archive <- archive[popnondom, ]
#
#     n_evals <- n_init_samples
#
#     trajectory <- list()
#     traj_i <- 1
#     old_traj_budget <- frequency
#
#     # first do a PLS on all inital nd points
#     neighbors <- c()
#     for (row in 1:nrow(archive)) {
#         parent <- archive[row, ]
#         parent_bits <- parent %>% select(X1:X50)
#
#         for (bit in 1:length(parent_bits)) {
#             parent_nb <- parent_bits
#             parent_nb[bit] <- parent_nb[bit] - 1
#             parent_nb <- abs(parent_nb)
#
#             # if we already visited that solution skip it
#             parent_nb_as_int <- bit_vector_to_int(parent_nb)
#
#             if (parent_nb_as_int %in% visited) next
#             n_evals <- n_evals + 1
#             visited <- c(visited, parent_nb_as_int)
#
#             parent_nb_fitness <- fn(parent_nb)
#             nb <- cbind(parent_nb, t(parent_nb_fitness))
#             neighbors <- rbind(neighbors, nb)
#         }
#     }
#
#     neighbors <- as_tibble(neighbors)
#     colnames(neighbors) <- col_names
#
#     archive <- rbind(archive, neighbors)
#     popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))
#     archive <- archive[popnondom, ]
#
#     # now sample nd arhcive, mutate and do PLS on that individual
#     while (TRUE) {
#         parent <- archive[sample(1:nrow(archive), 1), ]
#         parent_bits <- parent %>% select(X1:X50)
#
#         bits_to_flip <- sample((2:parent_mutation), 1)
#         flip_positions <- sample((1:50), bits_to_flip)
#
#         parent_bits[flip_positions] <- 1 - parent_bits[flip_positions]
#         # parent_bits <- abs(parent_bits)
#
#         if (parent_nb_as_int %in% visited) next
#         neighbors <- c()
#
#         # first evaluate the source of the PLS
#         parent_fitness <- fn(parent_bits)
#         parent <- cbind(parent_bits, t(parent_fitness))
#
#         # init the nieghbors with the parent
#         neighbors <- as_tibble(parent)
#         colnames(neighbors) <- col_names
#
#         # n_evals <- n_evals + 1
#         visited <- c(visited, parent_nb_as_int)
#
#         # perform PLS
#         evals_to_do <- min(budget - n_evals, length(parent_bits))
#         flipped_list <- lapply(1:length(evals_to_do), function(i) {
#             vector <- parent_bits
#             vector[i] <- 1 - vector[i]
#             vector
#         })
#         parent_nbs <- do.call(rbind, flipped_list)
#
#         parent_nbs_as_int <- apply(parent_nbs, 1, bit_vector_to_int)
#         visited <- c(visited, parent_nbs_as_int)
#
#         parent_nbs_fitness <- t(apply(parent_nbs, 1, fn))
#         parent_nbs <- as_tibble(cbind(parent_nbs, parent_nbs_fitness))
#         colnames(parent_nbs) <- col_names
#
#         neighbors <- rbind(neighbors, parent_nbs)
#
#
#         neighbors <- as_tibble(neighbors)
#         colnames(neighbors) <- col_names
#
#         archive <- rbind(archive, neighbors)
#         archive <- dplyr::distinct(archive)
#         popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))
#         archive <- archive[popnondom, ]
#
#         n_evals <- n_evals + evals_to_do + 1
#         # print(n_evals)
#         if (n_evals > budget) {
#             trajectory[[traj_i]] <- archive
#
#             return(list(archive = archive, trajectory = trajectory))
#         }
#
#         if (!is.null(frequency) && n_evals > old_traj_budget + frequency) {
#             trajectory[[traj_i]] <- archive
#             traj_i <- traj_i + 1
#             old_traj_budget <- old_traj_budget + frequency
#         }
#
#
#         # for (bit in 1:length(parent_bits)) {
#         #     parent_nb <- parent_bits
#         #     parent_nb[bit] <- 1 - parent_nb[bit]
#         #     # parent_nb <- abs(parent_nb)
#
#         #     # if we already visited that solution skip it
#         #     parent_nb_as_int <- bit_vector_to_int(parent_nb)
#
#         #     n_evals <- n_evals + 1
#         #     visited <- c(visited, parent_nb_as_int)
#
#         #     parent_nb_fitness <- fn(parent_nb)
#         #     nb <- cbind(parent_nb, t(parent_nb_fitness))
#         #     colnames(nb) <- col_names
#         #     print(n_evals)
#         #     # print(neighbors)
#         #     # print(nb)
#         #     neighbors <- rbind(neighbors, nb)
#         # }
#         # neighbors <- as_tibble(neighbors)
#         # colnames(neighbors) <- col_names
#
#         # archive <- rbind(archive, neighbors)
#         # popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))
#         # archive <- archive[popnondom, ]
#         # print(nrow(archive))
#         # if (n_evals > budget) {
#         #     # neighbors <- as_tibble(neighbors)
#         #     # colnames(neighbors) <- col_names
#
#         #     # archive <- rbind(archive, neighbors)
#         #     # popnondom <- ecr::nondominated(t(as.matrix(archive %>% select(Y1:Y2))))
#         #     # archive <- archive[popnondom, ]
#
#         #     return(archive)
#         # }
#     }
#     trajectory[[traj_i]] <- archive
#
#     return(list(archive = archive, trajectory = trajectory))
# }
