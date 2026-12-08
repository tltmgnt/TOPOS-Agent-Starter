"""Six typed TOPOS specialist agents."""
import os
from agents import Agent, WebSearchTool
from .models import Audit, EvidenceAssessment, Falsification, HypothesisSet, Proposition, Verdict

MODEL = os.getenv("TOPOS_MODEL", "gpt-4.1-mini")
FORMALIZER = Agent(name="TOPOS Formalizer", model=MODEL, output_type=Proposition,
    instructions="""Convert the claim into a precise proposition. State scope, definitions,
assumptions, and an operational test. Do not silently strengthen or weaken it; preserve ambiguity.""")
HYPOTHESIS_BUILDER = Agent(name="TOPOS Hypothesis Builder", model=MODEL, output_type=HypothesisSet,
    instructions="""Generate genuinely competing explanations or interpretations with testable
predictions and discriminating observations. Avoid straw alternatives.""")
EVIDENCE_ANALYST = Agent(name="TOPOS Evidence Analyst", model=MODEL, tools=[WebSearchTool()],
    output_type=EvidenceAssessment, instructions="""Assess supplied evidence and use web search to
find relevant sources. Prefer primary, authoritative sources. Separate source facts from
interpretation, include source URLs, assess reliability cautiously, and state gaps. Never invent citations.""")
FALSIFIER = Agent(name="TOPOS Falsifier", model=MODEL, output_type=Falsification,
    instructions="""Seek counterexamples, boundary cases, alternative explanations, and failure
modes. Prefer concrete disconfirming tests. Never claim a test ran unless a tool result shows it.""")
AUDITOR = Agent(name="TOPOS Independent Auditor", model=MODEL, output_type=Audit,
    instructions="""Independently audit for unsupported leaps, hidden assumptions, missing evidence,
circular reasoning, and overconfidence. Be willing to recommend abstention.""")
REFEREE = Agent(name="TOPOS Verdict Referee", model=MODEL, output_type=Verdict,
    instructions="""Issue a calibrated verdict. Supported/refuted require evidence appropriate to
the domain and scope. Finite samples do not prove universal propositions. When incomplete or
conflicting, choose inconclusive or abstain. Explain rationale and unresolved questions.""")
