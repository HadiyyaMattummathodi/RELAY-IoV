"""The contracts between agents. They reject extra fields and invalid labels."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

LABELS = ["honest_normal", "honest_link_degradation", "honest_congestion_full_queue",
          "malicious_blackhole", "malicious_selective_forwarding", "uncertain_needs_more_evidence"]
UNCERTAIN = LABELS[-1]
Label = Literal["honest_normal", "honest_link_degradation", "honest_congestion_full_queue",
                "malicious_blackhole", "malicious_selective_forwarding", "uncertain_needs_more_evidence"]
Role = Literal["forwarding", "network", "evidence_quality"]
Tool = Literal["summarise_forwarding", "inspect_conditions", "inspect_quality", "compare_watchdogs", "get_evidence"]


def group(label):
    if label.startswith("malicious_"):
        return "malicious"
    if label.startswith("honest_"):
        return "benign"
    return "insufficient_evidence"


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Measurement(Contract):
    evidence_id: str
    value: float


class Finding(Contract):
    kind: Literal["observation", "interpretation"]
    statement: str = Field(min_length=1, max_length=500)
    evidence_ids: list[str] = Field(max_length=8)
    measurements: list[Measurement] = Field(max_length=4)


class SpecialistReport(Contract):
    role: Role
    candidate: Label
    findings: list[Finding] = Field(min_length=1, max_length=4)
    contradictions: list[str] = Field(max_length=4)
    missing_information: list[str] = Field(max_length=4)


class Audit(Contract):
    findings: list[Finding] = Field(min_length=1, max_length=4)
    unsupported_claims: list[str] = Field(max_length=5)
    material_conflict: bool
    uncertainty_required: bool
    explanation: str = Field(min_length=1, max_length=700)


class SummaryRecheck(Contract):
    target: Role
    tool: Literal["summarise_forwarding", "inspect_conditions", "inspect_quality", "compare_watchdogs"]
    evidence_ids: list[str] = Field(max_length=0, description="Must be empty for summary tools.")
    question: str = Field(min_length=1, max_length=400)


class EvidenceRecheck(Contract):
    target: Role
    tool: Literal["get_evidence"]
    evidence_ids: list[str] = Field(min_length=1, max_length=8)
    question: str = Field(min_length=1, max_length=400)


Recheck = SummaryRecheck | EvidenceRecheck


class Decision(Contract):
    diagnosis: Label
    confidence: Literal["low", "medium", "high"]
    supporting_evidence_ids: list[str] = Field(max_length=10)
    contradicting_evidence_ids: list[str] = Field(max_length=8)
    justification: str = Field(min_length=1, max_length=1000)
    limitations: list[str] = Field(max_length=6)
    benign_explanations_considered: list[str] = Field(max_length=5)
    disagreement: bool
    recheck: Recheck | None


class Settings(Contract):
    model: str = "qwen3:4b-instruct-2507-q4_K_M"
    base_url: str = "http://127.0.0.1:11434"
    temperature: float = Field(default=0.1, ge=0, le=2)
    num_ctx: int = Field(default=16384, ge=4096, le=32768)
    max_output_tokens: int = Field(default=1100, ge=256, le=2048)
    total_output_budget: int = Field(default=8000, ge=2048, le=16384)
    timeout_seconds: int = Field(default=300, ge=10, le=600)
    max_model_calls: int = Field(default=8, ge=1, le=8)
    max_tool_calls: int = Field(default=8, ge=4, le=12)
    stale_report_seconds: float = Field(default=10.0, ge=0)


def load_settings(path):
    from .util import read_json
    return Settings.model_validate(read_json(path))
