"""Optional adapter to persist live TOPOS investigations in REMETHEON.

Install/use REMETHEON in the same Python environment. TOPOS remains the
specialist-agent runtime; REMETHEON validates and persists the resulting
typed report and retains authority over native mathematical verification.
"""
from __future__ import annotations

from typing import Any

from ..orchestrator import investigate


async def investigate_and_persist(
    claim: str,
    *,
    memory: Any,
    domain: str = "general",
    queue: Any = None,
    verification_target: dict | None = None,
    **investigation_options: Any,
) -> dict[str, Any]:
    """Run all six TOPOS agents, then hand the report to REMETHEON.

    memory must be the existing REMETHEON memory owner. If mathematical
    verification is requested, callers must supply both the existing
    UnifiedResearch queue and an explicit native verification target.
    """
    report = await investigate(
        claim=claim,
        domain=domain,
        **investigation_options,
    )
    try:
        from mathos.research.topos_agent_bridge import ingest_and_persist
    except ImportError as exc:
        raise RuntimeError(
            "REMETHEON must be installed and importable to persist this investigation"
        ) from exc
    handoff = ingest_and_persist(
        report,
        memory=memory,
        queue=queue,
        verification_target=verification_target,
    )
    return {
        "topos_report": report,
        "remetheon_handoff": handoff,
        "assurance": "agent_analysis_only",
        "native_verification_required": True,
    }
