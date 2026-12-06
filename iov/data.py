"""Strict allowlist adapter. Only user telemetry crosses the inference boundary.

Metadata, ground_truth, dataset system prompts and reference assistant answers
are never included in Case. Labels live in a separate Target object.
"""
from dataclasses import dataclass
from pathlib import Path
import copy
import json
import math
from .schemas import LABELS
from .util import digest

NUM = "number"
TEXT = "text"
SERIES = [{"t_s": NUM, "value": NUM}]
TREE = {
    "watchdog_direct_observation": {
        "packets_overheard_received": NUM, "packets_overheard_forwarded": NUM,
        "avg_forwarding_delay_ms": NUM, "observed_route_change_count": NUM,
        "watchdog_measured_rssi_from_node_dbm_samples": SERIES},
    "protocol_message": {
        "willingness_samples": [{"t_s": NUM, "value": TEXT}],
        "advertised_mobility_window": {"speed_samples_mps": SERIES, "heading_samples_deg": SERIES}},
    "node_or_neighbor_query": {
        "monitored_node_report": {"queue_occupancy_percent_samples": SERIES, "queue_drop_percent": NUM},
        "reported_link_quality_window": {"upstream_to_monitored_rssi_dbm_samples": SERIES,
                                         "monitored_to_downstream_rssi_dbm_samples": SERIES}},
    "blockchain_read": {"historical_reputation_score": NUM, "payment_status": TEXT, "historical_por_summary": TEXT},
    "other_watchdog_query": {"upstream_sent_counter": NUM, "downstream_received_counter": NUM,
        "watchdog_reports": [{"watchdog_id": TEXT, "packets_overheard_received": NUM,
            "packets_overheard_forwarded": NUM, "avg_rssi_from_monitored_node_dbm": NUM, "report_age_s": NUM}]}}
CONDITIONS = ("full", "no_external", "no_conditions", "no_history")


def clean(value, spec, path, warnings):
    if value is None:
        return None
    if isinstance(spec, dict):
        if not isinstance(value, dict):
            warnings.append(f"Invalid object at {path}"); return None
        unknown = set(value) - set(spec)
        if unknown:
            warnings.append(f"Excluded {len(unknown)} unrecognised fields at {path}")
        return {k: clean(value.get(k), s, f"{path}.{k}", warnings) for k, s in spec.items()}
    if isinstance(spec, list):
        if not isinstance(value, list):
            warnings.append(f"Invalid list at {path}"); return None
        if len(value) > 10000:
            raise ValueError(f"Evidence list too large: {path}")
        return [clean(v, spec[0], f"{path}[{i}]", warnings) for i, v in enumerate(value)]
    if spec == NUM:
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
            warnings.append(f"Invalid numeric value at {path}"); return None
        return value
    if not isinstance(value, str) or len(value) > 100:
        warnings.append(f"Invalid text at {path}"); return None
    return value


@dataclass(frozen=True)
class Case:
    case_id: str  # Opaque hash; filename/scenario information is not sent to agents.
    window: dict
    sources: dict
    warnings: tuple
    condition: str = "full"


@dataclass(frozen=True)
class Target:
    sample_id: str
    label: str
    scenario: str
    session: str
    node: str


def parse_record(record):
    if not isinstance(record, dict):
        raise ValueError('Expected an object record')
    messages = record.get("messages", [])
    if not isinstance(messages, list) or any(not isinstance(m, dict) for m in messages):
        raise ValueError('Expected a message list of objects')
    users = [m["content"] for m in messages if m.get("role") == "user"]
    if len(users) != 1:
        raise ValueError("Expected exactly one user telemetry message")
    payload = json.loads(users[0])
    if not isinstance(payload, dict):
        raise ValueError('Expected an object telemetry payload')
    warnings = []
    window = clean(payload.get("window"), {"start_s": NUM, "end_s": NUM, "duration_s": NUM}, "window", warnings)
    if window is None:
        raise ValueError("Missing time window")
    start, end = window.get("start_s"), window.get("end_s")
    if start is None or end is None or end < start:
        raise ValueError("Invalid time window")
    if window.get("duration_s") != end - start:
        warnings.append("Window duration differs from end minus start")
    sources = clean(payload.get("raw_sources"), TREE, "raw_sources", warnings)
    if sources is None:
        raise ValueError("Missing raw_sources object")
    truth, metadata = record.get('ground_truth'), record.get('metadata', {})
    if not isinstance(truth, dict) or not isinstance(metadata, dict):
        raise ValueError('Ground truth and metadata must be objects')
    label = truth.get("true_behavior")
    if label not in LABELS:
        raise ValueError("Missing or unrecognised evaluation label")
    case_id = digest({"window": window, "sources": sources})[:20]
    case = Case(case_id, window, sources, tuple(warnings))
    target = Target(str(record.get("sample_id", "")), label,
                    str(record.get("metadata", {}).get("generation_case", "unknown")),
                    str(payload.get("session_id", "unknown")), str(payload.get("monitored_node", "unknown")))
    return case, target


def load_dataset(path):
    cases, targets, errors = [], [], []
    with Path(path).open(encoding="utf-8-sig") as f:
        for number, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                case, target = parse_record(json.loads(line))
                cases.append(case); targets.append(target)
            except (ValueError, TypeError, KeyError) as e:
                errors.append({"line": number, "error": str(e)})
    # Never silently drop malformed research cases.
    if errors:
        raise ValueError(f"Dataset has {len(errors)} invalid records; evaluation stopped. First errors: {errors[:5]}")
    return cases, targets


def masked(case, condition):
    if condition not in CONDITIONS:
        raise ValueError("Unknown evidence condition")
    src = copy.deepcopy(case.sources)
    groups = {"no_external": ["other_watchdog_query"],
              "no_conditions": ["node_or_neighbor_query", "protocol_message"],
              "no_history": ["blockchain_read"]}.get(condition, [])
    for k in groups:
        src[k] = None
    return Case(case.case_id, copy.deepcopy(case.window), src, case.warnings, condition)
