"""
Tests for the MiniTel-Lite client components
"""

import pytest
import socket
from unittest.mock import Mock, patch

from minitel_quest.client.connection import ConnectionManager, ConnectionError, ConnectionTimeoutError
from minitel_quest.client.session import Session, SessionState
from minitel_quest.protocol.frame import Frame
from minitel_quest.protocol.commands import CommandHandler
from minitel_quest.utils.constants import CommandCode, DEFAULT_HOST, DEFAULT_PORT

# Mock socket for testing
class MockSocket:
    def __init__(self, test_data=None):
        self.test_data = test_data or b""
        self.sent_data = []
        self.closed = False
        self.timeout = None
        self._fileno = 1  # Mock file descriptor
    
    def connect(self, addr):
        if addr[0] == "error.host":
            raise socket.error("Connection failed")
        if addr[0] == "timeout.host":
            raise socket.timeout("Connection timed out")
    
    def settimeout(self, timeout):
        self.timeout = timeout
    
    def sendall(self, data):
        if self.closed:
            raise socket.error("Socket is closed")
        self.sent_data.append(data)
    
    def recv(self, bufsize):
        if self.closed:
            raise socket.error("Socket is closed")
        if not self.test_data:
            return b""
        data = self.test_data[:bufsize]
        self.test_data = self.test_data[bufsize:]
        return data
    
    def close(self):
        self.closed = True
    
    def fileno(self):
        """Mock fileno method for select compatibility"""
        return self._fileno

@pytest.fixture
def mock_socket():
    """Create mock socket for testing"""
    return MockSocket()

@pytest.fixture
def connection(mock_socket):
    """Create connection manager with mock socket"""
    with patch("socket.socket", return_value=mock_socket):
        conn = ConnectionManager(DEFAULT_HOST, DEFAULT_PORT)
        conn.connect()  # Ensure socket is created and connected
        yield conn

@pytest.fixture
def session(connection):
    """Create session with mock connection"""
    return Session(connection)

def test_connection_success(connection):
    """Test successful connection"""
    assert connection.connected is True

def test_connection_failure():
    """Test connection failure"""
    with patch("socket.socket", return_value=MockSocket()):
        conn = ConnectionManager("error.host", DEFAULT_PORT)
        with pytest.raises(ConnectionError):
            conn.connect()
        assert conn.connected is False

def test_connection_timeout():
    """Test connection timeout"""
    with patch("socket.socket", return_value=MockSocket()):
        conn = ConnectionManager("timeout.host", DEFAULT_PORT)
        with pytest.raises(ConnectionTimeoutError):
            conn.connect()
        assert conn.connected is False

def test_send_frame(connection):
    """Test sending frame"""
    frame = Frame(CommandCode.HELLO.value, 0)
    connection.send_frame(frame)
    assert len(connection.socket.sent_data) == 1

def test_send_frame_disconnected():
    """Test sending frame when disconnected"""
    conn = ConnectionManager(DEFAULT_HOST, DEFAULT_PORT)
    with pytest.raises(ConnectionError):
        frame = Frame(CommandCode.HELLO.value, 0)
        conn.send_frame(frame)

def test_receive_frame(connection):
    """Test receiving frame"""
    # Create test frame
    frame = Frame(CommandCode.HELLO_ACK.value, 1)
    encoded = frame.encode()
    
    # Setup mock socket with test data
    connection.socket.test_data = encoded
    
    # Mock select to simulate ready socket
    with patch("select.select", return_value=([connection.socket], [], [])):
        # Receive frame
        received = connection.receive_frame()
        assert received is not None
        assert received.cmd == frame.cmd
        assert received.nonce == frame.nonce

def test_session_state_transitions(session):
    """Test session state transitions"""
    # Initial state
    assert session.state == SessionState.DISCONNECTED
    
    # Mock successful connection
    with patch.object(session.connection, "send_frame"):
        with patch.object(session.connection, "receive_frame", return_value=Frame(CommandCode.HELLO_ACK.value, 1)):
            assert session.connect() is True
            assert session.state == SessionState.CONNECTED

def test_session_hello_handshake(session):
    """Test HELLO handshake"""
    # Setup mock connection
    session.connection.send_frame = Mock()
    session.connection.receive_frame = Mock(return_value=Frame(CommandCode.HELLO_ACK.value, 1))
    
    # Perform handshake
    assert session._send_hello() is True
    
    # Verify HELLO was sent
    assert session.connection.send_frame.called
    args = session.connection.send_frame.call_args[0][0]
    assert args.cmd == CommandCode.HELLO.value

def test_session_dump_sequence(session):
    """Test DUMP command sequence"""
    # Setup mock connection
    session.connection.send_frame = Mock()
    
    # Mock responses for first and second DUMP
    responses = [
        Frame(CommandCode.DUMP_FAILED.value, 1),  # First DUMP fails
        Frame(CommandCode.DUMP_OK.value, 3, b"OVERRIDE_CODE")  # Second DUMP succeeds
    ]
    session.connection.receive_frame = Mock(side_effect=responses)
    
    # Execute DUMP sequence
    assert session.execute_dump_sequence() is True
    assert session.override_code == "OVERRIDE_CODE"
    
    # Verify both DUMPs were sent
    assert session.connection.send_frame.call_count == 2

def test_session_cleanup(session):
    """Test session cleanup"""
    # Setup mock connection
    session.connection.send_frame = Mock()
    session.connection.receive_frame = Mock(return_value=Frame(CommandCode.STOP_OK.value, 1))
    session.state = SessionState.CONNECTED
    
    # Disconnect session
    session.disconnect()
    
    # Verify STOP command was sent
    assert session.connection.send_frame.called
    args = session.connection.send_frame.call_args[0][0]
    assert args.cmd == CommandCode.STOP_CMD.value
    
    # Verify state
    assert session.state == SessionState.DISCONNECTED

def test_session_retry_logic(session):
    """Test retry with backoff"""
    # Mock operation that fails twice then succeeds
    operation_calls = 0
    def test_operation():
        nonlocal operation_calls
        operation_calls += 1
        if operation_calls < 3:
            raise ConnectionError("Test error")
        return True
    
    # Execute with retry
    assert session.retry_with_backoff(test_operation) is True
    assert operation_calls == 3  # Two failures + one success
