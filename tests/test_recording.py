"""
Tests for the MiniTel-Lite session recording functionality
"""

import os
import json
import pytest
from datetime import datetime, UTC
from unittest.mock import patch, mock_open, Mock, PropertyMock

from minitel_quest.recording.recorder import SessionRecorder, RecordingError
from minitel_quest.protocol.frame import Frame
from minitel_quest.utils.constants import CommandCode, RecordingField, RECORDING_DIR

# Test timestamp
TEST_TIMESTAMP = "2025-09-17T22:00:00"

@pytest.fixture
def mock_datetime():
    """Create mock datetime with fixed time"""
    mock_dt = datetime(2025, 9, 17, 22, 0, 0, tzinfo=UTC)
    with patch("minitel_quest.recording.recorder.datetime") as mock_datetime:
        mock_datetime.now.return_value = mock_dt
        mock_datetime.UTC = UTC
        mock_datetime.utcnow = Mock(return_value=mock_dt)
        yield mock_dt

@pytest.fixture
def recorder(mock_datetime):
    """Create session recorder with fixed session ID"""
    return SessionRecorder("test_session")

@pytest.fixture
def sample_frames():
    """Create sample frames for testing"""
    return {
        "request": Frame(CommandCode.HELLO.value, 0),
        "response": Frame(CommandCode.HELLO_ACK.value, 1)
    }

def test_recorder_initialization():
    """Test recorder initialization"""
    recorder = SessionRecorder("test_session")
    assert recorder.session_id == "test_session"
    assert recorder.interactions == []

def test_recorder_auto_session_id(mock_datetime):
    """Test automatic session ID generation"""
    recorder = SessionRecorder()
    assert recorder.session_id == "20250917_220000"

def test_record_interaction(recorder, sample_frames):
    """Test recording an interaction"""
    recorder.record_interaction(
        sample_frames["request"],
        sample_frames["response"]
    )
    
    assert len(recorder.interactions) == 1
    interaction = recorder.interactions[0]
    
    # Verify request data
    request = interaction[RecordingField.REQUEST.value]
    assert request[RecordingField.COMMAND.value] == hex(CommandCode.HELLO.value)
    assert request[RecordingField.NONCE.value] == 0
    
    # Verify response data
    response = interaction[RecordingField.RESPONSE.value]
    assert response[RecordingField.COMMAND.value] == hex(CommandCode.HELLO_ACK.value)
    assert response[RecordingField.NONCE.value] == 1

def test_record_interaction_no_response(recorder, sample_frames):
    """Test recording an interaction without response"""
    recorder.record_interaction(sample_frames["request"], None)
    
    assert len(recorder.interactions) == 1
    interaction = recorder.interactions[0]
    
    # Verify request data
    assert RecordingField.REQUEST.value in interaction
    # Verify no response data
    assert RecordingField.RESPONSE.value not in interaction

def test_save_recording(recorder, sample_frames, tmp_path, mock_datetime):
    """Test saving recording to file"""
    # Record some interactions
    recorder.record_interaction(
        sample_frames["request"],
        sample_frames["response"]
    )
    
    # Mock recording directory
    test_recording_dir = tmp_path / "recordings"
    test_recording_dir.mkdir()
    
    # Expected data
    expected_data = {
        "session_id": "test_session",
        "timestamp": TEST_TIMESTAMP,
        "interactions": recorder.interactions
    }
    
    with patch("os.path.exists", return_value=True):
        with patch("builtins.open", mock_open()) as mock_file:
            with patch.object(recorder, "_get_filename") as mock_filename:
                mock_filename.return_value = str(test_recording_dir / "test_recording.json")
                recorder.save()
    
    # Verify file was written
    mock_file.assert_called_once()
    
    # Verify written data
    write_call = mock_file().write.call_args[0][0]
    data = json.loads(write_call)
    
    assert data["session_id"] == expected_data["session_id"]
    assert data["timestamp"] == expected_data["timestamp"]
    assert len(data["interactions"]) == len(expected_data["interactions"])

def test_load_recording(tmp_path):
    """Test loading recording from file"""
    # Create test recording file
    test_data = {
        "session_id": "test_session",
        "timestamp": TEST_TIMESTAMP,
        "interactions": [{
            RecordingField.TIMESTAMP.value: TEST_TIMESTAMP,
            RecordingField.REQUEST.value: {
                RecordingField.COMMAND.value: hex(CommandCode.HELLO.value),
                RecordingField.NONCE.value: 0,
                RecordingField.PAYLOAD.value: "",
                RecordingField.RAW_DATA.value: ""
            }
        }]
    }
    
    test_file = tmp_path / "test_recording.json"
    test_file.write_text(json.dumps(test_data))
    
    # Load recording
    data = SessionRecorder.load(str(test_file))
    
    assert data["session_id"] == "test_session"
    assert len(data["interactions"]) == 1

def test_load_recording_not_found():
    """Test loading non-existent recording"""
    with pytest.raises(RecordingError):
        SessionRecorder.load("nonexistent.json")

def test_load_recording_invalid_json(tmp_path):
    """Test loading invalid JSON recording"""
    # Create invalid JSON file
    test_file = tmp_path / "invalid.json"
    test_file.write_text("invalid json")
    
    with pytest.raises(RecordingError):
        SessionRecorder.load(str(test_file))

def test_clear_recording(recorder, sample_frames):
    """Test clearing recorded interactions"""
    # Record some interactions
    recorder.record_interaction(
        sample_frames["request"],
        sample_frames["response"]
    )
    
    assert len(recorder.interactions) == 1
    
    # Clear recordings
    recorder.clear()
    assert len(recorder.interactions) == 0

def test_recording_directory_creation():
    """Test recording directory creation"""
    with patch("os.path.exists", return_value=False):
        with patch("os.makedirs") as mock_makedirs:
            SessionRecorder()
            mock_makedirs.assert_called_once_with(RECORDING_DIR)

def test_multiple_interactions(recorder, sample_frames):
    """Test recording multiple interactions"""
    # Record first interaction
    recorder.record_interaction(
        sample_frames["request"],
        sample_frames["response"]
    )
    
    # Record second interaction
    dump_request = Frame(CommandCode.DUMP.value, 2)
    dump_response = Frame(CommandCode.DUMP_OK.value, 3)
    recorder.record_interaction(dump_request, dump_response)
    
    assert len(recorder.interactions) == 2
    
    # Verify chronological order
    first = recorder.interactions[0]
    second = recorder.interactions[1]
    
    assert first[RecordingField.REQUEST.value][RecordingField.COMMAND.value] == hex(CommandCode.HELLO.value)
    assert second[RecordingField.REQUEST.value][RecordingField.COMMAND.value] == hex(CommandCode.DUMP.value)
