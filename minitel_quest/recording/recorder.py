"""
Session recording functionality for the MiniTel-Lite client
"""

import os
import json
import base64
from datetime import datetime
from typing import Optional, Dict, List

from ..utils.constants import (
    RECORDING_DIR,
    RecordingField
)
from ..utils.logging import get_logger
from ..protocol.frame import Frame

logger = get_logger(__name__)

class RecordingError(Exception):
    """Base exception for recording-related errors"""
    pass

class SessionRecorder:
    """
    Records client-server interactions to JSON files
    """
    
    def __init__(self, session_id: Optional[str] = None):
        """
        Initialize session recorder
        
        Args:
            session_id (Optional[str]): Custom session ID, or None for timestamp-based
        """
        self.session_id = session_id or self._generate_session_id()
        self.interactions: List[Dict] = []
        self._ensure_recording_dir()
    
    @staticmethod
    def _generate_session_id() -> str:
        """Generate timestamp-based session ID"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    @staticmethod
    def _ensure_recording_dir():
        """Ensure recording directory exists"""
        if not os.path.exists(RECORDING_DIR):
            os.makedirs(RECORDING_DIR)
    
    def _get_filename(self) -> str:
        """Get recording filename"""
        return os.path.join(RECORDING_DIR, f"session_{self.session_id}.json")
    
    def record_interaction(self, request: Frame, response: Optional[Frame]):
        """
        Record a client-server interaction
        
        Args:
            request (Frame): Request frame
            response (Optional[Frame]): Response frame, if any
        """
        try:
            interaction = {
                RecordingField.TIMESTAMP.value: datetime.utcnow().isoformat(),
                RecordingField.REQUEST.value: {
                    RecordingField.COMMAND.value: hex(request.cmd),
                    RecordingField.NONCE.value: request.nonce,
                    RecordingField.PAYLOAD.value: base64.b64encode(request.payload).decode('utf-8'),
                    RecordingField.RAW_DATA.value: base64.b64encode(request.encode()).decode('utf-8')
                }
            }
            
            if response:
                interaction[RecordingField.RESPONSE.value] = {
                    RecordingField.COMMAND.value: hex(response.cmd),
                    RecordingField.NONCE.value: response.nonce,
                    RecordingField.PAYLOAD.value: base64.b64encode(response.payload).decode('utf-8'),
                    RecordingField.RAW_DATA.value: base64.b64encode(response.encode()).decode('utf-8')
                }
            
            self.interactions.append(interaction)
            
            logger.debug(
                "interaction_recorded",
                session_id=self.session_id,
                request_cmd=hex(request.cmd),
                response_cmd=hex(response.cmd) if response else None
            )
            
        except Exception as e:
            logger.error(
                "record_interaction_failed",
                session_id=self.session_id,
                error=str(e)
            )
            raise RecordingError(f"Failed to record interaction: {e}")
    
    def save(self):
        """
        Save recorded session to file
        
        Raises:
            RecordingError: If save fails
        """
        try:
            filename = self._get_filename()
            
            recording_data = {
                "session_id": self.session_id,
                "timestamp": datetime.utcnow().isoformat(),
                "interactions": self.interactions
            }
            
            with open(filename, 'w') as f:
                json.dump(recording_data, f, indent=2)
            
            logger.info(
                "session_recording_saved",
                session_id=self.session_id,
                filename=filename,
                interaction_count=len(self.interactions)
            )
            
        except Exception as e:
            logger.error(
                "save_recording_failed",
                session_id=self.session_id,
                error=str(e)
            )
            raise RecordingError(f"Failed to save recording: {e}")
    
    @classmethod
    def load(cls, filename: str) -> Dict:
        """
        Load recorded session from file
        
        Args:
            filename (str): Path to recording file
            
        Returns:
            Dict: Loaded recording data
            
        Raises:
            RecordingError: If load fails
        """
        try:
            with open(filename, 'r') as f:
                data = json.load(f)
            
            logger.info(
                "session_recording_loaded",
                filename=filename,
                session_id=data.get("session_id"),
                interaction_count=len(data.get("interactions", []))
            )
            
            return data
            
        except Exception as e:
            logger.error(
                "load_recording_failed",
                filename=filename,
                error=str(e)
            )
            raise RecordingError(f"Failed to load recording: {e}")
    
    def clear(self):
        """Clear recorded interactions"""
        self.interactions = []
