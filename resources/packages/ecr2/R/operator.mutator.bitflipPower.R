#' @title
#' Bitplip mutator.
#'
#' @description
#' This operator works only on binary representation and flips each bit
#' with a given probability \eqn{p \in (0, 1)}. Usually it is recommended to
#' set \eqn{p = \frac{1}{n}} where \eqn{n} is the number of bits in the
#' representation.
#'
#' @references
#' [1] Eiben, A. E. & Smith, James E. (2015). Introduction to Evolutionary
#' Computing (2nd ed.). Springer Publishing Company, Incorporated. 52.
#'
#' @param ind [\code{binary}]\cr
#'   Binary vector, i.e., vector with elements 0 and 1 only.
#' @param p [\code{numeric(1)}]\cr
#'   Probability to flip a single bit.
#'   Default is \code{0.1}.
#' @return [\code{binary}]
#' @family mutators
#' @export
mutBitflipPower <- makeMutator(
  mutator = function(ind, beta = 1.5) {
    n <- length(ind)
    p <- sample_truncated_powerlaw(1, xmin = 1, xmax = n / 2, beta = beta) / n
    mut.idx <- runif(n) < p
    ind[mut.idx] <- 1 - ind[mut.idx]
    return(ind)
  },
  supported = "binary"
)


#' @title
#' Sample random numbers from a power-law distribution
#'
#' @description
#' This method uses the \emph{inverse method} to sample from a truncated power-law
#' distribution with minimal value \eqn{x_{min}}, maximum value \eqn{x_{max}} and
#' parameter \eqn{\beta > 1}. The probability to sample a value \eqn{x \in \{x_{min}, x_{min}+1, \ldots, x_{max}-1, x_{max}}}
#' is \deqn{Pr(x) = Cx^{-\beta}} where \eqn{C} is a normalisation constant.
#'
#' @references
#' [1]
#'
#' @param n [integer(1)]\cr
#'   Desired number of samples.
#' @param xmin [integer(1)]\cr
#'   Lower bound.
#' @param xmax [integer(1)]\cr
#'   Upper bound.
#' @param beta [numeric(1)]\cr
#'   Power-law exponent. Note that \eqn{\beta > 1} is required.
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
