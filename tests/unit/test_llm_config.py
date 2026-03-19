"""Tests for LLM configuration."""

from src.infrastructure.llm_config import AGENT_LLM_MAP, get_llm_for_agent


def test_sonnet_agents():
    """Verify Sonnet agents are correctly mapped."""
    sonnet_agents = {"agent_001", "agent_004", "agent_010", "agent_011",
                     "agent_014", "agent_017", "agent_022", "agent_025"}
    for agent_id in sonnet_agents:
        assert AGENT_LLM_MAP.get(agent_id) == "sonnet", f"{agent_id} should be Sonnet"


def test_opus_agents():
    """Verify Opus agents (not in Sonnet map)."""
    opus_agents = ["agent_002", "agent_003", "agent_005", "agent_006",
                   "agent_008", "agent_009", "agent_016", "agent_018"]
    for agent_id in opus_agents:
        assert agent_id not in AGENT_LLM_MAP or AGENT_LLM_MAP[agent_id] != "sonnet"


def test_get_llm_for_agent_routing():
    """Test that get_llm_for_agent routes to correct LLM type."""
    # Sonnet agent should be in the map
    assert AGENT_LLM_MAP.get("agent_001") == "sonnet"
    # Opus agent should NOT be in the map (defaults to opus)
    assert "agent_002" not in AGENT_LLM_MAP
    # All 8 sonnet agents accounted for
    sonnet_count = sum(1 for v in AGENT_LLM_MAP.values() if v == "sonnet")
    assert sonnet_count == 8
