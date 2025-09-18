"""
Session management for the MiniTel-Lite client
"""

import time
from enum import Enum, auto
from typing import Optional, Callable

from ..utils.constants import (
    MAX_RETRIES,
    RETRY_DELAY_BASE,
    MAX_RETRY_DELAY,
    ERROR_MESSAGES
)
from ..utils.logging import get_logger
from ..protocol.commands import CommandHandler, CommandError
from ..protocol.frame import Frame, FrameError
from .connection import ConnectionManager, ConnectionError, ConnectionTimeoutError

logger = get_logger(__name__)

class SessionState(Enum):
    """Session states"""
    DISCONNECTED = auto()
    CONNECTING = auto()
    CONNECTED = auto()
    HELLO_SENT = auto()
    DUMP_IN_PROGRESS = auto()
    ERROR = auto()

class SessionError(Exception):
    """Base exception for session-related errors"""
    pass

class Session:
    """
    Manages protocol session and command sequence
    """
    
    def __init__(
        self,
        connection: ConnectionManager,
        on_state_change: Optional[Callable[[SessionState], None]] = None,
        recorder = None
    ):
        """
        Initialize session
        
        Args:
            connection (ConnectionManager): Connection manager instance
            on_state_change (Optional[Callable]): Callback for state changes
        """
        self.connection = connection
        self.command_handler = CommandHandler()
        self.state = SessionState.DISCONNECTED
        self.on_state_change = on_state_change
        self._retry_count = 0
        self._override_code = None
        self.recorder = recorder
    
    @property
    def override_code(self) -> Optional[str]:
        """Get retrieved override code"""
        return self._override_code
    
    def _set_state(self, state: SessionState):
        """Update session state and notify callback"""
        self.state = state
        if self.on_state_change:
            self.on_state_change(state)
    
    def connect(self) -> bool:
        """
        Establish connection and perform HELLO handshake
        
        Returns:
            bool: True if connection and handshake successful
        """
        try:
            self._set_state(SessionState.CONNECTING)
            
            # Connect to server
            if not self.connection.connect():
                return False
            
            self._set_state(SessionState.CONNECTED)
            
            # Perform HELLO handshake
            return self._send_hello()
            
        except Exception as e:
            logger.error("session_connect_failed", error=str(e))
            self._set_state(SessionState.ERROR)
            return False
    
    def _send_hello(self) -> bool:
        """
        Send HELLO command and verify response
        
        Returns:
            bool: True if handshake successful
        """
        try:
            # Create and send HELLO command
            hello_frame = self.command_handler.create_hello()
            self.connection.send_frame(hello_frame)
            
            self._set_state(SessionState.HELLO_SENT)
            
            # Wait for response
            response = self.connection.receive_frame()
            if not response:
                raise SessionError("No response to HELLO command")
            
            # Validate response
            self.command_handler.validate_response(hello_frame, response)
            
            # Record interaction
            if self.recorder:
                self.recorder.record_interaction(hello_frame, response)
            
            self._set_state(SessionState.CONNECTED)
            return True
            
        except Exception as e:
            logger.error("hello_handshake_failed", error=str(e))
            self._set_state(SessionState.ERROR)
            return False
    
    def execute_dump_sequence(self) -> bool:
        """
        Execute the double DUMP command sequence
        
        Returns:
            bool: True if sequence successful and override code retrieved
        """
        try:
            self._set_state(SessionState.DUMP_IN_PROGRESS)
            
            # First DUMP
            first_dump = self.command_handler.create_dump()
            self.connection.send_frame(first_dump)
            
            response = self.connection.receive_frame()
            if not response:
                raise SessionError("No response to first DUMP command")
            
            self.command_handler.validate_response(first_dump, response)
            
            # Record first DUMP interaction
            if self.recorder:
                self.recorder.record_interaction(first_dump, response)
            
            # Second DUMP
            second_dump = self.command_handler.create_dump()
            self.connection.send_frame(second_dump)
            
            response = self.connection.receive_frame()
            if not response:
                raise SessionError("No response to second DUMP command")
            
            self.command_handler.validate_response(second_dump, response)
            
            # Record second DUMP interaction
            if self.recorder:
                self.recorder.record_interaction(second_dump, response)
            
            # Check if successful
            if self.command_handler.is_dump_successful(response):
                self._override_code = response.payload.decode('utf-8')
                return True
            
            return False
            
        except Exception as e:
            logger.error("dump_sequence_failed", error=str(e))
            self._set_state(SessionState.ERROR)
            return False
    
    def disconnect(self):
        """Clean up session and disconnect"""
        try:
            if self.state != SessionState.DISCONNECTED:
                # Try to send STOP command
                stop_frame = self.command_handler.create_stop()
                self.connection.send_frame(stop_frame)
                
                # Wait for response (but don't fail if we don't get one)
                try:
                    response = self.connection.receive_frame()
                    if response:
                        self.command_handler.validate_response(stop_frame, response)
                except Exception:
                    pass
                
        finally:
            self.connection.disconnect()
            self._set_state(SessionState.DISCONNECTED)
            self.command_handler.reset_nonce()
    
    def retry_with_backoff(self, operation: Callable[[], bool]) -> bool:
        """
        Execute operation with exponential backoff retry
        
        Args:
            operation (Callable): Operation to retry
            
        Returns:
            bool: True if operation eventually succeeds
        """
        while self._retry_count < MAX_RETRIES:
            try:
                if operation():
                    self._retry_count = 0
                    return True
                
            except (ConnectionError, CommandError) as e:
                logger.warning(
                    "operation_failed",
                    retry=self._retry_count + 1,
                    max_retries=MAX_RETRIES,
                    error=str(e)
                )
                
                # Calculate delay
                delay = min(
                    RETRY_DELAY_BASE * (2 ** self._retry_count),
                    MAX_RETRY_DELAY
                )
                
                # Wait before retry
                time.sleep(delay)
                
                self._retry_count += 1
                
                # Reconnect if needed
                if isinstance(e, ConnectionError):
                    self.connect()
        
        self._retry_count = 0
        return False
