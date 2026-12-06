# Supplied synthetic dataset

Six JSONL splits and two provider CSV summaries, unchanged from the supplied files. Their hashes are in PACKAGE_MANIFEST.json. The 11,000 records are synthetic, according to the course providers as reported by the student. Use JSONL ground truth for scoring. Do not forward ground truth, original prompts, assistant answers or scenario metadata to the model.

The audit reports 24 confidence/action summary-count discrepancies and identifier reuse across splits. See verification/dataset_audit/. No labels have been rewritten. These private course files are not authorized for public redistribution.
