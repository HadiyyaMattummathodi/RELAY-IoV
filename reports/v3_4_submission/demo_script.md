# RELAY demonstration script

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
