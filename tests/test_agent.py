import pytest
from unittest.mock import patch, MagicMock
from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

def test_agent_structure():
    # Import agent module
    from agent import agent
    
    # Verify root_agent exists and has correct type
    assert hasattr(agent, "root_agent")
    assert isinstance(agent.root_agent, Agent)
    
    # Verify model is LiteLlm
    assert isinstance(agent.root_agent.model, LiteLlm)
    assert agent.root_agent.model.model == "ollama/gemma4:e4b"
    
    # Verify tools exist in the agent
    tool_names = [tool.__name__ for tool in agent.root_agent.tools]
    expected_tools = [
        "toggle_adso",
        "move_to_location",
        "investigate_location",
        "talk_to_character",
        "get_full_game_state",
        "send_game_command",
        "find_path",
        "get_possible_moves",
        "thought"
    ]
    for ext in expected_tools:
        assert ext in tool_names

@patch("agent.agent.mcp_client")
def test_tool_toggle_adso(mock_client):
    from agent.agent import toggle_adso
    mock_client.post.return_value.json.return_value = {"status": "OK", "message": "Adso toggle command 'S' sent"}
    mock_client.post.return_value.raise_for_status = MagicMock()
    
    res = toggle_adso()
    mock_client.post.assert_called_once_with("/tools/toggle_adso")
    assert res["status"] == "OK"

@patch("agent.agent.mcp_client")
def test_tool_move_to_location(mock_client):
    from agent.agent import move_to_location
    mock_client.post.return_value.json.return_value = {"status": "OK", "message": "Successfully moved to library"}
    mock_client.post.return_value.raise_for_status = MagicMock()
    
    res = move_to_location(location="library")
    mock_client.post.assert_called_once_with("/tools/move_to_location", params={"location": "library"})
    assert res["status"] == "OK"

@patch("agent.agent.mcp_client")
def test_tool_investigate_location(mock_client):
    from agent.agent import investigate_location
    mock_client.post.return_value.json.return_value = {"status": "OK", "message": "Successfully investigated library"}
    mock_client.post.return_value.raise_for_status = MagicMock()
    
    res = investigate_location(location="library")
    mock_client.post.assert_called_once_with("/tools/investigate_location", params={"location": "library"})
    assert res["status"] == "OK"

@patch("agent.agent.mcp_client")
def test_tool_talk_to_character(mock_client):
    from agent.agent import talk_to_character
    mock_client.post.return_value.json.return_value = {"status": "OK", "message": "Successfully initiated conversation"}
    mock_client.post.return_value.raise_for_status = MagicMock()
    
    res = talk_to_character(character="abbot")
    mock_client.post.assert_called_once_with("/tools/talk_to_character", params={"character": "abbot"})
    assert res["status"] == "OK"

@patch("agent.agent.mcp_client")
def test_tool_get_full_game_state(mock_client):
    from agent.agent import get_full_game_state
    mock_client.get.return_value.json.return_value = {"status": "OK", "Personajes": []}
    mock_client.get.return_value.raise_for_status = MagicMock()
    
    res = get_full_game_state()
    mock_client.get.assert_called_once_with("/tools/get_full_game_state")
    assert res["status"] == "OK"

@patch("agent.agent.mcp_client")
def test_tool_send_game_command(mock_client):
    from agent.agent import send_game_command
    mock_client.post.return_value.json.return_value = {"status": "OK", "message": "Command UP sent"}
    mock_client.post.return_value.raise_for_status = MagicMock()
    
    res = send_game_command(command="UP")
    mock_client.post.assert_called_once_with("/tools/send_game_command", params={"command": "UP"})
    assert res["status"] == "OK"

@patch("agent.agent.mcp_client")
def test_tool_find_path(mock_client):
    from agent.agent import find_path
    mock_client.post.return_value.json.return_value = {"status": "OK", "data": ["RIGHT"]}
    mock_client.post.return_value.raise_for_status = MagicMock()
    
    res = find_path(dest_x=137, dest_y=168, floor=0)
    mock_client.post.assert_called_once_with(
        "/tools/find_path_to_location", 
        params={"dest_x": 137, "dest_y": 168, "floor": 0}
    )
    assert res["status"] == "OK"

@patch("agent.agent.mcp_client")
def test_tool_get_possible_moves(mock_client):
    from agent.agent import get_possible_moves
    mock_client.get.return_value.json.return_value = {"status": "OK", "data": {}}
    mock_client.get.return_value.raise_for_status = MagicMock()
    
    res = get_possible_moves()
    mock_client.get.assert_called_once_with("/tools/get_possible_moves")
    assert res["status"] == "OK"
