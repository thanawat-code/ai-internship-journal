from app.ai.stub import StubAIService


def test_summary_detects_skills():
    ai = StubAIService()
    result = ai.generate_summary(
        "Networking", "Configured VLAN and validated network connectivity on Linux."
    )
    assert result.short_summary
    assert result.professional_summary
    assert "VLAN" in result.skills
    assert "Linux" in result.skills


def test_tags_are_deterministic():
    ai = StubAIService()
    text = ("Smart tagging", "Configured Cisco switch and VLANs.")
    assert ai.generate_tags(*text) == ai.generate_tags(*text)
    assert "Cisco" in ai.generate_tags(*text)


def test_embedding_dimension_and_stability():
    ai = StubAIService()
    v1 = ai.embed("hello world")
    v2 = ai.embed("hello world")
    assert len(v1) == 16
    assert v1 == v2


def test_report_handles_empty():
    ai = StubAIService()
    assert "No journal entries" in ai.generate_report("weekly", [])
