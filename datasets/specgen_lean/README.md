# specgen_lean

Repo-local VCG benchmark dataset split.

- Split: `train`
- Rows: 6073
- Stage counts: `{'specgen': 6073}`
- Language counts: `{'lean4': 6073}`

The row schema is shared across all local benchmark datasets:

```text
input, output, language, stage, source_dataset, source_split, source_id, task_family_id, license, metadata_json
```

Source dataset distribution is recorded in `manifest.json`.
