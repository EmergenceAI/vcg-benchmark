# specgen_dafny

Repo-local VCG benchmark dataset split.

- Split: `train`
- Rows: 2050
- Stage counts: `{'specgen': 2050}`
- Language counts: `{'dafny': 2050}`

The row schema is shared across all local benchmark datasets:

```text
input, output, language, stage, source_dataset, source_split, source_id, task_family_id, license, metadata_json
```

Source dataset distribution is recorded in `manifest.json`.
