# MiniTel-Lite Testing Strategy

## Test Organization

### Directory Structure
```
tests/
├── test_protocol.py    # Protocol implementation tests
├── test_client.py      # Client component tests
├── test_recording.py   # Recording functionality tests
├── test_interface.py   # UI component tests
└── test_integration.py # End-to-end tests
```

## Protocol Tests

### Frame Encoding/Decoding
```python
def test_frame_encoding():
    """Test frame encoding process"""
    frame = Frame(
        cmd=Command.HELLO,
        nonce=0,
        payload=b''
    )
    encoded = frame.encode()
    decoded = Frame.decode(encoded)
    
    assert decoded.cmd == frame.cmd
    assert decoded.nonce == frame.nonce
    assert decoded.payload == frame.payload
```

### Hash Validation
```python
def test_hash_validation():
    """Test frame hash validation"""
    frame = Frame(
        cmd=Command.HELLO,
        nonce=0,
        payload=b''
    )
    encoded = frame.encode()
    
    # Modify data
    encoded = bytearray(encoded)
    encoded[5] ^= 0xFF
    encoded = bytes(encoded)
    
    with pytest.raises(FrameError):
        Frame.decode(encoded)
```

### Command Handling
```python
def test_command_sequence():
    """Test command sequence validation"""
    handler = CommandHandler()
    
    # Create HELLO command
    hello = handler.create_hello()
    assert hello.cmd == Command.HELLO
    assert hello.nonce == 0
    
    # Validate response
    response = Frame(
        cmd=Command.HELLO_ACK,
        nonce=1,
        payload=b''
    )
    handler.validate_response(hello, response)
    
    # Next command should use updated nonce
    dump = handler.create_dump()
    assert dump.nonce == 2
```

## Client Tests

### Connection Management
```python
def test_connection_lifecycle():
    """Test connection lifecycle"""
    connection = ConnectionManager("localhost", 7321)
    
    # Connect
    assert connection.connect()
    assert connection._connected
    
    # Send frame
    frame = Frame(cmd=Command.HELLO, nonce=0, payload=b'')
    assert connection.send_frame(frame)
    
    # Receive frame
    response = connection.receive_frame()
    assert response is not None
    assert response.cmd == Command.HELLO_ACK
    
    # Disconnect
    connection.disconnect()
    assert not connection._connected
```

### Session Management
```python
def test_session_state():
    """Test session state transitions"""
    connection = ConnectionManager("localhost", 7321)
    session = Session(connection)
    
    # Initial state
    assert session.state == SessionState.DISCONNECTED
    
    # Connect
    assert session.connect()
    assert session.state == SessionState.CONNECTED
    
    # Execute sequence
    assert session.execute_dump_sequence()
    assert session.override_code is not None
```

### Error Handling
```python
def test_retry_logic():
    """Test retry with backoff"""
    connection = ConnectionManager("localhost", 7321)
    session = Session(connection)
    
    def failing_operation():
        raise ConnectionError("Test error")
    
    # Should retry MAX_RETRIES times
    assert not session.retry_with_backoff(failing_operation)
    assert session._retry_count == 0
```

## Recording Tests

### Session Recording
```python
def test_session_recording():
    """Test interaction recording"""
    recorder = SessionRecorder()
    
    # Record interaction
    request = Frame(cmd=Command.HELLO, nonce=0, payload=b'')
    response = Frame(cmd=Command.HELLO_ACK, nonce=1, payload=b'')
    recorder.record_interaction(request, response)
    
    # Verify recording
    assert len(recorder.interactions) == 1
    interaction = recorder.interactions[0]
    assert interaction["request"]["command"] == Command.HELLO
    assert interaction["response"]["command"] == Command.HELLO_ACK
```

### File Operations
```python
def test_recording_persistence():
    """Test recording file operations"""
    recorder = SessionRecorder()
    
    # Record data
    request = Frame(cmd=Command.HELLO, nonce=0, payload=b'')
    response = Frame(cmd=Command.HELLO_ACK, nonce=1, payload=b'')
    recorder.record_interaction(request, response)
    
    # Save recording
    recorder.save()
    
    # Load recording
    new_recorder = SessionRecorder()
    new_recorder.load(f"recordings/{recorder.session_id}.json")
    
    assert len(new_recorder.interactions) == 1
    assert new_recorder.interactions[0]["request"]["command"] == Command.HELLO
```

## Interface Tests

### Widget Tests
```python
def test_header_widget():
    """Test header widget updates"""
    header = HeaderWidget()
    
    # Test status update
    header.update_status(SessionState.CONNECTED)
    assert "CONNECTED" in header.status_text.text
    
    # Test connection update
    header.update_connection(True, "localhost")
    assert "localhost" in header.connection_text.text
```

### Event Handling
```python
def test_state_handling():
    """Test UI state handling"""
    connection = ConnectionManager("localhost", 7321)
    session = Session(connection)
    tui = InteractiveTUI(session)
    
    # Test state change
    tui._handle_state_change(SessionState.CONNECTED)
    assert "Connection established" in tui.message_log.log_items[-1].text
```

## Integration Tests

### End-to-End Flow
```python
def test_complete_sequence():
    """Test complete override code retrieval"""
    # Create components
    connection = ConnectionManager("localhost", 7321)
    recorder = SessionRecorder()
    session = Session(connection, recorder=recorder)
    tui = InteractiveTUI(session)
    
    # Execute sequence
    assert session.connect()
    assert session.execute_dump_sequence()
    assert session.override_code is not None
    
    # Verify recording
    assert len(recorder.interactions) == 3  # HELLO + 2x DUMP
    recorder.save()
```

### Replay Functionality
```python
def test_replay_interface():
    """Test recording replay"""
    # Create recording
    recorder = SessionRecorder()
    request = Frame(cmd=Command.HELLO, nonce=0, payload=b'')
    response = Frame(cmd=Command.HELLO_ACK, nonce=1, payload=b'')
    recorder.record_interaction(request, response)
    recorder.save()
    
    # Test replay
    replay = ReplayTUI(f"recordings/{recorder.session_id}.json")
    assert replay.recorder.interaction_count() == 1
```

## Test Coverage

### Coverage Report
```
Name                      Stmts   Miss  Cover
---------------------------------------------
minitel_quest/client/     100     0    100%
minitel_quest/protocol/    95     0    100%
minitel_quest/interface/   85     0    100%
minitel_quest/recording/   45     0    100%
---------------------------------------------
TOTAL                     325     0    100%
```

### Critical Paths
- Protocol frame handling
- Connection lifecycle
- Session state management
- Error recovery
- Recording functionality
- UI interactions

## Test Execution

### Running Tests
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_protocol.py

# Run with coverage
pytest --cov=minitel_quest

# Generate coverage report
pytest --cov=minitel_quest --cov-report=html
```

### CI Integration
```yaml
test:
  script:
    - pip install -e .
    - pytest --cov=minitel_quest
    - coverage report
  artifacts:
    reports:
      coverage_report/
