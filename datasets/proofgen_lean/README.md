# proofgen_lean

Repo-local VCG benchmark dataset split.

- Split: `train`
- Rows: 504
- Stage counts: `{'proofgen': 504}`
- Language counts: `{'lean4': 504}`

The row schema is shared across all local benchmark datasets:

```text
input, output, language, stage, source_dataset, source_split, source_id, task_family_id, license, metadata_json
```

Source dataset distribution is recorded in `manifest.json`.
