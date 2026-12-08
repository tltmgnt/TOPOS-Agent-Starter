from topos.agents import make_evidence_analyst


def test_web_search_can_be_disabled():
    agent = make_evidence_analyst(web_search=False)
    assert agent.tools == []


def test_web_search_is_available_when_enabled():
    agent = make_evidence_analyst(web_search=True)
    assert len(agent.tools) == 1
    assert agent.tools[0].name == "web_search"
