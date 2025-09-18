#!/usr/bin/env python3
"""
MiniTel-Lite session replay entry point
"""

import sys
import os
import argparse

from ..utils.logging import setup_logging
from ..interface.replay import ReplayTUI
from ..utils.constants import RECORDING_DIR

def parse_args():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(
        description="MiniTel-Lite Session Replay Tool"
    )
    
    parser.add_argument(
        "--recording",
        required=True,
        help="Recording file to replay (e.g., session_20250917_220130.json)"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    
    return parser.parse_args()

def find_recording(filename: str) -> str:
    """
    Find recording file in recordings directory
    
    Args:
        filename (str): Recording filename or path
        
    Returns:
        str: Full path to recording file
        
    Raises:
        FileNotFoundError: If recording file not found
    """
    # Check if full path provided
    if os.path.isfile(filename):
        return filename
    
    # Check in recordings directory
    recording_path = os.path.join(RECORDING_DIR, filename)
    if os.path.isfile(recording_path):
        return recording_path
    
    # Check if filename provided without path
    if not filename.startswith("session_"):
        recording_path = os.path.join(RECORDING_DIR, f"session_{filename}")
        if os.path.isfile(recording_path):
            return recording_path
    
    raise FileNotFoundError(f"Recording file not found: {filename}")

def list_recordings():
    """List available recording files"""
    print("\nAvailable recordings:")
    print("--------------------")
    
    if not os.path.exists(RECORDING_DIR):
        print("No recordings directory found")
        return
    
    recordings = [
        f for f in os.listdir(RECORDING_DIR)
        if f.startswith("session_") and f.endswith(".json")
    ]
    
    if not recordings:
        print("No recordings found")
        return
    
    for recording in sorted(recordings):
        print(f"- {recording}")
    print()

def main():
    """Main entry point"""
    args = parse_args()
    
    # Setup logging
    logger = setup_logging(enable_json=True)
    logger.info("replay_started")
    
    try:
        # Find recording file
        try:
            recording_file = find_recording(args.recording)
        except FileNotFoundError as e:
            print(f"\nError: {e}", file=sys.stderr)
            list_recordings()
            sys.exit(1)
        
        # Create and run replay TUI
        tui = ReplayTUI(recording_file)
        tui.run()
        
    except KeyboardInterrupt:
        logger.info("replay_interrupted")
        sys.exit(1)
        
    except Exception as e:
        logger.error("replay_error", error=str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()
