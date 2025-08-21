variation_recUnifCrossover <- function(X, p, ...) {
  parent1.inds <- sample.int(n = nrow(X), size = nrow(X), replace = FALSE)
  parent2.inds <- sample.int(n = nrow(X), size = nrow(X), replace = FALSE)

  mask <- matrix(
    runif(nrow(X) * ncol(X)) < p,
    nrow = nrow(X)
  )

  Xls <- X[parent1.inds, ]
  Xls[mask] <- X[parent2.inds, ][mask]
  return(Xls)
}
