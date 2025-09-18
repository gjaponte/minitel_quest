"""
Command implementations for the MiniTel-Lite protocol
"""

from typing import Optional, Tuple
from ..utils.constants import CommandCode
from ..utils.logging import get_logger
from .frame import Frame, FrameError

logger = get_logger(__name__)

class CommandError(Exception):
    """Base exception for command-related errors"""
    pass

class CommandHandler:
    """
    Handles creation and validation of protocol commands
    """
    
    def __init__(self):
        self._current_nonce = 0
    
    @property
    def next_nonce(self) -> int:
        """Get next nonce value and increment counter"""
        nonce = self._current_nonce
        self._current_nonce += 2  # Client uses even nonces
        return nonce
    
    def create_hello(self) -> Frame:
        """
        Create HELLO command frame
        
        Returns:
            Frame: Encoded HELLO command
        """
        try:
            return Frame(
                cmd=CommandCode.HELLO.value,
                nonce=self.next_nonce,
                payload=b""
            )
        except Exception as e:
            logger.error("hello_creation_failed", error=str(e))
            raise CommandError(f"Failed to create HELLO command: {e}")
    
    def create_dump(self) -> Frame:
        """
        Create DUMP command frame
        
        Returns:
            Frame: Encoded DUMP command
        """
        try:
            return Frame(
                cmd=CommandCode.DUMP.value,
                nonce=self.next_nonce,
                payload=b""
            )
        except Exception as e:
            logger.error("dump_creation_failed", error=str(e))
            raise CommandError(f"Failed to create DUMP command: {e}")
    
    def create_stop(self) -> Frame:
        """
        Create STOP_CMD command frame
        
        Returns:
            Frame: Encoded STOP_CMD command
        """
        try:
            return Frame(
                cmd=CommandCode.STOP_CMD.value,
                nonce=self.next_nonce,
                payload=b""
            )
        except Exception as e:
            logger.error("stop_creation_failed", error=str(e))
            raise CommandError(f"Failed to create STOP command: {e}")
    
    def validate_response(self, command: Frame, response: Frame) -> bool:
        """
        Validate response frame against sent command
        
        Args:
            command (Frame): Sent command frame
            response (Frame): Received response frame
            
        Returns:
            bool: True if response is valid
            
        Raises:
            CommandError: If response validation fails
        """
        try:
            # Verify nonce sequence
            expected_nonce = command.nonce + 1
            if response.nonce != expected_nonce:
                raise CommandError(
                    f"Invalid nonce sequence: expected {expected_nonce}, got {response.nonce}"
                )
            
            # Verify response code matches command
            if not self._is_valid_response_code(command.cmd, response.cmd):
                raise CommandError(
                    f"Invalid response code: {hex(response.cmd)} for command {hex(command.cmd)}"
                )
            
            return True
            
        except Exception as e:
            logger.error("response_validation_failed", error=str(e))
            raise CommandError(f"Response validation failed: {e}")
    
    def _is_valid_response_code(self, command_code: int, response_code: int) -> bool:
        """Check if response code is valid for given command code"""
        valid_responses = {
            CommandCode.HELLO.value: [CommandCode.HELLO_ACK.value],
            CommandCode.DUMP.value: [CommandCode.DUMP_FAILED.value, CommandCode.DUMP_OK.value],
            CommandCode.STOP_CMD.value: [CommandCode.STOP_OK.value]
        }
        
        return response_code in valid_responses.get(command_code, [])
    
    def is_dump_successful(self, response: Frame) -> bool:
        """
        Check if DUMP command was successful
        
        Args:
            response (Frame): Response frame from server
            
        Returns:
            bool: True if DUMP was successful
        """
        return response.cmd == CommandCode.DUMP_OK.value
    
    def reset_nonce(self):
        """Reset nonce counter to 0"""
        self._current_nonce = 0
