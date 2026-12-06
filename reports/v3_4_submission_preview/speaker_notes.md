# RELAY speaker notes

## Slide 1: RELAY
Introduce the networking problem and research question. Add your name and student ID before delivery.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 2: Forwarding loss has several explanations
The goal is to distinguish explanations, not to call every packet loss an attack. The supplied data are synthetic monitoring windows.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 3: A trained classifier owns the diagnosis
An inspection can select the detailed classifier. Descriptive flags do not overwrite the learned label. Whole-family missing evidence leads to abstention.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 4: Four roles share one local language model
These are separate prompted calls to one Qwen3 4B Instruct model, not separately fine-tuned agents. They receive different evidence views and executable contracts.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 5: Checked measurements and commentary are separate
Explain that high schema acceptance is not proof of reasoning quality. No missing citation is silently added to a model response.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 6: The comparison isolates the role of agents
Deterministic review still uses learned telemetry models. The no-inspection and no-agent variants isolate different contributions.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 7: 120 matched cases in the reported cohort
Three seeds repeat the same cases. They are not three times as many independent examples. Say whether these are development or final assessment results.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 8: Measured performance
Read the comparison as measured. If telemetry is equally good or better, say so. False accusations and recall are rates over benign and malicious executions respectively.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 9: What the comparison establishes
Use the paired interval in the full report to qualify the difference. Additional cost does not itself establish additional benefit.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 10: Inspection must be demonstrated by a recorded action
Use a real case from case_studies.md. If no multi-agent inspection occurred, say that and show the no-inspection finding rather than presenting a fabricated example.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 11: Synthetic-data results have practical limits
Be specific about what was measured. Whole-family missingness tests abstention guards rather than robust retained classification.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.

## Slide 12: Demonstration and conclusions
Run one live validation case and one recorded example. End with the actual contribution and the main measured limitation. Invite questions.

Source: audited experiment runs/revised_validation_v3_3_validation; report_tables.md and analysis.json.
