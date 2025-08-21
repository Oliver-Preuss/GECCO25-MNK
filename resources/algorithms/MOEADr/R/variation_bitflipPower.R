variation_bitflipPower <- function(X, beta, ...) {
    n <- ncol(X)
    Xls <- t(apply(X, 1, function(row) {
        p <- sample_truncated_powerlaw(1, xmin = 1, xmax = n / 2, beta = beta) / n
        mut.idx <- runif(n) < p
        row[mut.idx] <- 1 - row[mut.idx]
        return(row)
    }))
    return(Xls)
}

sample_truncated_powerlaw <- function(n, xmin, xmax, beta = 1.5) {
    checkmate::assert_count(n)
    xmin <- checkmate::asInteger(xmin, lower = 1)
    xmax <- checkmate::asInteger(xmax, lower = xmin + 1)
    checkmate::assert_number(beta, lower = 1)

    # sample random uniform number from U(0,1)
    u <- runif(n, min = 0, max = 1)
    # sample from truncated distribution via the inverse method
    fac <- (xmax / xmin)^(1 - beta) - 1
    xmin * (1 + u * fac)^(1 / (1 - beta))
}
