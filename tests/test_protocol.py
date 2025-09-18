"""
Tests for the MiniTel-Lite protocol implementation
"""

import pytest
from minitel_quest.protocol.frame import Frame, FrameError, InvalidFrameError
from minitel_quest.protocol.commands import CommandHandler, CommandError
from minitel_quest.utils.constants import CommandCode

def test_frame_creation():
    """Test frame creation with valid parameters"""
    frame = Frame(CommandCode.HELLO.value, 0)
    assert frame.cmd == CommandCode.HELLO.value
    assert frame.nonce == 0
    assert frame.payload == b""

def test_frame_invalid_command():
    """Test frame creation with invalid command"""
    with pytest.raises(InvalidFrameError):
        Frame(256, 0)  # Command code too large

def test_frame_invalid_nonce():
    """Test frame creation with invalid nonce"""
    with pytest.raises(InvalidFrameError):
        Frame(CommandCode.HELLO.value, -1)  # Negative nonce

def test_frame_encoding():
    """Test frame encoding"""
    frame = Frame(CommandCode.HELLO.value, 0)
    encoded = frame.encode()
    assert isinstance(encoded, bytes)
    assert len(encoded) > 0

def test_frame_decoding():
    """Test frame decoding"""
    original = Frame(CommandCode.HELLO.value, 0)
    encoded = original.encode()
    decoded, remaining = Frame.decode(encoded)
    
    assert decoded.cmd == original.cmd
    assert decoded.nonce == original.nonce
    assert decoded.payload == original.payload
    assert remaining == b""

def test_frame_partial_decoding():
    """Test decoding partial frame data"""
    frame = Frame(CommandCode.HELLO.value, 0)
    encoded = frame.encode()
    partial = encoded[:5]  # Incomplete frame
    
    result, remaining = Frame.decode(partial)
    assert result is None
    assert remaining == partial

def test_command_handler_nonce():
    """Test command handler nonce sequence"""
    handler = CommandHandler()
    
    # First nonce should be 0
    assert handler.next_nonce == 0
    
    # Should increment by 2 (client uses even nonces)
    assert handler.next_nonce == 2
    assert handler.next_nonce == 4

def test_command_handler_hello():
    """Test HELLO command creation"""
    handler = CommandHandler()
    frame = handler.create_hello()
    
    assert frame.cmd == CommandCode.HELLO.value
    assert frame.nonce == 0
    assert frame.payload == b""

def test_command_handler_dump():
    """Test DUMP command creation"""
    handler = CommandHandler()
    frame = handler.create_dump()
    
    assert frame.cmd == CommandCode.DUMP.value
    assert frame.nonce == 0
    assert frame.payload == b""

def test_command_handler_stop():
    """Test STOP command creation"""
    handler = CommandHandler()
    frame = handler.create_stop()
    
    assert frame.cmd == CommandCode.STOP_CMD.value
    assert frame.nonce == 0
    assert frame.payload == b""

def test_response_validation():
    """Test response validation"""
    handler = CommandHandler()
    
    # Create command and valid response
    command = Frame(CommandCode.HELLO.value, 0)
    response = Frame(CommandCode.HELLO_ACK.value, 1)
    
    # Should validate successfully
    assert handler.validate_response(command, response) is True

def test_invalid_response_nonce():
    """Test response validation with invalid nonce"""
    handler = CommandHandler()
    
    command = Frame(CommandCode.HELLO.value, 0)
    response = Frame(CommandCode.HELLO_ACK.value, 2)  # Wrong nonce
    
    with pytest.raises(CommandError):
        handler.validate_response(command, response)

def test_invalid_response_code():
    """Test response validation with invalid response code"""
    handler = CommandHandler()
    
    command = Frame(CommandCode.HELLO.value, 0)
    response = Frame(CommandCode.DUMP_OK.value, 1)  # Wrong response type
    
    with pytest.raises(CommandError):
        handler.validate_response(command, response)

def test_dump_success_check():
    """Test DUMP success detection"""
    handler = CommandHandler()
    
    # Create successful DUMP response
    response = Frame(CommandCode.DUMP_OK.value, 1)
    assert handler.is_dump_successful(response) is True
    
    # Create failed DUMP response
    response = Frame(CommandCode.DUMP_FAILED.value, 1)
    assert handler.is_dump_successful(response) is False
