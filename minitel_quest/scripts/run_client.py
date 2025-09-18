#!/usr/bin/env python3
"""
MiniTel-Lite client entry point
"""

import sys
import argparse
from typing import Optional

from ..utils.logging import setup_logging
from ..client.session import Session
from ..client.connection import ConnectionManager
from ..interface.interactive import InteractiveTUI
from ..recording.recorder import SessionRecorder
from ..utils.constants import DEFAULT_HOST, DEFAULT_PORT

def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="MiniTel-Lite Override Code Retrieval Client"
    )
    
    parser.add_argument(
        "--host",
        default=DEFAULT_HOST,
        help=f"Server hostname or IP (default: {DEFAULT_HOST})"
    )
    
    parser.add_argument(
        "--port",
        type=int,
        default=DEFAULT_PORT,
        help=f"Server port (default: {DEFAULT_PORT})"
    )
    
    parser.add_argument(
        "--record",
        action="store_true",
        help="Enable session recording"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    
    return parser.parse_args()

def main():
    """Main entry point"""
    args = parse_args()
    
    # Setup logging
    logger = setup_logging(enable_json=True)
    logger.info("client_started", host=args.host, port=args.port)
    
    # Initialize components
    recorder: Optional[SessionRecorder] = None
    if args.record:
        recorder = SessionRecorder()
        logger.info("recording_enabled", session_id=recorder.session_id)
    
    # Initialize components
    connection = ConnectionManager(args.host, args.port)
    session = Session(connection, recorder=recorder)  # Create session without state handler
    
    def cleanup():
        """Clean up resources"""
        try:
            # Disconnect session
            session.disconnect()
            
            # Save recording if enabled
            if recorder:
                recorder.save()
                logger.info("recording_saved", session_id=recorder.session_id)
            
        except Exception as e:
            logger.error("cleanup_failed", error=str(e))
    
    # Create and run TUI
    try:
        tui = InteractiveTUI(session=session, on_exit=cleanup)
        session.on_state_change = tui._handle_state_change  # Set state handler after TUI creation
        tui.run()
        
    except KeyboardInterrupt:
        logger.info("client_interrupted")
        cleanup()
        sys.exit(1)
        
    except Exception as e:
        logger.error("client_error", error=str(e))
        cleanup()
        sys.exit(1)

if __name__ == "__main__":
    main()
