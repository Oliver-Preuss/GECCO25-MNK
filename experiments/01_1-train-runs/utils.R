library(smoof)
library(ecr3vis)
library(tidyverse)
library(ecr)

# necessary to load some functions

parse_instance_file <- function(filename) {
    content <- readChar(filename, nchars = file.info(filename)$size)
    obj.fn <- eval(parse(text = content))
    obj.fn <- smoof::addCountingWrapper(obj.fn)
    return(obj.fn)
}

print_and_save_solution_set <- function(solution_set) {
    writeLines("s SOLUTION SET (not showed)")
    print(solution_set)
    if (!is.null(opt$save_solution)) {
        writeLines("Save to file")
        save(solution_set, file = opt$save_solution)
        # write.table(solution_set, file = opt$save_solution)
    }
}

compute_performance_metrics <- function(dec.space, obj.space, instance_path) {
    # Get reference data
    # dec.space <- dec.space
    # obj.space <- obj.space

    popnondom <- ecr::nondominated(t(as.matrix(-obj.space)))
    obj.space.nd <- obj.space[popnondom, ]
    # dec.space.nd <- dec.space[popnondom, ]

    # instance.name <- tail(unlist(strsplit(instance_path, "/")), n = 1)

    ref.point <- c(0, 0)

    # load(paste("/scratch/tmp/o_preu01/MNK-landscapes/reference-sets/", instance.name, "_ref-set.RData", sep = "")) # loads populationnd
    # load(paste("../../../../05-references/reference-sets/", instance.name, "_ref-set.RData", sep = "")) # loads populationnd
    # reference <- populationnd %>% dplyr::mutate(across(X1:X50, as.numeric))

    # ref.set <- reference %>% select(X1:X50)
    # ref.front <- reference %>% select(Y1:Y2)

    hv <- ecr3vis::hv(t(as.matrix(-obj.space.nd)), ref.point)
    # writeLines(paste("c hv: ", hv, sep = ""))

    # ref.hv <- ecr3vis::hv(t(as.matrix(-ref.front)), ref.point)

    # rel.hv <- hv / ref.hv
    # writeLines(paste("c rel.hv: ", rel.hv, sep = ""))

    # igd.obj <- ecr3vis::igd(t(as.matrix(obj.space.nd)), t(as.matrix(ref.front)))
    # igdp.obj <- ecr3vis::igdp(t(as.matrix(obj.space.nd)), t(as.matrix(ref.front)))
    # writeLines(paste("c igd.obj: ", igd.obj, sep = ""))
    # writeLines(paste("c igdp.obj: ", igdp.obj, sep = ""))
    # igd.dec <- ecr3vis::igd(t(as.matrix(dec.space.nd)), t(as.matrix(ref.set)))

    # writeLines(paste("c igd.dec: ", igd.dec, sep = ""))

    measures <- list(
        HV = -hv
        # HVN = -rel.hv,
        # IGD = igd.obj,
        # IGDP = igdp.obj,
        # IGDX = igd.dec
    )

    return(measures)
}

print_measures <- function(measures) {
    writeLines("s MEASURES")
    writeLines(paste("s HV", as.character(measures$HV)))
    # writeLines(paste("s HVN", as.character(measures$HVN)))
    # writeLines(paste("s IGD", as.character(measures$IGD)))
    # writeLines(paste("s IGDP", as.character(measures$IGDP)))
    # writeLines(paste("s IGDX", as.character(measures$IGDX)))
}

plot_solutions <- function(solution_set, fn, instance_path) {
    measures <- compute_performance_metrics(solution_set, fn, instance_path)

    load("refdata.RData")

    reference.front <- references[[instance_name]]$approxfront
    reference.front <- t(data.matrix(reference.front))

    reference.point <- smoof::getRefPoint(fn)
}

# MNK function stuff

library(readr)
library(stringr)
# library(smoof)

# wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
# setwd(wd)

make_NK_for_smoof <- function(files) {
    funs <- lapply(files, function(fileName) {
        N <- as.numeric(str_extract_all(str_extract_all(fileName, "n_[0-9]+"), "\\(?[0-9.]+\\)?")[[1]])
        K <- as.numeric(str_extract_all(str_extract_all(fileName, "k_[0-9]+"), "\\(?[0-9.]+\\)?")[[1]])

        file <- read_lines(fileName)

        links <- loadLinks(file, 0, N, K)
        links <- list(lapply(1:N, function(i) links[i, 2:ncol(links)]))

        values <- loadValues(file, N + 1, N)
        values <- list(lapply(1:N, function(i) values[i, ]))

        links_and_values <- list(
            rho = 0,
            M = 1L,
            N = N,
            K = list(rep(K, N)),
            links = links,
            values = values
        )

        smoof:::makeNKFunctionInternal(links_and_values, m = 1L)
    })

    smoof:::makeMNKFunctionInternalFromFunctions(funs)
}

loadLinks <- function(file, pointer, N, K) {
    links <- c()
    for (i in 1:N) {
        row <- as.numeric(str_extract_all(file[pointer + i], "\\(?[0-9]+\\)?")[[1]])
        links <- rbind(links, row)
    }
    links
}

loadValues <- function(file, pointer, N) {
    values <- c()
    for (i in 1:N) {
        row <- as.numeric(str_extract_all(file[pointer + i], "\\(?[0-9.]+\\)?")[[1]])
        values <- rbind(values, row)
    }
    values
}

bitsToInt <- function(x) {
    packBits(rev(c(rep(FALSE, 32 - length(x) %% 32), as.logical(x))), "integer")
}

make_NK <- function(fileName) {
    N <- as.numeric(str_extract_all(str_extract_all(fileName, "n_[0-9]+"), "\\(?[0-9.]+\\)?")[[1]])
    K <- as.numeric(str_extract_all(str_extract_all(fileName, "k_[0-9]+"), "\\(?[0-9.]+\\)?")[[1]])

    file <- read_lines(fileName)

    links <- loadLinks(file, 0, N, K)

    values <- loadValues(file, N + 1, N)

    fn <- function(x) {
        res <- 0.0
        for (n in 1:N) {
            # check which bits that are linked are 1
            activeLinks <- array(0, dim = (K + 1))
            for (k in 1:(K + 1)) {
                if (x[(links[n, k] + 1)] == 1) {
                    activeLinks[[k]] <- 1
                }
            }
            activeLinks <- rev(activeLinks)
            bitsToInt(activeLinks)
            offset <- bitsToInt(activeLinks)
            val <- values[n, offset + 1]
            res <- res + val
        }
        res / N
    }

    structure(
        fn,
        N = N, K = K,
        links = links,
        values = values
    )
}

make_hetMNK <- function(files) {
    functions <- vector("list", length(files))
    for (m in 1:length(files)) {
        functions[[m]] <- make_NK(files[m])
    }

    fn <- function(x) {
        # print(x)
        solutions <- c()
        for (m in 1:length(functions)) {
            solutions <- c(solutions, functions[[m]](x))
        }
        solutions
    }

    dim <- attributes(functions[[1]])$N
    par.set <- makeParamSet(makeIntegerVectorParam("x", len = dim, lower = 0, upper = 1))

    makeMultiObjectiveFunction(
        name = "hetMNK",
        fn = fn,
        minimize = c(rep(F, length(functions))),
        n.objectives = length(functions),
        par.set = par.set,
    )
}



class(make_hetMNK) <- c("function", "smoof_generator")
attr(make_hetMNK, "name") <- c("Set of hetMNK function(s)")
attr(make_hetMNK, "type") <- c("multi-objective")
attr(make_hetMNK, "tags") <- c("multi-objective")



minimizeWrapper <- function(fn) {
    n.obj <- getNumberOfObjectives(fn)
    n.pars <- getNumberOfParameters(fn)

    force(fn)
    force(n.pars)
    force(n.obj)

    wrapped.fn <- function(x, ...) {
        return(fn(x) * -1)
    }
    class(wrapped.fn) <- c("smoof_logging_function", "smoof_wrapped_function", "smoof_function")
    return(wrapped.fn)
}
