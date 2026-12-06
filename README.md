# RELAY: IoV Network Diagnostics

RELAY is a local diagnostic system for forwarding degradation in Internet of Vehicles (IoV) networks. It distinguishes malicious packet dropping from benign network conditions using trained telemetry classifiers and language-model reviewers.

Developed by Hadiyya Sakkir Mattummathodi and Nurshahira Sharizan for COSC 630: Advanced Computer Networks, Khalifa University.

## Method

Two histogram gradient boosting classifiers use summary and detailed telemetry features. The system reviews forwarding counts, external delivery reports, queue measurements, signal strength (RSSI) and mobility data to produce one of six diagnoses:

- Normal forwarding
- Link degradation
- Queue congestion
- Blackhole attack
- Selective forwarding attack
- Insufficient evidence

The forwarding specialist, network specialist, auditor and coordinator share a local Qwen3-4B-Instruct model. Python checks structured claims against the measured evidence. When an eligible trigger is present, the coordinator may request one inspection of the existing condition series. This selects the detailed classifier instead of the summary classifier. The agents do not directly assign diagnosis labels. If an entire required evidence family is absent, the review workflow abstains without LLM calls.

## Setup and usage

Requirements: Windows, Python 3.11–3.13, Ollama, the supplied dataset and trained CPU classifier artifacts (`artifacts/learned/`). Python 3.13 was used for the final evaluation.

Install Ollama and make the configured model available:

```bat
ollama pull qwen3:4b-instruct-2507-q4_K_M
```

For the complete, unchanged V3.4 release, run `01_SETUP_WINDOWS.cmd` once from the project directory.

For a source-only checkout without the original release packaging files, the dependency and dashboard commands are:

```bat
py -3.13 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
02_START_DEMO.cmd
```

The source checkout still requires the dataset and trained model artifacts. The optional fine-tuned GGUF is not needed for the final telemetry-based workflow.

Open http://127.0.0.1:8765 if the dashboard does not open automatically. Keep the server terminal open while using it. The model name and Ollama endpoint are set in `config.json`.

The dashboard has three sections:

- **Case diagnosis:** run a validation case or replay a saved execution; inspect measurements, reviewer findings and the diagnosis workflow.
- **Performance evaluation:** compare methods, class-level metrics, confusion matrices and execution costs.
- **System architecture:** view the diagnosis pipeline and reviewer responsibilities.

## Evaluation

The classifiers were trained on 6,924 records after removing 76 training records with sessions overlapping validation. The 1,000 validation cases supported development. The final assessment used 200 distinct sessions, with 50 cases selected from each of four test partitions before scoring. Three LLM methods were repeated across seeds 17, 42 and 73; four deterministic methods ran once per case. This produced 2,600 full-evidence executions and 160 additional missing-evidence executions.

| Method | Six-class macro-F1 | Accuracy | False accusations | Attacks detected | Mean runtime |
| --- | ---: | ---: | ---: | ---: | ---: |
| Multi-agent review | 0.8324 | 82.5% | 6/94 | 53/73 | 4.65 s |
| Single reviewer | 0.8364 | 83.0% | 6/94 | 53/73 | 2.04 s |
| Review without inspection | 0.8342 | 82.5% | 5/94 | 53/73 | 3.83 s |
| Deterministic review | 0.8364 | 83.0% | 6/94 | 53/73 | 0.03 s |
| Summary telemetry | 0.8342 | 82.5% | 5/94 | 53/73 | 0.03 s |
| Detailed telemetry | 0.8324 | 82.5% | 6/94 | 53/73 | 0.03 s |
| Ratio threshold | N/A | N/A | 13/94 | 42/73 | <0.01 s |

The ratio threshold predicts groups rather than six individual classes. Counts represent distinct cases; runtime is averaged per execution. All three tested LLM seeds produced the same final labels within each method.

Multi-agent review inspected 44 cases, correcting three diagnoses and harming three. The evaluation did not establish an overall classification gain over summary telemetry. All 160 missing-evidence executions returned insufficient evidence without LLM calls or execution failures.

A separate BF16 LoRA development experiment on Qwen3-4B increased summary-view validation macro-F1 from 0.1814 to 0.9218. The adapted model was trained for diagnostic classification, not for the final reviewer roles.

## Results and reproducibility

Run `03_OPEN_RESULTS.cmd` to open the saved report index. Results are generated under `reports/v3_4_submission/`; the final execution traces and assessment plan are stored under `runs/v3_4_assessment/`.

| Command | Purpose |
| --- | --- |
| `04_FINAL_CHECKS.cmd` | Release integrity, software tests and live preflight |
| `05_COMPLETE_PROJECT.cmd` | Development comparison, frozen assessment and report generation |
| `06_REBUILD_MATERIALS.cmd` | Rebuild materials from saved traces without LLM inference |

The original release manifest covers source, documentation, scripts, data and CPU artifacts. The setup, final checks and completion commands require the matching complete release. A cleaned source export is not that verified release; retain the original archive for exact reproduction. Do not regenerate the original hashes to conceal changes. Preserve the frozen assessment plan and saved predictions rather than retuning on the final cases.

## Repository structure

| Directory | Contents |
| --- | --- |
| `relay/` | Diagnosis workflow, classifiers, LLM client, dashboard and evaluation |
| `iov/` | Dataset loading and evidence representation |
| `monitoring-dataset/` | Synthetic monitoring data |
| `artifacts/` | Trained models and experiment artifacts |
| `notebooks/` | Earlier fine-tuning experiment |
| `scripts/` | Setup and evaluation utilities |
| `tests_v2/` | Software and regression tests |
| `runs/` | Saved execution traces |
| `reports/` | Experimental results and figures |
| `docs/`, `provenance/` | Technical documentation and experiment records |

## Limitations

The evaluation uses synthetic data and 200 selected sessions, not real vehicle measurements. Aggregate observations make selective forwarding difficult to distinguish from link degradation. Structured claim checks do not guarantee factual free-text explanations. The missing-evidence experiment tests whole-family removal, not arbitrary noise or partial missingness. RELAY does not implement routing changes, trust enforcement or payments.
