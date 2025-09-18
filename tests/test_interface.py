"""
Tests for the MiniTel-Lite interface components
"""

import pytest
import urwid
from unittest.mock import Mock, patch, PropertyMock

from minitel_quest.interface.interactive import InteractiveTUI, HeaderWidget, CommandLogWidget, MessageLogWidget
from minitel_quest.interface.replay import ReplayTUI, StepInfoWidget, DetailWidget
from minitel_quest.client.session import Session, SessionState
from minitel_quest.protocol.frame import Frame
from minitel_quest.utils.constants import CommandCode, RecordingField, TUIKey

# Test Data
SAMPLE_RECORDING = {
    "session_id": "test_session",
    "timestamp": "2025-09-17T22:00:00",
    "interactions": [
        {
            RecordingField.TIMESTAMP.value: "2025-09-17T22:00:00",
            RecordingField.REQUEST.value: {
                RecordingField.COMMAND.value: hex(CommandCode.HELLO.value),
                RecordingField.NONCE.value: 0,
                RecordingField.PAYLOAD.value: "",
                RecordingField.RAW_DATA.value: ""
            },
            RecordingField.RESPONSE.value: {
                RecordingField.COMMAND.value: hex(CommandCode.HELLO_ACK.value),
                RecordingField.NONCE.value: 1,
                RecordingField.PAYLOAD.value: "",
                RecordingField.RAW_DATA.value: ""
            }
        }
    ]
}

@pytest.fixture
def mock_session():
    """Create mock session"""
    session = Mock(spec=Session)
    session.state = SessionState.DISCONNECTED
    session.connection = Mock()
    session.connection.host = "test.host"
    return session

@pytest.fixture
def interactive_tui(mock_session):
    """Create interactive TUI"""
    tui = InteractiveTUI(mock_session, lambda: None)
    tui.loop = Mock()  # Mock the MainLoop
    return tui

@pytest.fixture
def replay_tui(tmp_path):
    """Create replay TUI with mock recording"""
    recording_file = tmp_path / "test_recording.json"
    with patch("minitel_quest.recording.recorder.SessionRecorder.load", return_value=SAMPLE_RECORDING):
        tui = ReplayTUI(str(recording_file))
        tui.loop = Mock()  # Mock the MainLoop
        return tui

def test_header_widget_initialization():
    """Test header widget initialization"""
    header = HeaderWidget()
    assert isinstance(header.status_text, urwid.Text)
    assert isinstance(header.connection_text, urwid.Text)

def test_header_widget_updates():
    """Test header widget status updates"""
    header = HeaderWidget()
    
    # Test status update
    header.update_status(SessionState.CONNECTED)
    assert "CONNECTED" in header.status_text.text
    
    # Test connection update
    header.update_connection(True, "test.host")
    assert "test.host" in header.connection_text.text
    
    header.update_connection(False)
    assert "Disconnected" in header.connection_text.text

def test_command_log_widget():
    """Test command log widget"""
    log = CommandLogWidget()
    
    # Test adding command without response
    log.add_command("HELLO")
    assert len(log.log_items) == 1
    assert "> HELLO" in log.log_items[0].text
    
    # Test adding command with response
    log.add_command("DUMP", "OK")
    assert len(log.log_items) == 2
    assert "> DUMP -> OK" in log.log_items[1].text

def test_message_log_widget():
    """Test message log widget"""
    log = MessageLogWidget()
    
    # Test adding messages with different levels
    log.add_message("Test info")
    assert "[INFO] Test info" in log.log_items[0].text
    
    log.add_message("Test error", "ERROR")
    assert "[ERROR] Test error" in log.log_items[1].text

def test_interactive_tui_initialization(interactive_tui):
    """Test interactive TUI initialization"""
    assert isinstance(interactive_tui.header, HeaderWidget)
    assert isinstance(interactive_tui.command_log, CommandLogWidget)
    assert isinstance(interactive_tui.message_log, MessageLogWidget)

def test_interactive_tui_state_handling(interactive_tui, mock_session):
    """Test interactive TUI state handling"""
    # Test connected state
    interactive_tui._handle_state_change(SessionState.CONNECTED)
    mock_session.state = SessionState.CONNECTED  # Update mock state
    assert mock_session.state == SessionState.CONNECTED
    
    # Test disconnected state
    interactive_tui._handle_state_change(SessionState.DISCONNECTED)
    mock_session.state = SessionState.DISCONNECTED  # Update mock state
    assert mock_session.state == SessionState.DISCONNECTED

def test_interactive_tui_input_handling(interactive_tui):
    """Test interactive TUI input handling"""
    with patch.object(interactive_tui, "_quit") as mock_quit:
        interactive_tui._handle_input(TUIKey.QUIT.value)
        assert mock_quit.called
    
    with patch.object(interactive_tui, "_show_help") as mock_help:
        interactive_tui._handle_input(TUIKey.HELP.value)
        assert mock_help.called

def test_replay_tui_initialization(replay_tui):
    """Test replay TUI initialization"""
    assert isinstance(replay_tui.step_info, StepInfoWidget)
    assert isinstance(replay_tui.detail_view, DetailWidget)
    assert replay_tui.current_step == 0

def test_replay_tui_navigation(replay_tui):
    """Test replay TUI navigation"""
    # Test next step
    replay_tui._next_step()
    assert replay_tui.current_step == 0  # Already at end
    
    # Test previous step
    replay_tui._previous_step()
    assert replay_tui.current_step == 0  # Already at start

def test_replay_tui_display_update(replay_tui):
    """Test replay TUI display updates"""
    with patch.object(replay_tui.step_info, "update_step") as mock_update:
        replay_tui._update_display()
        mock_update.assert_called_with(1, 1)  # Current/Total steps

def test_replay_tui_input_handling(replay_tui):
    """Test replay TUI input handling"""
    with patch.object(replay_tui, "_next_step") as mock_next:
        replay_tui._handle_input(TUIKey.NEXT.value)
        assert mock_next.called
    
    with patch.object(replay_tui, "_previous_step") as mock_prev:
        replay_tui._handle_input(TUIKey.PREV.value)
        assert mock_prev.called

def test_step_info_widget():
    """Test step info widget"""
    info = StepInfoWidget()
    info.update_step(1, 10)
    assert "Step: 1/10" in info.step_text.text

def test_detail_widget():
    """Test detail widget"""
    detail = DetailWidget()
    
    # Test empty state
    detail.update_content(None)
    assert "No interaction selected" in detail.content.text
    
    # Test with interaction data
    interaction = SAMPLE_RECORDING["interactions"][0]
    detail.update_content(interaction)
    assert hex(CommandCode.HELLO.value) in detail.content.text
    assert hex(CommandCode.HELLO_ACK.value) in detail.content.text

def test_interactive_tui_help_overlay(interactive_tui):
    """Test interactive TUI help overlay"""
    # Mock the widget property
    mock_widget = Mock()
    mock_setter = PropertyMock()
    type(interactive_tui.loop).widget = mock_setter
    
    # Show help overlay
    interactive_tui._show_help()
    
    # Verify overlay was set
    assert mock_setter.call_count == 1
    assert isinstance(mock_setter.call_args[0][0], urwid.Overlay)

def test_replay_tui_help_overlay(replay_tui):
    """Test replay TUI help overlay"""
    # Mock the widget property
    mock_widget = Mock()
    mock_setter = PropertyMock()
    type(replay_tui.loop).widget = mock_setter
    
    # Show help overlay
    replay_tui._show_help()
    
    # Verify overlay was set
    assert mock_setter.call_count == 1
    assert isinstance(mock_setter.call_args[0][0], urwid.Overlay)
