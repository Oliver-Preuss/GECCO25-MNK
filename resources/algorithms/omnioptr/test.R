library(devtools)
library(smoof)

library(rstudioapi)
if (rstudioapi::isAvailable()) {
  wd <- dirname(rstudioapi::getActiveDocumentContext()$path)
  setwd(wd)
}

load_all(".")

fn <- smoof::makeMNKFunction(2, 5, c(1, 1))
print(fn)
set.seed(1)
# fn <- smoof::makeHimmelblauFunction()
res <- omniopt(fn,
  pop.size = 100,
  n.gens = 10000,
  var.space.niching = TRUE,
  frequency = 1,
  delta = 0.001,
  envir = environment(),
  verbose = FALSE,
  ###
  # p.mut.bin = 1 / smoof::getNumberOfParameters(fn),
  p.mut.bin = 0,
  mut.beta.bin = 1.5
)
print(t(res$obj))
plot(t(res$obj))

# for (i in 1:length(res$history)) {
#   e <- res$history[[i]]
#   if (is.null(e)) {
#     next
#   }
#   plot(fn) # , main = sprintf("Iteration %i", i))
#   points(t(e$dec))
#   Sys.sleep(0.1)
# }
# stop()


# fn <- smoof::makeZDT2Function(dimensions = 4L)
# res <- omniopt(fn, 100, 1000, var.space.niching = TRUE, delta = 0.001, p.cross = 0.9, envir = environment())

# plot(t(res$obj))
# pairs(t(res$dec))
