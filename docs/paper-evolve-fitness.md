## Multi-objective fitness weighting with turnover penalty

Paper evolve optimizer now applies weighted fitness: primary return term
minus scaled turnover penalty. Coefficients alpha=0.7, beta=0.3 chosen
to balance growth versus cost on test vectors. Update only the fitness
call site; no execution paths or secrets touched. CI remains green.
