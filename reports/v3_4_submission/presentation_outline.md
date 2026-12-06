# RELAY presentation outline

## 1. RELAY
IoV Network Diagnostics

Introduce the networking problem and research question. Add your name and student ID before delivery.

## 2. Forwarding loss has several explanations
Research problem

The goal is to distinguish explanations, not to call every packet loss an attack. The supplied data are synthetic monitoring windows.

## 3. A trained classifier owns the diagnosis
System design

An inspection can select the detailed classifier. Descriptive flags do not overwrite the learned label. Whole-family missing evidence leads to abstention.

## 4. Four roles share one local language model
Agent implementation

These are separate prompted calls to one Qwen3 4B Instruct model, not separately fine-tuned agents. They receive different evidence views and executable contracts.

## 5. Checked measurements and commentary are separate
Reliability

Explain that high schema acceptance is not proof of reasoning quality. No missing citation is silently added to a model response.

## 6. The comparison isolates the role of agents
Experimental design

Deterministic review still uses learned telemetry models. The no-inspection and no-agent variants isolate different contributions.

## 7. 200 matched cases in the reported cohort
Final test evaluation

Three seeds repeat the same cases. They are not three times as many independent examples. Say whether these are development or final assessment results.

## 8. Measured performance
Final test evaluation

Read the comparison as measured. If telemetry is equally good or better, say so. False accusations and recall are rates over benign and malicious executions respectively.

## 9. What the comparison establishes
Interpretation

Use the paired interval in the full report to qualify the difference. Additional cost does not itself establish additional benefit.

## 10. Inspection must be demonstrated by a recorded action
Case analysis

Use a real case from case_studies.md. If no multi-agent inspection occurred, say that and show the no-inspection finding rather than presenting a fabricated example.

## 11. Synthetic-data results have practical limits
Limitations

Be specific about what was measured. Whole-family missingness tests abstention guards rather than robust retained classification.

## 12. Demonstration and conclusions
RELAY

Run one live validation case and one recorded example. End with the actual contribution and the main measured limitation. Invite questions.
