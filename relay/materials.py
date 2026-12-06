"""Generate report and presentation material from a verified saved experiment.

No inference, threshold selection or result editing occurs in this module.
The standalone HTML presentation opens offline and prints to PDF. Markdown,
CSV, SVG and PNG exports remain editable in ordinary report/slide software.
"""
from html import escape
from pathlib import Path
import shutil
import zipfile

from .common import ROOT, code_hash, file_hash, now, read, write
from .evaluation_view import METHOD_NAMES, METHOD_ORDER, verify_report


def number(value, digits=4):
    return 'N/A' if value is None else f'{value:.{digits}f}'


def percent(value):
    return 'N/A' if value is None else f'{100*value:.1f}%'


def _methods(data):
    systems = data['matched']['systems']
    return [s for s in METHOD_ORDER if s in systems]


def _comparison(data):
    rows = ['| Method | Cases | Runs | Macro-F1 | False accusations | Malicious recall | Coverage | Failed runs | Mean seconds |',
            '|---|---|---|---|---|---|---|---|---|']
    for s in _methods(data):
        m = data['matched']['systems'][s]; fa = m['false_accusations']; recall = m['malicious_detection']
        rows.append(f"| {METHOD_NAMES[s]} | {m['distinct_cases']} | {m['n']} | {number(m['six_class_macro_f1'])} | "
                    f"{fa['numerator']}/{fa['denominator']} ({percent(fa['rate'])}) | {recall['numerator']}/{recall['denominator']} ({percent(recall['recall'])}) | "
                    f"{percent(m['coverage'])} | {m['failed_runs']} | {number(m['runtime_seconds']['mean'], 2)} |")
    return '\n'.join(rows)


def findings(data):
    systems = data['matched']['systems']; out = []
    main, baseline = systems.get('reviewed'), systems.get('telemetry')
    if not main or not baseline:
        return ['This source does not contain both the multi-agent method and telemetry; no comparison between them is asserted.']
    out.append(f"Multi-agent evidence review achieved six-class macro-F1 {number(main['six_class_macro_f1'])}; "
               f"telemetry achieved {number(baseline['six_class_macro_f1'])} on the same {data['matched']['distinct_cases']} cases.")
    paired = data['matched'].get('paired_vs_telemetry', {}).get('reviewed', {})
    stat = paired.get('six_class_macro_f1')
    if stat:
        delta = stat['mean_difference_vs_telemetry']; low, high = stat['ci95']
        out.append(f"The matched macro-F1 difference was {delta:+.4f}, with a 95% case/session bootstrap interval [{low:+.4f}, {high:+.4f}].")
        if low > 0:
            out.append('The interval lies above zero for this selected cohort. This supports a measured improvement within this experiment, not a guarantee on real vehicles or other distributions.')
        elif high < 0:
            out.append('The interval lies below zero: the multi-agent method performed worse than telemetry on this selected cohort. The reduction must be reported rather than hidden by changing the selection.')
        else:
            out.append('This experiment does not establish a macro-F1 improvement from the multi-agent method; the paired interval includes zero.')
    out.append(f"Multi-agent review used a mean {main['model_calls']['mean']:.2f} local model calls and {main['runtime_seconds']['mean']:.2f} seconds per execution; "
               f"telemetry used {baseline['model_calls']['mean']:.2f} calls and {baseline['runtime_seconds']['mean']:.3f} seconds.")
    fa, recall = main['false_accusations'], main['malicious_detection']
    out.append(f"Multi-agent false accusations were {fa['numerator']}/{fa['denominator']} benign executions, "
               f"and malicious detections were {recall['numerator']}/{recall['denominator']} malicious executions. "
               'These are run counts; repeated seeds do not add independent monitoring cases.')
    recheck = data.get('recheck_effectiveness', {}).get('reviewed', {})
    if recheck.get('rechecked_runs') == 0:
        out.append('The multi-agent coordinator requested no raw inspections in this cohort. This run therefore provides no observed benefit from its inspection capability.')
    elif recheck:
        if recheck.get('corrected') is None or recheck.get('made_worse') is None:
            observed = recheck.get('observed_outcomes_only', {})
            effect = (f"Outcome instrumentation is incomplete: {recheck.get('unobserved_outcome_runs', 0)} inspections lack a usable outcome. "
                      f"Among recorded outcomes, corrections: {observed.get('corrected', 'unknown')}; harms: {observed.get('made_worse', 'unknown')}. ")
        else:
            effect = f"Recorded corrections: {recheck['corrected']}; recorded harms: {recheck['made_worse']}. "
        out.append(f"Multi-agent review inspected {recheck.get('rechecked_runs')} executions covering {recheck.get('rechecked_distinct_cases')} distinct cases. "
                   + effect + 'A changed proposal is counted separately from a correct final diagnosis.')
    failed = sum(m['failed_runs'] for m in systems.values())
    out.append(f'{failed} failed executions remain in the matched comparison denominators.' if failed else
               'No execution failures occurred in the matched comparison. This establishes observed execution reliability on this cohort, not absence of all possible bugs.')
    return out


def report_text(data, source_current):
    n = data['matched']['distinct_cases']; run_count = data['matched']['runs']
    scope = data['evaluation_scope']['description']; source = data['source']
    plan = source.get('source_plan') or {}; source_hash = plan.get('code', 'not recorded')
    results = '\n\n'.join(findings(data))
    diagnostic = []
    for s in _methods(data):
        d = data.get('execution_diagnostics', {}).get(s, {})
        if d:
            diagnostic.append(f"- {METHOD_NAMES[s]}: {d['repair_attempts']} response-repair attempts, {d['repaired_successes']} repaired successes, {d['failed_runs']} terminal failures.")
    state = ('The measured source matches the installed release.' if source_current else
             'These measurements belong to an earlier source snapshot. They are historical evidence and do not measure the current revision. Regenerate this document from the final assessment before presenting revised-code performance.')
    return f'''# RELAY: Evidence Review for Internet-of-Vehicles Network Diagnosis

COSC 630 Advanced Computer Networks

Author: [enter your full name and student ID]

## Document scope

{state}

The implementation sections describe the installed revision. The results section describes only the recorded experiment identified by source hash `{source_hash}`. Source scope: {scope}

## Abstract

RELAY examines whether structured language-model review can improve the diagnosis of forwarding problems in an Internet-of-Vehicles monitoring setting. The prototype combines trained telemetry classifiers with role-specific reviewers, executable checks on cited measurements, and one optional inspection of raw queue, signal and mobility samples. The classifier owns the diagnostic label; reviewers can request additional evidence but cannot freely replace the label. This design makes the contribution of classification, evidence checking and language-model decisions separately measurable.

The reported experiment compares methods on {n} matched monitoring cases and {run_count} full-evidence executions. Repeated stochastic seeds are analysed within each case. The evaluation measures six-class macro-F1, false accusations, malicious recall, coverage, execution failures and computational cost. It includes a single-reviewer comparison, an inspection ablation, a deterministic review policy, telemetry baselines and a fixed threshold baseline where present. Results are reproduced from saved traces, with reference labels attached after inference. The main empirical findings are given below without assuming that additional agents must improve accuracy.

## 1. Problem and research question

Packet loss in a monitored vehicle network can have several explanations. A forwarding node may drop traffic selectively or completely, while congestion and a degraded wireless link can also lower delivery. A useful monitoring system must distinguish these explanations without treating every loss event as an attack. It should also identify when the available measurements cannot support a substantive diagnosis.

RELAY addresses a constrained research question: when a telemetry classifier already supplies a strong initial diagnosis, what do separate evidence-review roles and a bounded inspection decision add? The project therefore evaluates the learned classifier independently from the reviewers. More model calls, more text and a longer workflow are not treated as benefits by themselves. A useful contribution requires measurable diagnostic improvement, a useful change in evidence acquisition, or an accurately bounded explanation that can be inspected by an operator.

The prototype operates on supplied synthetic monitoring records. It is an offline diagnosis and demonstration application, not a deployed vehicle security controller. It does not block traffic, authenticate a vehicle or infer intent directly from a radio measurement.

## 2. Data and reference separation

The supplied dataset contains forwarding counters, external delivery reports, local and neighbouring link measurements, queue conditions, mobility information and reference diagnoses. The six target classes are normal operation, link degradation, full-queue congestion, blackhole behaviour, selective forwarding and insufficient evidence. A second scoring view groups the first three classes as benign, the two attacks as malicious, and the last class as insufficient evidence.

The development partition contains 1,000 validation cases. The fitted classifier training procedure retains 6,924 of the original 7,000 training cases after excluding 76 cases whose sessions overlap the validation partition. These counts are recorded in the supplied development and training artifacts. Several records can originate from one session; this is why session overlap and clustered uncertainty estimates matter.

The inference input is an explicit telemetry structure. Reference labels, reference assistant answers, scenario metadata and identifying sample/session fields are not sent to the diagnostic workflow. The scoring layer joins the reference after inference and saves it in the completed trace. The interactive dashboard uses validation cases and only reveals the reference diagnosis after a result has been produced. Its displayed monitoring numbers are neutral identifiers rather than reference-class hints.

Training fits model parameters. Validation supports design choices and demonstration. The final assessment evaluates the frozen design on a disjoint selection from the test files. The new selection excludes recorded prior selections and exposures, retired records, development sessions, repeated sessions and duplicate telemetry. Selection uses fixed hashes of split and index; target labels do not rank the test cases. This can establish that the selection was previously unscored in the recorded project history, but it cannot certify unrecorded experiments performed elsewhere.

Source scope for this document: {scope}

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

{state}

Measured source hash: `{source_hash}`.

Primary matched comparison: {n} distinct cases, {run_count} full-evidence executions. Counts in the false-accusation and recall columns are execution counts. The separate audited tables include each split, every class, confusion matrices, paired intervals, token use and repairs.

{_comparison(data)}

{results}

### 5.1 Execution and response reliability

{chr(10).join(diagnostic)}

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
- Recorded experiment: `{source['folder']}/plan.json` and its saved traces. Trace-set digest: `{source['trace_set_sha256']}`.
- Fitted classifier provenance: `artifacts/learned/manifest.json` and `artifacts/learned/selection.json`.
- Implementation: `relay/features.py`, `relay/learning.py`, `relay/reviewed.py`, `relay/workflow_reviewed.py`, `relay/report.py`, `relay/completion.py` and the experiment's source snapshot.
- Ollama structured-output documentation: https://docs.ollama.com/capabilities/structured-outputs . Schema constraints require response validation and do not validate the truth of natural-language commentary.
- scikit-learn model documentation: https://scikit-learn.org/stable/modules/ensemble.html#histogram-based-gradient-boosting .
'''


DEMO = '''# RELAY demonstration script

## Before the committee arrives

Run 02_START_DEMO.cmd and keep its terminal open. Open the local dashboard at http://127.0.0.1:8765 if the browser does not open automatically. Confirm the Monitoring case selector is populated. Open the generated presentation and results index in separate tabs. Rehearse once with the exact laptop, model and display you will use.

## A five-minute demonstration

1. Introduce the problem: forwarding loss can indicate an attack, congestion or link degradation. Explain that the system must distinguish them and sometimes abstain.
2. In Case diagnosis, choose a neutral monitoring case and keep Multi-agent evidence review selected. Run the analysis. Explain that this uses a saved telemetry window; live analysis means a new inference, not a live vehicle network feed.
3. Show the final diagnosis and the key measurements. Explain the classifier's ownership of the label. Do not call its margin a calibrated confidence probability.
4. Expand the workflow. Identify the forwarding reviewer, network reviewer, auditor and any coordinator action. If no inspection happened, say so. A listed trigger is not evidence that a tool was used.
5. Reveal the reference diagnosis. Show whether the result was correct; if it was wrong, use the error to explain the limits of the evidence rather than switch cases silently.
6. Open a recorded case from the generated case studies. The Recorded analysis badge means no new model calls. Its duration is the duration of the original run.
7. Open Performance evaluation. Compare the multi-agent method with telemetry, the single reviewer, the no-inspection variant and deterministic review. State the observed difference, uncertainty interval and additional cost.
8. End at System architecture. State which components are learned, deterministic or language-model based, and the main limitation: synthetic offline data.

## If the model is unavailable

Use Recorded analysis for the saved evaluation and explain that it is replay. Telemetry classification can run without the language model. Do not describe a replay as a new model response. If a genuine live model demonstration is required, restore Ollama and perform it before claiming the rehearsal is complete.

## Selecting examples

Use case_studies.md to choose one correctly diagnosed benign case, one attack case, one ambiguous or failed case, and an actual inspection case if one exists. The generated studies include IDs and factual outcomes. Do not claim that every method benefits from inspection or that a hand-picked example estimates overall accuracy.
'''


QUESTIONS = '''# Committee questions and concise answers

## What is the project doing?

It diagnoses a vehicle-network monitoring window using telemetry and checks the evidence through separate review roles. It records how the result was produced and compares the methods on the same cases.

## Are there four different AI models?

No. One local Qwen3 4B Instruct model is called with different role prompts and evidence views. The fitted telemetry classifiers are separate supervised components.

## Why are agents not fine-tuned?

Fine-tuning is not required to give a pretrained model a role, an output contract and tools. In this implementation the learned classifiers supply labels; the pretrained reviewers check structured evidence and can control one inspection. Whether this helps is tested through ablations rather than assumed.

## Can telemetry alone be enough?

Yes. It is the main baseline and may be the best choice when accuracy and low latency matter most. If multi-agent review does not beat it, the report says that. The project tests the additional role of review rather than assuming it must win.

## Which agent chooses the final label?

The selected trained classifier owns the label. Reviewers can request a raw inspection, which may switch to the detailed classifier. A whole missing evidence family causes explicit abstention. Descriptive congestion/link flags do not veto a label.

## Which machine-learning algorithm supplies the label?

The supplied summary and detailed classifiers are scikit-learn histogram-based gradient-boosted trees. They were fitted on training telemetry and selected using development validation. The summary model uses aggregate features; the detailed model also uses features from actual raw samples. This supervised classifier is separate from the Qwen reviewers.

## Why can four roles produce only three model calls?

The forwarding specialist, network specialist and auditor run on a normal complete-evidence review. The coordinator is called only when a supported inspection trigger exists. Four available roles do not imply four mandatory calls for every case.

## Is deterministic evidence review just a set of classification rules?

No. It still uses the trained summary and detailed classifiers. The decision to inspect is deterministic, and no language-model reviewer is called.

## Why use validation cases in the dashboard?

Validation cases are for development and repeated demonstrations. The final evaluation stays separate so repeated demonstrations do not lead to tuning against its outcomes.

## Does 100% claim acceptance mean perfect reasoning?

No. The allowed options and required citations are constrained by measured evidence. Acceptance measures compliance with those checks, not unrestricted reasoning or the truth of every sentence the model generates.

## What does the raw inspection actually see?

Existing queue, RSSI and mobility samples and derived features. There is no authenticated packet-level forwarding timeline in this dataset.

## What if the coordinator never inspects?

Then that experiment provides no observed benefit from coordinator-led inspection. The tool path is exercised in controlled software tests; its empirical usefulness depends on real recorded model decisions and outcomes.

## Why show false accusations and malicious recall together?

Avoiding an accusation can also miss an attack. Coverage and failures help distinguish a better diagnosis from a method that simply abstains or fails more often.

## Why three seeds?

They repeat stochastic model execution on the same cases. They measure observed stability; they do not triple the number of independent network cases. The live demonstration uses seed 42 internally.

## Is a 95% macro-F1 a 95% probability each answer is correct?

No. Macro-F1 averages per-class precision/recall balance. Per-case correctness, classifier margin and calibrated probability are different quantities.

## Why is the fixed-threshold six-class result N/A?

That simple baseline predicts a grouped benign or malicious outcome, or insufficient evidence when the forwarding ratio is unavailable or invalid. Its grouped metrics are meaningful; inventing six-class predictions would make the comparison misleading.

## Is the test completely untouched?

The final selection excludes recorded prior selections and exposures, development sessions and duplicate telemetry before scoring. We can establish previously unscored status within recorded project history, not certify unrecorded external experiments.

## Can this run without an A100?

Yes. The supplied telemetry models run on CPU, and the local quantized language model runs through Ollama on the laptop's available hardware. Additional A100 training is not part of this release's completion steps.

## Is the dashboard connected to a real vehicle?

No. It analyses supplied synthetic monitoring windows. Live analysis runs the inference now; recorded analysis displays a saved execution. Real-network deployment is outside the evaluated scope.

## Is the project perfect or production ready?

The release has specified verification and reproducible evaluation. Synthetic data, model limitations, runtime environments and undiscovered bugs remain possible. The evidence supports the measured prototype, not a universal guarantee.
'''


def _slides(data, current):
    systems = data['matched']['systems']; main = systems.get('reviewed', {})
    n = data['matched']['distinct_cases']; scope = data['evaluation_scope']['title']
    statements = findings(data)
    interpretation = list(dict.fromkeys([statements[0], statements[2] if len(statements) > 2 else statements[-1], statements[-1]]))
    comparison = []
    for s in _methods(data):
        m = systems[s]
        comparison.append([METHOD_NAMES[s], number(m['six_class_macro_f1']),
                           percent(m['false_accusations']['rate']), percent(m['malicious_detection']['recall']),
                           number(m['runtime_seconds']['mean'], 2)])
    table = '<table><thead><tr>' + ''.join('<th>'+escape(s)+'</th>' for s in ['Method', 'Macro-F1', 'False accusations', 'Attack recall', 'Seconds']) + '</tr></thead><tbody>'
    table += ''.join('<tr>'+''.join('<td>'+escape(str(c))+'</td>' for c in row)+'</tr>' for row in comparison)+'</tbody></table>'
    slides = [
      ('RELAY', 'IoV Network Diagnostics', '<p class="lead">Evidence review, bounded inspection and reproducible evaluation</p><p>COSC 630 · Advanced Computer Networks</p><p>[Name] · [Student ID]</p>',
       'Introduce the networking problem and research question. Add your name and student ID before delivery.'),
      ('Forwarding loss has several explanations', 'Research problem', '<div class="columns"><div><h3>Network conditions</h3><p>Queue congestion<br>Wireless link degradation<br>Incomplete or conflicting reports</p></div><div><h3>Forwarding behaviour</h3><p>Complete traffic dropping<br>Selective forwarding<br>Normal operation</p></div></div>',
       'The goal is to distinguish explanations, not to call every packet loss an attack. The supplied data are synthetic monitoring windows.'),
      ('A trained classifier owns the diagnosis', 'System design', '<div class="flow"><div>Telemetry<br><small>Counters and conditions</small></div><div>Classification<br><small>Summary feature view</small></div><div>Evidence review<br><small>Roles and checks</small></div><div>Inspection decision<br><small>At most one tool use</small></div><div>Final diagnosis<br><small>Recorded with evidence</small></div></div>',
       'An inspection can select the detailed classifier. Descriptive flags do not overwrite the learned label. Whole-family missing evidence leads to abstention.'),
      ('Four roles share one local language model', 'Agent implementation', '<div class="columns"><div><h3>Forwarding specialist</h3><p>Forwarding and external reports</p><h3>Network specialist</h3><p>Queues and radio conditions</p></div><div><h3>Evidence auditor</h3><p>Supported missing, stale or conflicting evidence</p><h3>Coordinator</h3><p>Accept or request one raw inspection</p></div></div>',
       'These are separate prompted calls to one Qwen3 4B Instruct model, not separately fine-tuned agents. They receive different evidence views and executable contracts.'),
      ('Checked measurements and commentary are separate', 'Reliability', '<ul><li>Required support is constrained in the response schema.</li><li>An independent validator checks the returned object.</li><li>Action and reason must agree.</li><li>Natural-language commentary is retained as unverified text.</li></ul>',
       'Explain that high schema acceptance is not proof of reasoning quality. No missing citation is silently added to a model response.'),
      ('The comparison isolates the role of agents', 'Experimental design', '<ul><li>Multi-agent evidence review</li><li>Single-agent review</li><li>Multi-agent review without inspection</li><li>Deterministic evidence review</li><li>Telemetry and fixed-threshold controls</li></ul>',
       'Deterministic review still uses learned telemetry models. The no-inspection and no-agent variants isolate different contributions.'),
      (f'{n} matched cases in the reported cohort', scope, '<div class="columns"><div><h3>Diagnosis</h3><p>Macro-F1 and per-class recall<br>False accusations and attack recall<br>Coverage and failures</p></div><div><h3>Operational cost</h3><p>Runtime, calls and tokens<br>Repairs and actual inspections<br>Paired case/session intervals</p></div></div>',
       'Three seeds repeat the same cases. They are not three times as many independent examples. Say whether these are development or final assessment results.'),
      ('Measured performance', scope, table,
       'Read the comparison as measured. If telemetry is equally good or better, say so. False accusations and recall are rates over benign and malicious executions respectively.'),
      ('What the comparison establishes', 'Interpretation', '<ul>'+''.join('<li>'+escape(x)+'</li>' for x in interpretation)+'</ul>',
       'Use the paired interval in the full report to qualify the difference. Additional cost does not itself establish additional benefit.'),
      ('Inspection must be demonstrated by a recorded action', 'Case analysis', '<ul><li>Show the measured facts and initial proposal.</li><li>Identify the supported trigger, if one exists.</li><li>Show the actual tool call and before/after proposal.</li><li>Reveal the reference and explain the outcome.</li></ul>',
       'Use a real case from case_studies.md. If no multi-agent inspection occurred, say that and show the no-inspection finding rather than presenting a fabricated example.'),
      ('Synthetic-data results have practical limits', 'Limitations', '<ul><li>No real-vehicle deployment evaluation</li><li>No authenticated packet-level forwarding timeline</li><li>Constrained acceptance does not prove reasoning</li><li>Previously unscored status is limited to recorded history</li><li>Development scores cannot replace the final assessment</li></ul>',
       'Be specific about what was measured. Whole-family missingness tests abstention guards rather than robust retained classification.'),
      ('Demonstration and conclusions', 'RELAY', '<p class="lead">Case diagnosis → Performance evaluation → System architecture</p><p>The final claims follow the measured comparison, including errors, overhead and negative results.</p>',
       'Run one live validation case and one recorded example. End with the actual contribution and the main measured limitation. Invite questions.'),
    ]
    slide_text = ['# RELAY presentation outline', '']
    notes = ['# RELAY speaker notes', '']
    body = []
    for i, (title, subtitle, content, note) in enumerate(slides, 1):
        notice = '' if current else '<div class="source-note">Recorded earlier-source results · revised-code evaluation pending</div>'
        body.append(f'<section class="slide" id="slide-{i}" aria-label="Slide {i}"><div class="kicker">{escape(subtitle)}</div><h1>{escape(title)}</h1><div class="content">{content}</div>{notice}<footer><span>RELAY · {escape(scope)} · {n} cases</span><span>{i:02d} / {len(slides):02d}</span></footer><aside class="notes">{escape(note)}</aside></section>')
        slide_text += [f'## {i}. {title}', subtitle, '', note, '']
        notes += [f'## Slide {i}: {title}', note, '', 'Source: audited experiment '+data['source']['folder']+'; report_tables.md and analysis.json.', '']
    css = '''*{box-sizing:border-box}body{margin:0;background:#152d38;font-family:Arial,sans-serif;color:#172f3a}.slide{width:min(1280px,100vw);min-height:720px;aspect-ratio:16/9;margin:24px auto;background:#fff;padding:54px 64px 68px;position:relative;overflow:hidden}.kicker{text-transform:uppercase;letter-spacing:2px;font-size:15px;font-weight:700;color:#087e80;margin-bottom:20px}h1{font-size:38px;line-height:1.16;margin:0 0 35px;max-width:1100px;font-weight:700}h3{font-size:22px;color:#087e80;margin:10px 0}p,li{font-size:23px;line-height:1.55}p{margin:16px 0}li{margin:16px 0}.lead{font-size:30px;line-height:1.5}.columns{display:grid;grid-template-columns:1fr 1fr;gap:60px}.flow{display:grid;grid-template-columns:repeat(5,1fr);gap:14px;margin-top:75px}.flow div{border-top:5px solid #168b8c;background:#edf6f5;padding:20px 13px;font-size:21px;line-height:1.4}.flow small{display:block;font-size:16px;color:#4d6570;margin-top:15px}table{width:100%;border-collapse:collapse;font-size:17px}th{text-align:left;background:#e7f3f2;color:#176566}th,td{padding:13px 12px;border-bottom:1px solid #d9e4e7}td:first-child{width:42%}footer{position:absolute;left:64px;right:64px;bottom:25px;display:flex;justify-content:space-between;border-top:1px solid #cbdcdd;padding-top:12px;font-size:12px;color:#536a75}.source-note{position:absolute;left:64px;bottom:65px;font-size:13px;color:#7d4f13}.notes{display:none}.toolbar{position:sticky;top:0;background:#102c37;color:white;padding:12px 20px;z-index:5;display:flex;gap:14px;align-items:center;font-size:14px}button{border:1px solid #a3cccc;border-radius:5px;background:#126e73;color:#fff;padding:9px 14px;font:inherit;cursor:pointer}button:focus-visible{outline:3px solid #f2bf66;outline-offset:3px}body.notes-visible .notes{display:block;background:#fff6dc;padding:15px;margin-top:20px;font-size:16px}body.presenting .slide{display:none;margin:0 auto}body.presenting .slide.active{display:block}body.presenting .toolbar{position:fixed;bottom:0;top:auto;width:100%;opacity:.8}@media(max-width:800px){.slide{padding:32px 24px 70px;aspect-ratio:auto;min-height:650px}h1{font-size:29px}p,li{font-size:18px}.columns{gap:25px}.flow{grid-template-columns:1fr;margin-top:20px}.flow div{padding:12px}.flow small{display:inline;margin-left:10px}table{font-size:12px}th,td{padding:9px 5px}footer{left:24px;right:24px}.source-note{left:24px;right:24px;font-size:11px}}@media print{@page{size:338.67mm 190.5mm;margin:0}body{background:white}.toolbar{display:none!important}.slide,body.presenting .slide{display:block!important;width:338.67mm;height:190.5mm;min-height:0;aspect-ratio:auto;margin:0;page-break-after:always;break-after:page;print-color-adjust:exact}.slide:last-child{page-break-after:auto}.notes{display:none!important}}'''
    js = '''let active=0;const slides=[...document.querySelectorAll('.slide')];function show(n){active=Math.max(0,Math.min(slides.length-1,n));slides.forEach((s,i)=>s.classList.toggle('active',i===active));if(!document.body.classList.contains('presenting'))slides[active].scrollIntoView({behavior:'smooth'});}document.querySelector('#present').onclick=()=>{document.body.classList.toggle('presenting');show(active)};document.querySelector('#notes').onclick=()=>document.body.classList.toggle('notes-visible');document.querySelector('#print').onclick=()=>window.print();document.querySelector('#previous').onclick=()=>show(active-1);document.querySelector('#next').onclick=()=>show(active+1);document.addEventListener('keydown',e=>{if(e.key==='ArrowRight'||e.key==='PageDown'){e.preventDefault();show(active+1)}if(e.key==='ArrowLeft'||e.key==='PageUp'){e.preventDefault();show(active-1)}if(e.key==='Escape')document.body.classList.remove('presenting')});show(0);'''
    html = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RELAY presentation</title><style>'+css+'</style></head><body><nav class="toolbar" aria-label="Presentation controls"><button id="present">Present</button><button id="previous">Previous</button><button id="next">Next</button><button id="notes">Speaker notes</button><button id="print">Print / Save PDF</button><span>Arrow keys navigate · Esc exits</span></nav>'+''.join(body)+'<script>'+js+'</script></body></html>'
    return html, '\n'.join(slide_text), '\n'.join(notes)


def materials(folder='runs/v3_4_assessment'):
    from .v3report import v3report, _html_report
    source = Path(folder) if Path(folder).is_absolute() else ROOT/folder
    source = source.resolve()
    if not source.is_relative_to(ROOT/'runs'):
        raise ValueError('Choose a saved experiment inside this project runs directory.')
    data = v3report(source)
    report_dir = ROOT/'reports/v3_4_audit'/source.name
    verify_report(ROOT, report_dir/'analysis.json', data)
    current = (data['source'].get('source_plan') or {}).get('code') == code_hash()
    is_assessment = (data['source'].get('source_plan') or {}).get('stage') == 'assessment_v3_4'
    # Earlier-source evidence is useful for a preview, but must never overwrite
    # the material designated as the installed revision's final assessment.
    destination = ROOT/'reports'/('v3_4_submission' if is_assessment and current else 'v3_4_submission_preview')
    destination.mkdir(parents=True, exist_ok=True)
    generated = report_text(data, current)
    (destination/'report_draft.md').write_text(generated, encoding='utf-8')
    (destination/'report_draft.html').write_text(_html_report(generated), encoding='utf-8')
    for name in ['analysis.json', 'predictions.csv', 'system_comparison.csv', 'per_class.csv',
                 'case_studies.md', 'case_studies.html', 'report_tables.md', 'report.html', 'report_manifest.json']:
        if (report_dir/name).exists(): shutil.copy2(report_dir/name, destination/name)
    if (report_dir/'figures').exists(): shutil.copytree(report_dir/'figures', destination/'figures', dirs_exist_ok=True)
    presentation, outline, notes = _slides(data, current)
    for name, text in [('presentation.html', presentation), ('presentation_outline.md', outline),
                       ('speaker_notes.md', notes), ('demo_script.md', DEMO), ('committee_questions.md', QUESTIONS)]:
        (destination/name).write_text(text, encoding='utf-8')
        if name.endswith('.md'):
            (destination/Path(name).with_suffix('.html')).write_text(_html_report(text), encoding='utf-8')
    author = '''# Author completion notes

Fill in your name, student ID, institution, supervisor and required citation style. Check your course's format and submission instructions. The generated report is a draft based on recorded evidence; read it and ensure you can explain the implementation.

## Contribution statement

Describe the tasks you actually performed: problem framing, dataset preparation or verification, model training, workflow implementation, testing, experiment execution, analysis, dashboard work and presentation. Separate your own work from supplied datasets, third-party models/libraries and AI-assisted changes. Do not claim work you did not do.

## AI-assistance disclosure to adapt

I used AI assistance for code review, implementation suggestions, debugging, documentation and report/presentation drafting. I ran the experiments described in the submitted evidence and reviewed the generated material. The supplied datasets and third-party models/libraries are identified separately. [Revise this wording to reflect what you actually did and your course's disclosure requirements.]

## Final practical check

Rehearse a live diagnosis, a correctly labelled recorded analysis and the performance page on the demonstration laptop. Review at least one incorrect prediction and the main limitation. Add author details to the report and opening slide. Keep the terminal running during the live demo. Do not allow sleep while the evaluation is still running; once it has completed and files are saved, sleep is fine.

The presentation is an offline HTML slide deck with keyboard navigation, speaker notes and Print / Save PDF. Its Markdown outline and CSV/SVG/PNG figures can be imported into your institution's required PowerPoint template. No paid slide tool or additional language-model call is required to regenerate it.
'''
    (destination/'author_completion.md').write_text(author, encoding='utf-8')
    (destination/'author_completion.html').write_text(_html_report(author), encoding='utf-8')
    links = [('report_draft.html', 'Report draft', 'Narrative report with the actual recorded comparison.'),
             ('presentation.html', 'Presentation', '12 slides, keyboard navigation, speaker notes and PDF printing.'),
             ('report.html', 'Audited results', 'Metrics, paired intervals, per-class tables and figures.'),
             ('case_studies.html', 'Case studies', 'Recorded examples, outcomes and limitations.'),
             ('demo_script.html', 'Demo script', 'A five-minute walkthrough and offline fallback.'),
             ('committee_questions.html', 'Committee questions', 'Concise explanations of the design and results.'),
             ('author_completion.html', 'Author details and disclosure', 'Personal contribution, disclosure and submission format.'),
             ('system_comparison.csv', 'Comparison CSV', 'Editable results for your report or slides.'),
             ('per_class.csv', 'Per-class CSV', 'Precision, recall, F1 and class support.'),
             ('predictions.csv', 'Predictions CSV', 'Every saved execution, including failures.')]
    current_note = ('These results measure the installed source.' if current else
                    'Preview using earlier-source results. These figures do not measure the current revision.')
    cells = ''.join(f'<a class="card" href="{name}"><h2>{escape(title)}</h2><p>{escape(description)}</p></a>' for name, title, description in links)
    index = '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>RELAY report and presentation</title><style>body{font:16px/1.6 Arial,sans-serif;background:#f2f7f7;color:#19333d;margin:0}main{max-width:1100px;margin:auto;padding:48px 28px}header{border-bottom:3px solid #168487;margin-bottom:30px;padding-bottom:20px}h1{font-size:32px;line-height:1.2}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:18px}.card{display:block;padding:22px;border:1px solid #cddfe0;background:white;border-radius:9px;color:inherit;text-decoration:none}.card:hover,.card:focus{border-color:#087e80;box-shadow:0 3px 12px #aac8c955}h2{font-size:20px;color:#087e80}p{margin:9px 0}.small{font-size:14px;color:#516a75}code{word-break:break-all}</style></head><body><main><header><p>RELAY · IoV Network Diagnostics</p><h1>Report and presentation</h1><p>'+escape(current_note)+'</p><p class="small">'+escape(data['evaluation_scope']['title'])+' · '+str(data['matched']['distinct_cases'])+' matched cases · Source: '+escape(source.name)+'</p></header><div class="grid">'+cells+'</div><p class="small">Generated from verified saved traces. Open the author notes before final submission.</p></main></body></html>'
    (destination/'index.html').write_text(index, encoding='utf-8')
    write(destination/'materials_manifest.json', {'schema_version': 1, 'generated_at': now(),
          'source_folder': str(source.relative_to(ROOT)), 'source_trace_set_sha256': data['source']['trace_set_sha256'],
          'source_matches_installed': current, 'reporter_code_hash': code_hash(),
          'files': {p.relative_to(destination).as_posix(): file_hash(p) for p in sorted(destination.rglob('*'))
                    if p.is_file() and p.name != 'materials_manifest.json' and not p.name.endswith('.tmp')}})
    print('Generated report and presentation material: '+str(destination/'index.html'), flush=True)
    return destination


def collect():
    """A small self-contained review bundle; no model weights or virtual environment."""
    output = ROOT/'RELAY_REVIEW_BUNDLE.zip'
    files = set()
    directories = [ROOT/'relay', ROOT/'iov', ROOT/'tests_v2', ROOT/'scripts', ROOT/'reports/v3_4_local_checks',
                   ROOT/'reports/v3_4_audit', ROOT/'reports/v3_4_submission', ROOT/'reports/v3_4_submission_preview']
    runs = ROOT/'runs'
    if runs.is_dir():
        directories += [p for p in runs.iterdir() if p.is_dir() and
                        (p.name.startswith('v3_4_') or p.name.startswith('revised_validation_v3_4'))]
    ignored_parts = {'__pycache__', '.venv', 'venv', 'node_modules', '.git'}
    ignored_suffixes = {'.lock', '.pyc', '.tmp', '.incomplete', '.gguf', '.safetensors',
                        '.pt', '.pth', '.ckpt', '.bin', '.onnx', '.pkl', '.pickle', '.joblib'}
    for directory in directories:
        if not directory.resolve().is_relative_to(ROOT.resolve()): continue
        for p in directory.rglob('*'):
            if not p.is_file() or p.is_symlink() or ignored_parts.intersection(p.relative_to(ROOT).parts): continue
            if not p.resolve().is_relative_to(ROOT.resolve()) or p.suffix.lower() in ignored_suffixes: continue
            if p.name in {'RELAY_REVIEW_BUNDLE.zip', 'RELAY_REVIEW_BUNDLE.sha256.json'}: continue
            files.add(p)
    files.update(p for p in ROOT.glob('*.cmd') if p.is_file() and not p.is_symlink())
    files.update(p for p in (ROOT/'docs').glob('V3_4*') if p.is_file() and not p.is_symlink())
    for name in ['config.json', 'requirements.txt', 'pyproject.toml', 'RELEASE_MANIFEST_v3_4.json',
                 'artifacts/data_plan_v3_4_assessment.json', 'artifacts/learned/manifest.json',
                 'artifacts/learned/selection.json']:
        if (ROOT/name).is_file() and not (ROOT/name).is_symlink() and (ROOT/name).resolve().is_relative_to(ROOT.resolve()): files.add(ROOT/name)
    temporary = output.with_suffix('.zip.incomplete')
    inventory = {p.relative_to(ROOT).as_posix(): {'bytes': p.stat().st_size, 'sha256': file_hash(p)} for p in sorted(files)}
    from .common import digest
    bundled_code = digest({name: item['sha256'] for name, item in inventory.items()
                           if Path(name).parts[0] in {'relay', 'iov'} and Path(name).suffix in {'.py', '.txt', '.html', '.css', '.js'}})
    with zipfile.ZipFile(temporary, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
        for p in sorted(files): archive.write(p, p.relative_to(ROOT).as_posix())
        archive.writestr('BUNDLE_README.txt', 'RELAY review bundle. Contains exact current source, configuration, checks, new traces and generated materials.\n'
                          'Only files present in this project were included; BUNDLE_MANIFEST.json lists their exact names and hashes.\n'
                          'Original historical run directories, datasets, model weights and virtual environments are excluded. No result is modified by collection.\n'
                          'This is an inspection bundle, not a replacement for the executable complete project.\n')
        import json
        archive.writestr('BUNDLE_MANIFEST.json', json.dumps({'schema_version': 1, 'created_at': now(),
                          'source_code_hash': bundled_code, 'files': inventory}, indent=2))
    with zipfile.ZipFile(temporary) as archive:
        bad = archive.testzip()
        if bad: raise ValueError('Review bundle integrity failed: '+bad)
        import hashlib
        for name, expected in inventory.items():
            payload = archive.read(name)
            if len(payload) != expected['bytes'] or hashlib.sha256(payload).hexdigest() != expected['sha256']:
                raise ValueError('A project file changed during collection; repeat collection after the operation finishes: '+name)
    temporary.replace(output)
    write(output.with_suffix('.sha256.json'), {'file': output.name, 'bytes': output.stat().st_size,
          'sha256': file_hash(output), 'created_at': now(), 'files': len(files), 'archive_entries': len(files) + 2})
    print('Review bundle: '+str(output), flush=True)
    return output
