"""Typed contracts shared by TOPOS agents and reports."""
from typing import Literal
from pydantic import BaseModel, Field

class Proposition(BaseModel):
    normalized_claim: str
    scope: str
    key_terms: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    operational_test: str

class Hypothesis(BaseModel):
    name: str
    explanation: str
    predictions: list[str] = Field(default_factory=list)
    discriminating_observations: list[str] = Field(default_factory=list)

class HypothesisSet(BaseModel):
    hypotheses: list[Hypothesis]
    missing_alternatives: list[str] = Field(default_factory=list)

class EvidenceItem(BaseModel):
    statement: str
    source: str | None = None
    source_type: str = "user_supplied_or_web"
    supports: list[str] = Field(default_factory=list)
    challenges: list[str] = Field(default_factory=list)
    reliability: Literal["high", "medium", "low", "unknown"] = "unknown"
    caveats: list[str] = Field(default_factory=list)

class EvidenceAssessment(BaseModel):
    evidence: list[EvidenceItem] = Field(default_factory=list)
    evidence_gaps: list[str] = Field(default_factory=list)
    assessment: str

class Falsification(BaseModel):
    potential_counterexamples: list[str] = Field(default_factory=list)
    failure_modes: list[str] = Field(default_factory=list)
    strongest_challenge: str
    tests_that_could_disconfirm: list[str] = Field(default_factory=list)

class Audit(BaseModel):
    unsupported_conclusions: list[str] = Field(default_factory=list)
    hidden_assumptions: list[str] = Field(default_factory=list)
    reasoning_gaps: list[str] = Field(default_factory=list)
    confidence_calibration: Literal["overstated", "reasonable", "understated"]
    audit_summary: str

class Verdict(BaseModel):
    status: Literal["supported", "refuted", "inconclusive", "abstain"]
    confidence: Literal["low", "moderate", "high"]
    rationale: str
    decisive_evidence: list[str] = Field(default_factory=list)
    unresolved_questions: list[str] = Field(default_factory=list)
    abstention_reason: str | None = None
