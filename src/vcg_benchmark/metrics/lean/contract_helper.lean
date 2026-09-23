-- Lean checks the executable decision procedure after wrapper reduction.
macro "vcg_decidable" : tactic => `(tactic| infer_instance)
