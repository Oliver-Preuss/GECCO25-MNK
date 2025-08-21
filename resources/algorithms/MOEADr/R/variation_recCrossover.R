variation_recCrossover <- function(X, ...) {
  # shuffle parents
  parents1 <- X[sample(1:nrow(X)), ]
  parents2 <- X[sample(1:nrow(X)), ]

  # get cutoff points
  idx <- sample.int(n = ncol(X), size = nrow(X), replace = TRUE)

  children <- matrix(0, nrow = nrow(X), ncol = ncol(X))
  for (i in 1:nrow(X)) {
    cutoff <- idx[[i]]
    children[i, ] <- parents1[i, ]
    children[i, 1:cutoff] <- parents2[i, 1:cutoff]
  }
  return(children)
}
