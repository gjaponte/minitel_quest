"""
TCP connection management for the MiniTel-Lite client
"""

import socket
import select
from typing import Optional, Tuple

from ..utils.constants import (
    DEFAULT_HOST,
    DEFAULT_PORT,
    CONNECTION_TIMEOUT,
    ERROR_MESSAGES
)
from ..utils.logging import get_logger
from ..protocol.frame import Frame, FrameError

logger = get_logger(__name__)

class ConnectionError(Exception):
    """Base exception for connection-related errors"""
    pass

class ConnectionTimeoutError(ConnectionError):
    """Raised when connection times out"""
    pass

class ConnectionManager:
    """
    Manages TCP connection to MiniTel-Lite server
    """
    
    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT):
        """
        Initialize connection manager
        
        Args:
            host (str): Server hostname or IP
            port (int): Server port
        """
        self.host = host
        self.port = port
        self.socket = None
        self.connected = False
        self._receive_buffer = b""
    
    def connect(self) -> bool:
        """
        Establish connection to server
        
        Returns:
            bool: True if connection successful
            
        Raises:
            ConnectionError: If connection fails
        """
        try:
            # Create socket
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(CONNECTION_TIMEOUT)
            
            # Connect to server
            self.socket.connect((self.host, self.port))
            self.connected = True
            
            logger.info(
                "connection_established",
                host=self.host,
                port=self.port
            )
            
            return True
            
        except socket.timeout:
            logger.error(
                "connection_timeout",
                host=self.host,
                port=self.port,
                timeout=CONNECTION_TIMEOUT
            )
            raise ConnectionTimeoutError(
                ERROR_MESSAGES["connection_timeout"].format(
                    timeout=CONNECTION_TIMEOUT
                )
            )
            
        except Exception as e:
            logger.error(
                "connection_failed",
                host=self.host,
                port=self.port,
                error=str(e)
            )
            raise ConnectionError(f"Failed to connect: {e}")
    
    def disconnect(self):
        """Close connection to server"""
        if self.socket:
            try:
                self.socket.close()
            except Exception as e:
                logger.warning("socket_close_failed", error=str(e))
            finally:
                self.socket = None
                self.connected = False
                self._receive_buffer = b""
    
    def send_frame(self, frame: Frame):
        """
        Send frame to server
        
        Args:
            frame (Frame): Frame to send
            
        Raises:
            ConnectionError: If send fails
        """
        if not self.connected:
            raise ConnectionError("Not connected to server")
        
        try:
            # Encode frame
            data = frame.encode()
            
            # Send data
            self.socket.sendall(data)
            
            logger.debug(
                "frame_sent",
                cmd=hex(frame.cmd),
                nonce=frame.nonce,
                size=len(data)
            )
            
        except socket.timeout:
            self._handle_timeout()
            
        except Exception as e:
            self._handle_error(f"Failed to send frame: {e}")
    
    def receive_frame(self) -> Optional[Frame]:
        """
        Receive frame from server
        
        Returns:
            Optional[Frame]: Received frame or None if no complete frame available
            
        Raises:
            ConnectionError: If receive fails
        """
        if not self.connected:
            raise ConnectionError("Not connected to server")
        
        try:
            # Wait for data
            ready = select.select([self.socket], [], [], CONNECTION_TIMEOUT)
            if not ready[0]:
                self._handle_timeout()
                return None
            
            # Receive data
            data = self.socket.recv(4096)
            if not data:
                self._handle_error("Connection closed by server")
                return None
            
            # Add to buffer
            self._receive_buffer += data
            
            # Try to decode frame
            frame, remaining = Frame.decode(self._receive_buffer)
            if frame:
                self._receive_buffer = remaining
                logger.debug(
                    "frame_received",
                    cmd=hex(frame.cmd),
                    nonce=frame.nonce
                )
            
            return frame
            
        except socket.timeout:
            self._handle_timeout()
            
        except Exception as e:
            self._handle_error(f"Failed to receive frame: {e}")
    
    def _handle_timeout(self):
        """Handle connection timeout"""
        logger.error("connection_timeout")
        self.disconnect()
        raise ConnectionTimeoutError(
            ERROR_MESSAGES["connection_timeout"].format(
                timeout=CONNECTION_TIMEOUT
            )
        )
    
    def _handle_error(self, message: str):
        """Handle connection error"""
        logger.error("connection_error", error=message)
        self.disconnect()
        raise ConnectionError(message)
