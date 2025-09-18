"""
Frame encoding and decoding for the MiniTel-Lite protocol
"""

import struct
import base64
import hashlib
from typing import Tuple, Optional

from ..utils.constants import (
    FRAME_LENGTH_SIZE,
    CMD_SIZE,
    NONCE_SIZE,
    HASH_SIZE,
    MAX_PAYLOAD_SIZE
)
from ..utils.logging import get_logger

logger = get_logger(__name__)

class FrameError(Exception):
    """Base exception for frame-related errors"""
    pass

class InvalidFrameError(FrameError):
    """Raised when frame validation fails"""
    pass

class Frame:
    """
    Represents a MiniTel-Lite protocol frame
    
    Frame Format:
    Wire Format:
        LEN (2 bytes, big-endian) | DATA_B64 (LEN bytes, Base64 encoded)
    
    Binary Frame (after Base64 decoding):
        CMD (1 byte) | NONCE (4 bytes, big-endian) | PAYLOAD (0-65535 bytes) | HASH (32 bytes SHA-256)
    """
    
    def __init__(self, cmd: int, nonce: int, payload: bytes = b""):
        """
        Initialize a new frame
        
        Args:
            cmd (int): Command code
            nonce (int): Sequence number
            payload (bytes, optional): Command payload
        """
        self.cmd = cmd
        self.nonce = nonce
        self.payload = payload
        self._validate_components()
    
    def _validate_components(self):
        """Validate frame components"""
        if not isinstance(self.cmd, int) or not 0 <= self.cmd <= 255:
            raise InvalidFrameError(f"Invalid command code: {self.cmd}")
        
        if not isinstance(self.nonce, int) or not 0 <= self.nonce <= 0xFFFFFFFF:
            raise InvalidFrameError(f"Invalid nonce: {self.nonce}")
        
        if len(self.payload) > MAX_PAYLOAD_SIZE:
            raise InvalidFrameError(f"Payload too large: {len(self.payload)} bytes")
    
    @staticmethod
    def _calculate_hash(data: bytes) -> bytes:
        """Calculate SHA-256 hash of frame data"""
        return hashlib.sha256(data).digest()
    
    def encode(self) -> bytes:
        """
        Encode frame into wire format
        
        Returns:
            bytes: Encoded frame ready for transmission
        """
        try:
            # Convert components to bytes
            cmd_bytes = self.cmd.to_bytes(CMD_SIZE, "big")
            nonce_bytes = self.nonce.to_bytes(NONCE_SIZE, "big")
            
            # Create frame data for hashing
            frame_data = cmd_bytes + nonce_bytes + self.payload
            
            # Calculate hash
            hash_value = self._calculate_hash(frame_data)
            
            # Combine all components
            binary_frame = frame_data + hash_value
            
            # Base64 encode
            base64_data = base64.b64encode(binary_frame)
            
            # Add length prefix
            length = len(base64_data)
            length_prefix = length.to_bytes(FRAME_LENGTH_SIZE, "big")
            
            return length_prefix + base64_data
            
        except Exception as e:
            logger.error("frame_encoding_failed", error=str(e))
            raise FrameError(f"Failed to encode frame: {e}")
    
    @classmethod
    def decode(cls, data: bytes) -> Tuple["Frame", bytes]:
        """
        Decode wire format data into a frame
        
        Args:
            data (bytes): Raw data to decode
            
        Returns:
            Tuple[Frame, bytes]: Decoded frame and remaining data
            
        Raises:
            FrameError: If decoding fails
            InvalidFrameError: If frame validation fails
        """
        try:
            # Need at least length field
            if len(data) < FRAME_LENGTH_SIZE:
                return None, data
            
            # Extract frame length
            length = int.from_bytes(data[:FRAME_LENGTH_SIZE], "big")
            
            # Check if we have complete frame
            total_length = FRAME_LENGTH_SIZE + length
            if len(data) < total_length:
                return None, data
            
            # Extract and decode Base64 data
            base64_data = data[FRAME_LENGTH_SIZE:total_length]
            binary_frame = base64.b64decode(base64_data)
            
            # Extract components
            cmd = binary_frame[0]
            nonce = int.from_bytes(binary_frame[1:5], "big")
            
            # Extract hash
            received_hash = binary_frame[-HASH_SIZE:]
            frame_data = binary_frame[:-HASH_SIZE]
            
            # Verify hash
            calculated_hash = cls._calculate_hash(frame_data)
            if calculated_hash != received_hash:
                raise InvalidFrameError("Hash verification failed")
            
            # Extract payload
            payload = frame_data[CMD_SIZE + NONCE_SIZE:]
            
            # Create frame
            frame = cls(cmd, nonce, payload)
            
            # Return frame and remaining data
            return frame, data[total_length:]
            
        except Exception as e:
            logger.error("frame_decoding_failed", error=str(e))
            raise FrameError(f"Failed to decode frame: {e}")
