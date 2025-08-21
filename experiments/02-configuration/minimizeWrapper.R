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
