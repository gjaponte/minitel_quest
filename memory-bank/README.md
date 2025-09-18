# MiniTel-Lite Project Memory Bank

This memory bank contains comprehensive documentation of the MiniTel-Lite project, including its architecture, components, protocol implementation, and testing strategy.

## Project Overview

MiniTel-Lite is a TCP client implementation designed to interact with a protocol server that simulates a critical override system. The project implements:

- Custom TCP protocol with frame encoding/decoding
- Session management with retry logic
- Interactive TUI interface
- Session recording and replay functionality
- Comprehensive error handling

## Directory Structure

```
memory-bank/
├── README.md
├── architecture/     # System design and component interactions
├── components/      # Individual component documentation
├── protocol/        # Protocol specification and implementation
└── testing/         # Testing strategy and results
```

## Key Features

### Protocol Implementation
- Frame encoding/decoding with SHA-256 validation
- Command sequence handling (HELLO, DUMP)
- Nonce tracking and validation
- Error handling and recovery

### Client Architecture
- Clean separation of concerns
- Modular component design
- Robust error handling
- Retry logic with exponential backoff

### User Interface
- Interactive TUI
- Real-time status updates
- Command history
- System message display

### Session Recording
- JSON-based interaction recording
- Timestamped entries
- Replay functionality
- TUI-based replay viewer

## Technical Stack

- Language: Python 3
- Network: TCP/IP
- UI: urwid (TUI library)
- Logging: structlog
- Testing: pytest

## Design Decisions

### Protocol Handling
- Binary frame format for efficient transmission
- Base64 encoding for safe transport
- SHA-256 hashing for integrity
- Nonce tracking for sequence validation

### Error Management
- Comprehensive error types
- Automatic retry with backoff
- Detailed logging
- User-friendly error messages

### User Experience
- Clear status display
- Progress tracking
- Command history
- Help documentation

### Testing Strategy
- Unit tests for components
- Integration tests for workflows
- Protocol validation tests
- Interface testing

## Implementation Notes

### Security Considerations
- Protocol integrity validation
- Secure error handling
- No hardcoded secrets
- Safe data handling

### Performance
- Efficient frame encoding
- Minimal memory usage
- Quick UI response
- Optimized network usage

### Maintainability
- Clean code structure
- Comprehensive documentation
- Clear naming conventions
- Modular design

## Usage Guidelines

### Development
1. Follow established patterns
2. Maintain error handling
3. Update documentation
4. Add appropriate tests
5. Validate changes

### Testing
1. Run unit tests
2. Perform integration tests
3. Validate protocol handling
4. Test error scenarios
5. Verify UI functionality

### Documentation
1. Update relevant docs
2. Maintain code comments
3. Document changes
4. Update test cases
5. Review documentation
