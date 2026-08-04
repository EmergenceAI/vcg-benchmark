# Metric package layout

Metric computation is organized first by language backend and then by
benchmark stage:

```text
metrics/
  __init__.py
  catalog.py
  dafny/
    specgen.py
    adapters/
      veriequiv.py
  lean/
    specgen.py
    fast.py
    verina.py
    proofgen.py
    batch.py
    adapters/
      gted.py
      gted_worker.py
      gted_batch_worker.py
      leaninteract.py
      leaninteract_worker.py
      mathesis.py
```

`vcg_benchmark.metrics` is the stable public dispatch API. New metrics belong
in the appropriate backend/stage module, and their public definitions belong
in `catalog.py`.

There are no root-level compatibility aliases. Internal code and tests import
the canonical modules under `vcg_benchmark.metrics`.

Adapters and worker entry points for optional research implementations live
beside the backend metrics that own them. The generic subprocess protocol used
by multiple integrations lives in `metrics/external.py`.
