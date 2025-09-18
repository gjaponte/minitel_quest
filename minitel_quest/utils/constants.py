"""
Constants and configuration values for the MiniTel-Lite client
"""

from enum import Enum, auto

# Server Configuration
DEFAULT_HOST = "35.153.159.192"
DEFAULT_PORT = 7321
CONNECTION_TIMEOUT = 2.0  # seconds

# Protocol Constants
class CommandCode(Enum):
    """Command codes for the MiniTel-Lite protocol"""
    # Client Commands
    HELLO = 0x01
    DUMP = 0x02
    STOP_CMD = 0x04
    
    # Server Responses
    HELLO_ACK = 0x81
    DUMP_FAILED = 0x82
    DUMP_OK = 0x83
    STOP_OK = 0x84

# Frame Format Constants
FRAME_LENGTH_SIZE = 2  # bytes
CMD_SIZE = 1  # byte
NONCE_SIZE = 4  # bytes
HASH_SIZE = 32  # bytes
MAX_PAYLOAD_SIZE = 65535  # bytes

# Session Recording
class RecordingField(Enum):
    """Field names for session recording JSON"""
    TIMESTAMP = "timestamp"
    REQUEST = "request"
    RESPONSE = "response"
    COMMAND = "command"
    NONCE = "nonce"
    PAYLOAD = "payload"
    RAW_DATA = "raw_data"

# TUI Configuration
class TUIKey(Enum):
    """Keybindings for TUI navigation"""
    NEXT = "n"
    PREV = "p"
    QUIT = "q"
    HELP = "h"
    DEBUG = "d"

# Error Messages
ERROR_MESSAGES = {
    "connection_timeout": "Connection timed out after {timeout} seconds",
    "invalid_nonce": "Invalid nonce received: expected {expected}, got {actual}",
    "hash_mismatch": "Hash verification failed for received frame",
    "protocol_violation": "Protocol violation: {details}",
    "connection_lost": "Connection lost: {reason}"
}

# Retry Configuration
MAX_RETRIES = 3
RETRY_DELAY_BASE = 0.1  # seconds
MAX_RETRY_DELAY = 2.0  # seconds

# File Paths
LOG_DIR = "logs"
RECORDING_DIR = "recordings"
