"""Small, strict messages; free text is explicitly an interpretation."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field
from iov.schemas import Label

class Strict(BaseModel):
    model_config=ConfigDict(extra='forbid',strict=True)

class Review(Strict):
    candidate: Label
    evidence_ids: list[str]=Field(min_length=1,max_length=4)
    concern: Literal['none','missing','stale','conflicting','benign_alternative','unsupported_cause']
    interpretation: str=Field(min_length=1,max_length=260)

class Audit(Strict):
    evidence_ids: list[str]=Field(min_length=1,max_length=4)
    material_issue: bool
    issue: Literal['none','missing','stale','conflicting','unsupported_cause']
    interpretation: str=Field(min_length=1,max_length=260)

class Route(Strict):
    action: Literal['accept','inspect_raw']
    focus: Literal['forwarding','network','quality']
    evidence_ids: list[str]=Field(min_length=1,max_length=4)
    interpretation: str=Field(min_length=1,max_length=260)

COMMON='''You review synthetic Internet-of-Vehicles monitoring evidence. Return only the JSON required by the supplied schema. Cite only supplied evidence IDs. Missing means unknown. Forwarding and external delivery ratios measure different aggregate observations; their difference does not establish a cause. Distinguish observations from hypotheses. Benign congestion, weak links, mobility and noisy monitoring are alternatives to malicious dropping. Moderate queue occupancy alone is not a full queue. Self-reports are unverified. The learned proposal is a fallible prediction, never ground truth. Do not repeat numerical measurements in your interpretation; the interface renders exact measurements separately. Keep the interpretation short. No reference answers or scenario metadata are available.'''
PROMPTS={
 'forwarding':COMMON+' Independently assess forwarding and other-monitor counters. Choose a provisional candidate, cite evidence and identify a concern.',
 'network':COMMON+' Independently assess queue occupancy, reported drops, RSSI, mobility and route changes. Choose a provisional candidate and consider benign causes.',
 'audit':COMMON+' Audit the two specialist interpretations against their cited evidence. Identify unsupported causal conclusions, missing or conflicting observations. material_issue is a reason for further inspection, not proof of an attack.',
 'coordinator':COMMON+' Select the next action. inspect_raw retrieves original samples and runs a separately trained classifier on additional time-series features; accept ends inspection. Inspect only when resolving ambiguity might change the decision. Evidence already rechecked cannot be rechecked again. The final class is explicitly supplied by the selected learned diagnostic tool; your role controls evidence acquisition. No network enforcement is performed.',
 'single':COMMON+' Act as the sole reviewer with access to all supplied evidence and the same diagnostic tool as the collaborative system. Select accept or inspect_raw based on whether extra sample detail is useful. A second inspection is forbidden.'}
