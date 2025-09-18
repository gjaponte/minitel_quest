# MiniTel-Lite Override Code Retrieval System

## Mission Brief

November 26, 1983. 15:42 GMT. NORAD's central computer systems have been compromised by an unknown artificial intelligence calling itself "JOSHUA." The AI has initiated a global nuclear war simulation that it believes to be real. All conventional override protocols have failed.

This client application connects to the MiniTel-Lite server to retrieve emergency override codes before JOSHUA launches a real nuclear strike.

## Features

- MiniTel-Lite protocol v3.0 implementation
- Interactive Terminal User Interface (TUI)
- Session recording and replay functionality
- Comprehensive error handling and retry logic
- Structured logging with JSON support
- Automated test suite

## Architecture

### Core Components

1. Protocol Layer (`src/protocol/`)
   - Frame encoding/decoding
   - Command handling
   - Hash verification
   - Nonce sequence tracking

2. Client Layer (`src/client/`)
   - TCP connection management
   - Session state handling
   - Automatic retry with exponential backoff
   - Error recovery

3. Interface Layer (`src/interface/`)
   - Interactive TUI mode
   - Session replay mode
   - Real-time status updates
   - Command history

4. Recording Layer (`src/recording/`)
   - JSON-based session recording
   - Interaction playback
   - Timestamped entries
   - Raw data preservation

### Design Decisions

1. **Clean Architecture**
   - Separation of concerns between layers
   - Dependency injection for testing
   - Interface-based design
   - Modular components

2. **Error Handling**
   - Comprehensive exception hierarchy
   - Automatic retry mechanism
   - Graceful degradation
   - Detailed error logging

3. **Security**
   - Protocol-level hash verification
   - No hardcoded secrets
   - Secure session management
   - Input validation

4. **User Experience**
   - Real-time status updates
   - Interactive command history
   - Detailed help system
   - Session replay capabilities

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/yourusername/minitel-quest.git
   cd minitel-quest
   ```

2. Create and activate virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   # or
   .venv\Scripts\activate  # Windows
   ```

3. Install dependencies:
   ```bash
   pip install -e .
   ```

## Usage

### Interactive Mode

Run the client in interactive mode:
```bash
minitel-client --host 35.153.159.192 --port 7321 --record
```

Options:
- `--host`: Server hostname or IP (default: 35.153.159.192)
- `--port`: Server port (default: 7321)
- `--record`: Enable session recording
- `--debug`: Enable debug logging

### Replay Mode

Replay a recorded session:
```bash
minitel-replay --recording session_20250917_220130.json
```

Options:
- `--recording`: Recording file to replay
- `--debug`: Enable debug logging

### Keybindings

Interactive Mode:
- `Q`: Quit application
- `H`: Show help
- `D`: Toggle debug mode

Replay Mode:
- `N`: Next interaction
- `P`: Previous interaction
- `Q`: Quit replay
- `H`: Show help

## Testing

Run the test suite:
```bash
pytest tests/
```

Test coverage report:
```bash
pytest --cov=src tests/
```

### Test Categories

1. Unit Tests
   - Protocol implementation
   - Client components
   - Interface widgets
   - Recording functionality

2. Integration Tests
   - Complete workflow
   - Error scenarios
   - Concurrent connections
   - Session recording/replay

## Error Handling

The application handles various error scenarios:

1. Connection Issues
   - Server timeouts
   - Connection drops
   - Network errors

2. Protocol Errors
   - Invalid frames
   - Hash mismatches
   - Nonce sequence errors

3. System Errors
   - File I/O errors
   - Permission issues
   - Resource limitations

## Logging

Logs are stored in the `logs` directory with the following format:
```
logs/minitel_YYYYMMDD_HHMMSS.log
```

Session recordings are stored in the `recordings` directory:
```
recordings/session_YYYYMMDD_HHMMSS.json
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run the test suite
5. Submit a pull request

## License

Proprietary - All rights reserved.

## Security Notice

This software is part of a critical security system. Any vulnerabilities should be reported immediately through appropriate channels.
