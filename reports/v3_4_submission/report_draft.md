# RELAY: Evidence Review for Internet-of-Vehicles Network Diagnosis

COSC 630 Advanced Computer Networks

Author: [enter your full name and student ID]

## Document scope

The measured source matches the installed release.

The implementation sections describe the installed revision. The results section describes only the recorded experiment identified by source hash `3460cd23fdd584e9a7773bb23d3674b5be1f36a61333e75199cf18c67b0d0779`. Source scope: Cases were selected before scoring from cases previously unscored in recorded project history. The saved plan excludes known exposures and freezes the source; unrecorded external experiments cannot be certified. Results concern synthetic data.

## Abstract

RELAY examines whether structured language-model review can improve the diagnosis of forwarding problems in an Internet-of-Vehicles monitoring setting. The prototype combines trained telemetry classifiers with role-specific reviewers, executable checks on cited measurements, and one optional inspection of raw queue, signal and mobility samples. The classifier owns the diagnostic label; reviewers can request additional evidence but cannot freely replace the label. This design makes the contribution of classification, evidence checking and language-model decisions separately measurable.

The reported experiment compares methods on 200 matched monitoring cases and 2600 full-evidence executions. Repeated stochastic seeds are analysed within each case. The evaluation measures six-class macro-F1, false accusations, malicious recall, coverage, execution failures and computational cost. It includes a single-reviewer comparison, an inspection ablation, a deterministic review policy, telemetry baselines and a fixed threshold baseline where present. Results are reproduced from saved traces, with reference labels attached after inference. The main empirical findings are given below without assuming that additional agents must improve accuracy.

## 1. Problem and research question

Packet loss in a monitored vehicle network can have several explanations. A forwarding node may drop traffic selectively or completely, while congestion and a degraded wireless link can also lower delivery. A useful monitoring system must distinguish these explanations without treating every loss event as an attack. It should also identify when the available measurements cannot support a substantive diagnosis.

RELAY addresses a constrained research question: when a telemetry classifier already supplies a strong initial diagnosis, what do separate evidence-review roles and a bounded inspection decision add? The project therefore evaluates the learned classifier independently from the reviewers. More model calls, more text and a longer workflow are not treated as benefits by themselves. A useful contribution requires measurable diagnostic improvement, a useful change in evidence acquisition, or an accurately bounded explanation that can be inspected by an operator.

The prototype operates on supplied synthetic monitoring records. It is an offline diagnosis and demonstration application, not a deployed vehicle security controller. It does not block traffic, authenticate a vehicle or infer intent directly from a radio measurement.

## 2. Data and reference separation

The supplied dataset contains forwarding counters, external delivery reports, local and neighbouring link measurements, queue conditions, mobility information and reference diagnoses. The six target classes are normal operation, link degradation, full-queue congestion, blackhole behaviour, selective forwarding and insufficient evidence. A second scoring view groups the first three classes as benign, the two attacks as malicious, and the last class as insufficient evidence.

The development partition contains 1,000 validation cases. The fitted classifier training procedure retains 6,924 of the original 7,000 training cases after excluding 76 cases whose sessions overlap the validation partition. These counts are recorded in the supplied development and training artifacts. Several records can originate from one session; this is why session overlap and clustered uncertainty estimates matter.

The inference input is an explicit telemetry structure. Reference labels, reference assistant answers, scenario metadata and identifying sample/session fields are not sent to the diagnostic workflow. The scoring layer joins the reference after inference and saves it in the completed trace. The interactive dashboard uses validation cases and only reveals the reference diagnosis after a result has been produced. Its displayed monitoring numbers are neutral identifiers rather than reference-class hints.

Training fits model parameters. Validation supports design choices and demonstration. The final assessment evaluates the frozen design on a disjoint selection from the test files. The new selection excludes recorded prior selections and exposures, retired records, development sessions, repeated sessions and duplicate telemetry. Selection uses fixed hashes of split and index; target labels do not rank the test cases. This can establish that the selection was previously unscored in the recorded project history, but it cannot certify unrecorded experiments performed elsewhere.

Source scope for this document: Cases were selected before scoring from cases previously unscored in recorded project history. The saved plan excludes known exposures and freezes the source; unrecorded external experiments cannot be certified. Results concern synthetic data.

## 3. System implementation

### 3.1 Telemetry classification

The project retains fitted scikit-learn telemetry models for two feature views. The summary view uses aggregate measurements for a fast initial prediction. The detailed view adds features calculated from actual raw samples. Model selection and training artifacts are stored alongside the project. A numeric class margin describes separation between the strongest model scores; it is not presented as a calibrated probability of correctness or of malicious intent.

Both supplied selected models are histogram-based gradient-boosted tree classifiers (`HistGradientBoostingClassifier`). The recorded training implementation uses 200 boosting iterations, at most 15 leaves per tree, learning rate 0.08, L2 regularization 1.0, disabled early stopping and training seed 2026. It compares decision-tree, random-forest, boosted and calibrated-boosted candidates on development validation. Selection first considers candidates with a false-accusation rate at most 5%, then chooses by macro-F1 with the recorded tie-breaks. These are existing fitted artifacts; this release does not retrain or retune them. Sources: `relay/learning.py` and `artifacts/learned/selection.json`.

A fixed forwarding-ratio threshold is included as a simple baseline. It produces grouped outcomes and therefore has no meaningful six-class macro-F1. Its grouped score is reported instead of assigning a synthetic six-class score. The optional earlier fine-tuned diagnostic component and its historical results remain archived; no additional fine-tuning or A100 runtime is needed for the current telemetry-and-review workflow.

### 3.2 Evidence review

The full method uses one local Qwen3 4B Instruct model in separate prompted roles. These are role-specific calls with different inputs, not four separately trained models. The forwarding specialist reviews forwarding and external delivery measurements. The network specialist reviews queue and radio conditions. The auditor checks whether a missing, stale or conflicting-evidence issue is actually supported. A coordinator may request one raw inspection when a supported trigger and useful raw samples are available.

The revised response contracts constrain structured claims to measurement-supported options. Required citation bundles are part of the response schema, and an independent validator still checks the returned object and supporting measurements. The system does not silently append citations after a model omits them. An acceptance decision is bound to its appropriate reason, while an inspection request must name an available trigger. The post-inspection response cannot request another inspection.

These constraints improve reliability, but they limit what acceptance rates mean. High claim acceptance demonstrates compliance with the permitted contract. It does not show that the model discovered the evidence independently or that its prose is semantically correct. Model commentary remains available as unverified commentary; the main explanation in the dashboard is constructed from actual measurements and recorded actions.

The current revision also prevents one reviewer's free text from becoming evidence for the next reviewer. Downstream review uses structured findings and checked support. Reviewers receive the classifier margin and feature view for the inspection decision, while the classifier retains responsibility for the class label. A reviewer can select a supported concern or decline inspection; the program does not force a model to request a tool just to make the demonstration appear active.

### 3.3 Optional raw inspection and final decision

Inspection reads the raw arrays that exist in the supplied record and computes additional numerical features. It can select the detailed telemetry classifier. The trace records the triggering reason, actual tool execution and the diagnostic proposal before and after inspection. A discussion of inspection, a listed trigger or a changed explanation is not counted as a completed inspection.

The dataset does not provide an authenticated per-packet forwarding timeline. Aggregate counters cannot establish which packets matched across observers. Consequently, the tool does not invent packet-level timing, cross-correlations or proof of intent. Congestion and signal signatures are descriptive review flags, not sufficient grounds to overwrite a classifier's attack diagnosis.

If a complete evidence family is unavailable, the revised methods explicitly return insufficient evidence. The missing-family experiments check this guard separately from the ordinary classification experiment. They do not demonstrate accurate diagnosis with missing data. A technical execution failure is also kept separate from a deliberate insufficient-evidence diagnosis.

### 3.4 Interface and reproducibility

The dashboard provides Case diagnosis, Performance evaluation and System architecture. Its default is Multi-agent evidence review. Alternative methods are kept under comparison settings. Live demonstrations use a fixed internal seed of 42, and the exact seed remains in the trace. All 1,000 validation cases remain searchable by their neutral display number or original identifier.

Recorded analyses are explicitly labelled and make no new model calls. Their timings describe the original execution. The evaluation page reads verified saved reports and identifies whether they belong to the installed source snapshot. Previous results are preserved rather than displayed as measurements of updated code. Each formal run records its configuration, source identity, data and model identities, scheduled jobs and trace checksums. An identical interrupted command resumes only its own compatible experiment; failed executions remain recorded.

## 4. Experimental design and metrics

The primary comparison uses identical full-evidence monitoring cases across methods. Multi-agent, single-agent and no-inspection methods use three configured stochastic seeds in the final protocol. Deterministic methods need one execution per case. Repeated seeds are repeated executions of the same input, not independent cases. The paired analysis averages outcomes within each case and resamples cases or sessions when reporting 95% bootstrap intervals.

Six-class macro-F1 weights each diagnostic class equally. The confusion matrix and per-class precision and recall identify which conditions are confused. False-accusation rate is the fraction of benign reference executions classified as malicious. Malicious recall is the fraction of malicious reference executions detected as malicious. Coverage is the fraction receiving a substantive diagnosis; abstention and technical failures are shown separately. These metrics must be interpreted together: abstaining on every record can suppress accusations without providing a useful diagnostic service.

Runtime, local model calls, tool calls, input/output tokens and response repairs measure operational cost. Local API billing is zero in these traces, but hardware, electricity and other software subscriptions are not included in that figure. Runtime comparisons use the recorded environment; they should not be presented as guaranteed timings on another laptop.

The single-agent comparison gives one reviewer combined evidence and the same bounded inspection opportunity. The no-inspection comparison removes the raw inspection option. Deterministic evidence review removes language-model reviewers but still uses learned telemetry classifiers; its routing policy inspects when a configured trigger is present. Comparing all these methods is necessary before attributing any observed benefit specifically to multiple language-model roles.

## 5. Results

The measured source matches the installed release.

Measured source hash: `3460cd23fdd584e9a7773bb23d3674b5be1f36a61333e75199cf18c67b0d0779`.

Primary matched comparison: 200 distinct cases, 2600 full-evidence executions. Counts in the false-accusation and recall columns are execution counts. The separate audited tables include each split, every class, confusion matrices, paired intervals, token use and repairs.

| Method | Cases | Runs | Macro-F1 | False accusations | Malicious recall | Coverage | Failed runs | Mean seconds |
|---|---|---|---|---|---|---|---|---|
| Multi-agent evidence review | 200 | 600 | 0.8324 | 18/282 (6.4%) | 159/219 (72.6%) | 75.0% | 0 | 4.65 |
| Single-agent review | 200 | 600 | 0.8364 | 18/282 (6.4%) | 159/219 (72.6%) | 74.5% | 0 | 2.04 |
| Multi-agent review without inspection | 200 | 600 | 0.8342 | 15/282 (5.3%) | 159/219 (72.6%) | 72.5% | 0 | 3.83 |
| Deterministic evidence review | 200 | 200 | 0.8364 | 6/94 (6.4%) | 53/73 (72.6%) | 74.5% | 0 | 0.03 |
| Telemetry classifier | 200 | 200 | 0.8342 | 5/94 (5.3%) | 53/73 (72.6%) | 72.5% | 0 | 0.03 |
| Detailed telemetry classifier | 200 | 200 | 0.8324 | 6/94 (6.4%) | 53/73 (72.6%) | 75.5% | 0 | 0.03 |
| Fixed threshold baseline | 200 | 200 | N/A | 13/94 (13.8%) | 42/73 (57.5%) | 100.0% | 0 | 0.00 |

Multi-agent evidence review achieved six-class macro-F1 0.8324; telemetry achieved 0.8342 on the same 200 cases.

The matched macro-F1 difference was -0.0018, with a 95% case/session bootstrap interval [-0.0235, +0.0196].

This experiment does not establish a macro-F1 improvement from the multi-agent method; the paired interval includes zero.

Multi-agent review used a mean 3.44 local model calls and 4.65 seconds per execution; telemetry used 0.00 calls and 0.028 seconds.

Multi-agent false accusations were 18/282 benign executions, and malicious detections were 159/219 malicious executions. These are run counts; repeated seeds do not add independent monitoring cases.

Multi-agent review inspected 132 executions covering 44 distinct cases. Recorded corrections: 9; recorded harms: 9. A changed proposal is counted separately from a correct final diagnosis.

No execution failures occurred in the matched comparison. This establishes observed execution reliability on this cohort, not absence of all possible bugs.

### 5.1 Execution and response reliability

- Multi-agent evidence review: 0 response-repair attempts, 0 repaired successes, 0 terminal failures.
- Single-agent review: 0 response-repair attempts, 0 repaired successes, 0 terminal failures.
- Multi-agent review without inspection: 0 response-repair attempts, 0 repaired successes, 0 terminal failures.
- Deterministic evidence review: 0 response-repair attempts, 0 repaired successes, 0 terminal failures.
- Telemetry classifier: 0 response-repair attempts, 0 repaired successes, 0 terminal failures.
- Detailed telemetry classifier: 0 response-repair attempts, 0 repaired successes, 0 terminal failures.
- Fixed threshold baseline: 0 response-repair attempts, 0 repaired successes, 0 terminal failures.

Response repair counts are not success counts: a repaired response can still terminate in failure. Failed predictions remain in classification denominators. Auditor acceptance is reported separately from specialist acceptance, preventing a good specialist statistic from hiding unsupported auditor claims.

### 5.2 Case studies and inspection

The companion `case_studies.md` selects actual saved examples and includes both successes and errors when present. Each example connects measured facts, the method's proposal, the recorded review/inspection action, the final output and the reference used for scoring. Examples illustrate mechanisms; a handful of cases cannot establish general performance. Where no actual inspection occurred, the material says so rather than treating a trigger as a successful tool use.

## 6. Discussion

The results should be interpreted as a comparison of a strong learned classifier with increasingly expensive evidence-review workflows. If the final labels match telemetry exactly, that is evidence of no measured classification gain on this cohort. A longer review trace may still make the process easier to inspect, but that usability claim is different from higher accuracy and is not established by a classification table.

Likewise, a lower false-accusation rate must be assessed alongside malicious recall, coverage and failures. A policy that avoids one false accusation by withholding several correct attack detections has a trade-off, not an unqualified improvement. The paired comparisons and inspection outcomes make those effects visible at case level.

The project separates three sources of capability. Supervised telemetry models learn the diagnostic mapping. Executable checks constrain which measured claims are allowed. Language-model roles interpret their assigned evidence and make a bounded inspection decision when available. An improvement carried entirely by deterministic checks must not be attributed to model reasoning. The deterministic review ablation is included for this reason.

## 7. Limitations

- The dataset is synthetic. Performance does not establish safe deployment, real-vehicle generalisation or reliable behaviour against an adaptive attacker.
- Development results are optimistic because development cases informed design choices. Historical test results influenced later revisions and remain identified as historical.
- The new final selection is previously unscored only with respect to the recorded project history. The split structure and supplied scenario generator may still share patterns.
- One local language-model family is used for all roles. Multiple prompts do not create independent model expertise.
- Schema-constrained claim acceptance does not measure the accuracy of unrestricted model commentary.
- Whole-family removal evaluates an explicit abstention policy. It is not a complete study of noisy, stale, adversarial or partially missing telemetry.
- Aggregate forwarding counters cannot authenticate packet matching or prove intent.
- Bootstrap intervals describe uncertainty for the selected cases and protocol. They do not remove dataset bias or justify tuning after final scoring.

## 8. Conclusion

RELAY provides a reproducible IoV diagnosis prototype with trained telemetry classification, structured evidence review, bounded inspection, a usable dashboard and auditable comparisons. Its contribution is the implemented and evaluated separation of these components. The final claims should follow the measured comparison, including negative results, computational overhead and failure cases. The recorded results do not justify a claim of flawless software or universal detection performance.

## 9. Reproduction and deliverables

Install the matching release, run `04_FINAL_CHECKS.cmd`, then run `05_COMPLETE_PROJECT.cmd`. The completion command generates the fixed development comparison, final assessment, audited tables, charts, case studies, report draft, presentation and review bundle. `06_REBUILD_MATERIALS.cmd` regenerates documents from saved results without calling a model. `02_START_DEMO.cmd` opens the diagnosis application. `08_PACKAGE_SUBMISSION.cmd` packages source, data, results and reports without the optional large fine-tuned weights.

The final author should confirm the course's required format, fill in personal details, describe their own contribution accurately and adapt the accompanying AI-assistance disclosure to actual use. These are author and submission decisions rather than performance measurements.

## Sources

- Supplied monitoring dataset and its README: `monitoring-dataset/README.md`.
- Recorded experiment: `runs\v3_4_assessment/plan.json` and its saved traces. Trace-set digest: `0e2200bc7ca83c6c031081a98cb386b9e6a377a7b4ae96a71ac483c437a38fc8`.
- Fitted classifier provenance: `artifacts/learned/manifest.json` and `artifacts/learned/selection.json`.
- Implementation: `relay/features.py`, `relay/learning.py`, `relay/reviewed.py`, `relay/workflow_reviewed.py`, `relay/report.py`, `relay/completion.py` and the experiment's source snapshot.
- Ollama structured-output documentation: https://docs.ollama.com/capabilities/structured-outputs . Schema constraints require response validation and do not validate the truth of natural-language commentary.
- scikit-learn model documentation: https://scikit-learn.org/stable/modules/ensemble.html#histogram-based-gradient-boosting .
