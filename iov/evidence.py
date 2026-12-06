"""Read-only measurements with provenance; no labels and no learned thresholds."""
import math
import statistics
from .schemas import SpecialistReport, Audit, Decision


class Evidence:
    def __init__(self, case, stale_seconds=10):
        self.case = case
        self.records = {}
        self.raw = {}
        self.source_values = {}
        self.flags = list(case.warnings)
        self.stale_seconds = stale_seconds
        self._build()

    def add(self, key, value, source, group, unit="", note=""):
        self.records[key] = {"id": key, "value": value, "source": source,
                             "group": group, "unit": unit, "note": note}

    def field(self, group, path, key, unit=""):
        value = self.case.sources
        for part in path.split("."):
            value = value.get(part) if isinstance(value, dict) else None
        self.raw[key] = value
        self.source_values[path] = value
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            if unit in {"packets", "count", "seconds", "ms", "percent", "m/s"} and value < 0:
                self.flags.append(f"Negative {unit}: {key}"); value = None
            elif unit in {'packets', 'count'} and int(value) != value:
                self.flags.append(f'Non-integer count: {key}'); value = None
            elif unit == "percent" and value > 100:
                self.flags.append(f"Percentage exceeds 100: {key}"); value = None
        self.add(key, value, path, group, unit)
        return value

    def series(self, group, path, key, unit=""):
        data = self.field(group, path, key + ".raw", unit)
        self.records.pop(key + ".raw")  # Raw arrays retrieved only on demand.
        start, end = self.case.window["start_s"], self.case.window["end_s"]
        good, times = [], []
        for p in data or []:
            if not isinstance(p, dict):
                self.flags.append(f"Invalid sample in {key}"); continue
            v, t = p.get("value"), p.get("t_s")
            if not isinstance(v, (int, float)) or t is None or not start <= t <= end:
                self.flags.append(f"Missing or out-of-window sample in {key}"); continue
            if (unit == "percent" and not 0 <= v <= 100) or (unit == "m/s" and v < 0):
                self.flags.append(f"Out-of-range sample in {key}"); continue
            good.append(v); times.append(t)
        if len(times) != len(set(times)):
            self.flags.append(f"Repeated sample timestamps in {key}; no packet deduplication inferred")
        for suffix, value in {"count": len(good), "mean": statistics.mean(good) if good else None,
                              "min": min(good) if good else None, "max": max(good) if good else None}.items():
            self.add(key + "." + suffix, round(value, 6) if value is not None else None,
                     path, group, "samples" if suffix == "count" else unit,
                     "Summary of valid in-window samples; source reliability is not guaranteed.")
        return good

    def ratio(self, key, numerator, denominator, group, source, note):
        value = None
        if isinstance(numerator, (int, float)) and isinstance(denominator, (int, float)) and denominator > 0:
            value = round(numerator / denominator, 6)
            if numerator > denominator:
                self.flags.append(f"Ratio above one at {key}; noisy/unmatched counters, not clipped")
        self.add(key, value, source, group, "ratio", note)

    def _build(self):
        w = "watchdog_direct_observation"
        rx = self.field("forwarding", w + ".packets_overheard_received", "F.rx", "packets")
        tx = self.field("forwarding", w + ".packets_overheard_forwarded", "F.tx", "packets")
        self.field("forwarding", w + ".avg_forwarding_delay_ms", "F.delay", "ms")
        self.field("conditions", w + ".observed_route_change_count", "C.route_changes", "count")
        self.ratio("F.ratio", tx, rx, "forwarding", "F.tx / F.rx", "Overheard aggregate ratio, NOT verified delivery or malicious drop probability.")
        self.series("quality", w + ".watchdog_measured_rssi_from_node_dbm_samples", "Q.local_rssi", "dBm")
        n = "node_or_neighbor_query"
        self.series("conditions", n + ".monitored_node_report.queue_occupancy_percent_samples", "C.queue", "percent")
        self.field("conditions", n + ".monitored_node_report.queue_drop_percent", "C.queue_drop", "percent")
        for name in ["upstream", "downstream"]:
            field = "upstream_to_monitored" if name == "upstream" else "monitored_to_downstream"
            self.series("conditions", n + ".reported_link_quality_window." + field + "_rssi_dbm_samples", "C." + name + "_rssi", "dBm")
        p = "protocol_message.advertised_mobility_window"
        self.series("conditions", p + ".speed_samples_mps", "C.speed", "m/s")
        # Heading is circular: arithmetic mean/trend across 359/0 is misleading.
        headings = self.field("conditions", p + ".heading_samples_deg", "C.heading_samples")
        start, end = self.case.window['start_s'], self.case.window['end_s']
        self.records.pop('C.heading_samples')
        values = [x['value'] for x in headings or [] if isinstance(x, dict) and
                  x.get('value') is not None and 0 <= x['value'] < 360 and
                  x.get('t_s') is not None and start <= x['t_s'] <= end]
        if headings is not None and len(values) != len(headings):
            self.flags.append('Invalid or out-of-window heading samples excluded')
        self.add('C.heading_count', len(values) if headings is not None else None,
                 p + '.heading_samples_deg', 'conditions', 'samples',
                 'Valid in-window headings; no linear average used.')
        will = self.field("conditions", "protocol_message.willingness_samples", "C.willingness")
        if isinstance(will, list):
            valid = [x['value'] for x in will if isinstance(x, dict) and x.get('value') is not None
                     and x.get('t_s') is not None and start <= x['t_s'] <= end]
            if len(valid) != len(will):
                self.flags.append('Invalid or out-of-window willingness samples excluded')
            self.records["C.willingness"]["value"] = sorted(set(valid))
            self.records["C.willingness"]["note"] = "Advertised willingness, not verified forwarding opportunity."
        for field in ["historical_reputation_score", "payment_status", "historical_por_summary"]:
            self.field("history", "blockchain_read." + field, "H." + field)
        o = "other_watchdog_query"
        sent = self.field("external", o + ".upstream_sent_counter", "X.sent", "packets")
        delivered = self.field("external", o + ".downstream_received_counter", "X.delivered", "packets")
        self.ratio("X.ratio", delivered, sent, "external", "X.delivered / X.sent",
                   "External aggregate delivery ratio. No packet IDs or authenticated matching; not proof of intent.")
        other = self.case.sources.get(o) or {}
        supplied_reports = other.get('watchdog_reports')
        reports = supplied_reports or []
        self.add("X.report_count", len(reports) if supplied_reports is not None else None,
                 o + ".watchdog_reports", "external", "reports")
        ids = []
        for i, report in enumerate(reports):
            if not isinstance(report, dict):
                continue
            prefix = f"X.w{i}"
            ids.append(report.get("watchdog_id"))
            for field, short, unit in [("packets_overheard_received", "rx", "packets"),
                                       ("packets_overheard_forwarded", "tx", "packets"),
                                       ("report_age_s", "age", "seconds"),
                                       ("avg_rssi_from_monitored_node_dbm", "rssi", "dBm")]:
                value = report.get(field)
                if value is not None and unit != "dBm" and value < 0:
                    self.flags.append(f"Negative counter or age at {prefix}.{short}"); value = None
                if value is not None and unit == 'packets' and int(value) != value:
                    self.flags.append(f'Non-integer counter at {prefix}.{short}'); value = None
                self.add(prefix + "." + short, value, f"{o}.watchdog_reports[{i}].{field}", "external", unit)
            self.ratio(prefix + ".ratio", self.records[prefix + ".tx"]["value"],
                       self.records[prefix + ".rx"]["value"], "external", prefix + ".tx / " + prefix + ".rx",
                       "Other monitor observation; independence is not guaranteed.")
            age = report.get("report_age_s")
            if age is not None and age > self.stale_seconds:
                self.flags.append(f"Report {prefix} older than configured {self.stale_seconds:g}s review threshold")
        if len(ids) != len(set(ids)):
            self.flags.append("Repeated watchdog IDs; do not count as independent sources")
        for name in self.case.sources:
            if self.case.sources[name] is None:
                self.flags.append(f"Unavailable source: {name}")
        self.flags = list(dict.fromkeys(self.flags))
        self.add("Q.flags", self.flags, "input validation and available observations", "quality")

    def view(self, groups=None):
        return {"case_id": self.case.case_id, "window": self.case.window,
                "records": [r for r in self.records.values() if groups is None or r["group"] in groups],
                "boundary": "Aggregates and self-reports only. No authenticated packet events. Missing means unknown."}

    def call(self, tool, ids=()):
        groups = {"summarise_forwarding": ["forwarding", "quality"],
                  "inspect_conditions": ["conditions", "history", "quality"],
                  "inspect_quality": ["quality", "external"], "compare_watchdogs": ["external", "forwarding", "quality"]}
        if tool in groups:
            if ids:
                raise ValueError("Only get_evidence accepts evidence_ids")
            return self.view(groups[tool])
        if tool != "get_evidence" or not ids or len(ids) > 8:
            raise ValueError("Invalid tool or empty/oversized evidence selection")
        result = []
        for key in ids:
            if key not in self.records:
                raise ValueError(f"Unknown evidence ID: {key}")
            record = dict(self.records[key])
            if record['source'] in self.source_values:
                record['source_observations'] = self.source_values[record['source']]
            # Return original values for the source of a summary, when available.
            for raw_key, raw_value in self.raw.items():
                base = raw_key.removesuffix(".raw")
                if key == raw_key or key.startswith(base + "."):
                    record["source_observations"] = raw_value
                    break
            result.append(record)
        return {"case_id": self.case.case_id, "records": result}

    def validate_report(self, report, allowed_ids=None):
        allowed = set(self.records) if allowed_ids is None else set(allowed_ids)
        normalizations = []
        refs = []
        if isinstance(report, (SpecialistReport, Audit)):
            for f in report.findings:
                if f.kind == "observation" and not f.evidence_ids:
                    raise ValueError("An observation must cite evidence")
                refs += f.evidence_ids
                for m in f.measurements:
                    refs.append(m.evidence_id)
                    value = self.records.get(m.evidence_id, {}).get("value")
                    if type(value) not in (int, float) or not math.isfinite(m.value):
                        raise ValueError(f"Quoted measurement is not numeric evidence: {m.evidence_id}; omit categorical values from measurements")
                    unit = self.records[m.evidence_id].get('unit', '')
                    # Allow display rounding to two decimal places for continuous
                    # physical measurements. Counts remain exact; ratios retain
                    # six-decimal precision. Log and restore the ledger value.
                    tolerance = (0 if unit in {'packets','count','samples','reports'} else
                                 0.005001 if unit in {'percent','dBm','m/s','ms','seconds'} else 0.000001)
                    if not math.isclose(value, m.value, rel_tol=0, abs_tol=tolerance):
                        raise ValueError(f"Quoted measurement does not match evidence: {m.evidence_id}; expected {value}, received {m.value}")
                    if value != m.value:
                        normalizations.append({'evidence_id':m.evidence_id, 'quoted':m.value, 'canonical':value})
                        m.value = float(value)
        if isinstance(report, Decision):
            refs += report.supporting_evidence_ids + report.contradicting_evidence_ids
            if report.diagnosis != "uncertain_needs_more_evidence" and not report.supporting_evidence_ids:
                raise ValueError("A substantive diagnosis requires evidence references")
            if report.diagnosis.startswith("malicious_") and not report.benign_explanations_considered:
                raise ValueError("A malicious diagnosis must address benign alternatives")
            if report.recheck:
                refs += report.recheck.evidence_ids
        invalid = set(refs) - allowed
        if invalid:
            raise ValueError(f"Unknown or inaccessible evidence IDs: {sorted(invalid)}")
        return normalizations

    @staticmethod
    def ids(view):
        return {r["id"] for r in view["records"]}
