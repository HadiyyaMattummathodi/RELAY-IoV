"""A deliberately transparent binary threshold baseline, as in Assignment 2.

It cannot distinguish subtypes. Its primary comparison is the grouped task;
fine-grained six-class scores are not attributed to this binary baseline.
"""
import time
from .evidence import Evidence
from .schemas import group, UNCERTAIN
from .util import now


def threshold_predict(case, threshold):
    start = time.perf_counter()
    evidence = Evidence(case)
    ratio = evidence.records["F.ratio"]["value"]
    if ratio is None or ratio > 1:
        prediction = "insufficient_evidence"
        why = "Observed forwarding ratio is undefined or inconsistent; abstain."
    else:
        prediction = "malicious" if ratio < threshold else "benign"
        why = f"Observed forwarding ratio {ratio:.6f} is {'below' if ratio < threshold else 'at or above'} the development-selected threshold {threshold:.6f}. This simple rule cannot establish cause."
    return {"schema_version": 1, "case_id": case.case_id, "condition": case.condition,
            "system": "threshold", "seed": 0, "created_at": now(), "execution_status": "ok",
            "diagnosis": UNCERTAIN if prediction == "insufficient_evidence" else None,
            "grouped_diagnosis": prediction, "decision": {"diagnosis": prediction,
                "confidence": "not_applicable", "supporting_evidence_ids": ["F.ratio"],
                "contradicting_evidence_ids": [], "justification": why,
                "limitations": ["Binary rule; no subtype identification or causal evidence audit"],
                "benign_explanations_considered": [], "disagreement": False, "recheck": None},
            "error": None, "runtime_seconds": time.perf_counter()-start, "model_calls": 0,
            "tool_calls": 1, "input_tokens": 0, "output_tokens": 0, "repairs": 0, "recheck_used": False,
            "api_cost_usd": 0, "evidence": evidence.view(),
            "events": [{"sequence": 1, "kind": "tool", "name": "summarise_forwarding", "output": evidence.call("summarise_forwarding")}]}


def tune(cases, targets):
    # Tune ONLY on known malignant/benign development labels; uncertain targets
    # have no latent binary truth and are excluded from this objective explicitly.
    pairs = [(Evidence(c).records["F.ratio"]["value"], group(t.label)) for c, t in zip(cases, targets)
             if group(t.label) != "insufficient_evidence"]
    candidates = [i / 100 for i in range(101)]
    scored = []
    for threshold in candidates:
        tp = fp = fn = benign = 0
        for ratio, truth in pairs:
            positive = ratio is not None and ratio <= 1 and ratio < threshold
            tp += truth == "malicious" and positive
            fp += truth == "benign" and positive
            fn += truth == "malicious" and not positive
            benign += truth == "benign"
        f1 = 2*tp / (2*tp+fp+fn) if 2*tp+fp+fn else 0
        fpr = fp / benign if benign else 0
        scored.append({"threshold": threshold, "malicious_f1": f1, "false_accusation_rate": fpr})
    best = max(scored, key=lambda x: (x["malicious_f1"], -x["false_accusation_rate"], -x["threshold"]))
    return {"selected": best, "grid": scored, "known_label_cases": len(pairs),
            "uncertain_reference_cases_excluded_from_tuning": len(cases)-len(pairs),
            "objective": "Maximise malicious F1, then minimise false accusations, then smaller threshold"}
