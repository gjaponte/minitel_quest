"""
Integration tests for the MiniTel-Lite client
"""

import os
import pytest
import socket
import threading
import time
from unittest.mock import Mock, patch
from typing import Tuple, Optional

from minitel_quest.client.connection import ConnectionManager
from minitel_quest.client.session import Session, SessionState
from minitel_quest.protocol.frame import Frame
from minitel_quest.protocol.commands import CommandHandler
from minitel_quest.recording.recorder import SessionRecorder
from minitel_quest.utils.constants import CommandCode, RecordingField, DEFAULT_PORT

# Test port to avoid conflicts
TEST_PORT = 7322

# Mock Server Implementation
class MockServer:
    """Mock MiniTel-Lite server for testing"""
    
    def __init__(self, port: int = TEST_PORT):
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.socket.bind(("localhost", port))
        self.socket.listen(5)  # Increased backlog for concurrent connections
        self.running = False
        self.handler = CommandHandler()
        self.override_code = "TEST_OVERRIDE_CODE"
        self.dump_count = 0
        self.clients = []
    
    def start(self):
        """Start mock server"""
        self.running = True
        self.thread = threading.Thread(target=self._run)
        self.thread.daemon = True
        self.thread.start()
        # Give server time to start
        time.sleep(0.1)
    
    def stop(self):
        """Stop mock server"""
        self.running = False
        # Close all client connections
        for client in self.clients:
            try:
                client.close()
            except:
                pass
        self.clients.clear()
        
        try:
            # Connect to self to break accept loop
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect(("localhost", self.port))
        except:
            pass
        self.socket.close()
    
    def _run(self):
        """Server main loop"""
        while self.running:
            try:
                client, addr = self.socket.accept()
                self.clients.append(client)
                threading.Thread(
                    target=self._handle_client,
                    args=(client,),
                    daemon=True
                ).start()
            except socket.error:
                if not self.running:
                    break
    
    def _handle_client(self, client: socket.socket):
        """Handle client connection"""
        try:
            buffer = b""
            while self.running:
                data = client.recv(4096)
                if not data:
                    break
                
                buffer += data
                frame, buffer = Frame.decode(buffer)
                
                if frame:
                    response = self._handle_frame(frame)
                    if response:
                        client.sendall(response.encode())
        
        except Exception:
            pass
        finally:
            if client in self.clients:
                self.clients.remove(client)
            client.close()
    
    def _handle_frame(self, frame: Frame) -> Optional[Frame]:
        """Handle received frame"""
        if frame.cmd == CommandCode.HELLO.value:
            return Frame(CommandCode.HELLO_ACK.value, frame.nonce + 1)
            
        elif frame.cmd == CommandCode.DUMP.value:
            self.dump_count += 1
            if self.dump_count == 2:
                return Frame(
                    CommandCode.DUMP_OK.value,
                    frame.nonce + 1,
                    self.override_code.encode()
                )
            return Frame(CommandCode.DUMP_FAILED.value, frame.nonce + 1)
            
        elif frame.cmd == CommandCode.STOP_CMD.value:
            return Frame(CommandCode.STOP_OK.value, frame.nonce + 1)
        
        return None

@pytest.fixture
def mock_server():
    """Create and run mock server"""
    server = MockServer()
    server.start()
    yield server
    server.stop()

@pytest.fixture
def connection():
    """Create connection to mock server"""
    return ConnectionManager("localhost", TEST_PORT)

@pytest.fixture
def session(connection):
    """Create session with mock server connection"""
    return Session(connection)

@pytest.fixture
def recorder():
    """Create session recorder"""
    return SessionRecorder("test_integration")

def test_connection_lifecycle(mock_server, connection):
    """Test complete connection lifecycle"""
    # Connect
    assert connection.connect() is True
    assert connection.connected is True
    
    # Disconnect
    connection.disconnect()
    assert connection.connected is False

def test_session_handshake(mock_server, session):
    """Test session handshake"""
    # Connect and perform handshake
    assert session.connect() is True
    assert session.state == SessionState.CONNECTED

def test_dump_sequence(mock_server, session):
    """Test DUMP command sequence"""
    # Connect
    assert session.connect() is True
    
    # Execute DUMP sequence
    assert session.execute_dump_sequence() is True
    assert session.override_code == "TEST_OVERRIDE_CODE"

def test_session_recording(mock_server, session, recorder, tmp_path):
    """Test session recording"""
    # Setup recording directory
    recording_dir = tmp_path / "recordings"
    recording_dir.mkdir()
    
    with patch("os.path.exists", return_value=True):
        with patch.object(recorder, "_get_filename") as mock_filename:
            mock_filename.return_value = str(recording_dir / "test_recording.json")
            
            # Connect and execute commands
            assert session.connect() is True
            
            # Record HELLO interaction
            hello_frame = session.command_handler.create_hello()
            response = Frame(CommandCode.HELLO_ACK.value, 1)
            recorder.record_interaction(hello_frame, response)
            
            # Record DUMP interaction
            dump_frame = session.command_handler.create_dump()
            response = Frame(
                CommandCode.DUMP_OK.value,
                3,
                "TEST_OVERRIDE_CODE".encode()
            )
            recorder.record_interaction(dump_frame, response)
            
            # Save recording
            recorder.save()
            
            # Verify recording
            assert len(recorder.interactions) == 2
            assert recorder.interactions[0][RecordingField.REQUEST.value][RecordingField.COMMAND.value] == hex(CommandCode.HELLO.value)
            assert recorder.interactions[1][RecordingField.REQUEST.value][RecordingField.COMMAND.value] == hex(CommandCode.DUMP.value)

def test_complete_workflow(mock_server, session, recorder, tmp_path):
    """Test complete workflow with recording"""
    # Setup recording
    recording_dir = tmp_path / "recordings"
    recording_dir.mkdir()
    
    with patch("os.path.exists", return_value=True):
        with patch.object(recorder, "_get_filename") as mock_filename:
            mock_filename.return_value = str(recording_dir / "test_recording.json")
            
            # Connect
            assert session.connect() is True
            assert session.state == SessionState.CONNECTED
            
            # Record connection
            hello_frame = session.command_handler.create_hello()
            response = Frame(CommandCode.HELLO_ACK.value, 1)
            recorder.record_interaction(hello_frame, response)
            
            # Execute DUMP sequence
            assert session.execute_dump_sequence() is True
            assert session.override_code == "TEST_OVERRIDE_CODE"
            
            # Record DUMP sequence
            dump_frame = session.command_handler.create_dump()
            response = Frame(
                CommandCode.DUMP_OK.value,
                3,
                "TEST_OVERRIDE_CODE".encode()
            )
            recorder.record_interaction(dump_frame, response)
            
            # Disconnect
            session.disconnect()
            assert session.state == SessionState.DISCONNECTED
            
            # Save recording
            recorder.save()
            
            # Verify recording contains all interactions
            assert len(recorder.interactions) == 2
            assert recorder.interactions[0][RecordingField.REQUEST.value][RecordingField.COMMAND.value] == hex(CommandCode.HELLO.value)
            assert recorder.interactions[1][RecordingField.REQUEST.value][RecordingField.COMMAND.value] == hex(CommandCode.DUMP.value)

def test_error_handling(mock_server, session):
    """Test error handling and recovery"""
    # Connect
    assert session.connect() is True
    
    # Simulate connection loss
    session.connection.socket.close()
    
    # Attempt operation with retry
    def test_operation():
        if not session.connection.connected:
            session.connect()
        return True
    
    assert session.retry_with_backoff(test_operation) is True
    assert session.state == SessionState.CONNECTED

def test_concurrent_connections(mock_server):
    """Test multiple concurrent connections"""
    # Create multiple connections
    connections = []
    try:
        # Create and connect each connection
        for _ in range(3):
            conn = ConnectionManager("localhost", TEST_PORT)
            assert conn.connect() is True
            assert conn.connected is True
            connections.append(conn)
            # Add small delay between connections
            time.sleep(0.1)
    finally:
        # Disconnect all
        for conn in connections:
            try:
                conn.disconnect()
            except:
                pass
            assert conn.connected is False
