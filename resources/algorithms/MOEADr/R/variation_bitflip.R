variation_bitflip <- function(X, p, ...) {
  # vls.input.pars <- as.list(sys.call())[-1]
  # p <- vls.input.pars$p
  # X <- vls.input.pars$X
  mut.idx <- matrix(
    runif(nrow(X) * ncol(X)) < p,
    nrow = nrow(X)
  )
  Xls <- X
  Xls[mut.idx] <- 1 - Xls[mut.idx]

  return(Xls)
}
