# MiniTel-Lite System Architecture

## High-Level Architecture

```
┌─────────────────┐     ┌──────────────┐     ┌──────────────┐
│  User Interface │────▶│    Session   │────▶│  Connection  │
│      (TUI)      │◀────│   Manager    │◀────│   Manager    │
└─────────────────┘     └──────────────┘     └──────────────┘
        │                      │                     │
        │                      │                     │
        ▼                      ▼                     ▼
┌─────────────────┐     ┌──────────────┐     ┌──────────────┐
│     Replay      │     │   Protocol    │     │    Frame     │
│    Interface    │     │   Handler     │     │   Encoder    │
└─────────────────┘     └──────────────┘     └──────────────┘
        │                      │                     │
        │                      │                     │
        ▼                      ▼                     ▼
┌─────────────────┐     ┌──────────────┐     ┌──────────────┐
│    Recording    │     │    Logger     │     │   Command    │
│    Manager      │     │              │     │   Handler     │
└─────────────────┘     └──────────────┘     └──────────────┘
```

## Component Responsibilities

### User Interface Layer

#### Interactive TUI
- Displays connection status
- Shows command history
- Presents system messages
- Handles user input
- Updates state display

#### Replay Interface
- Loads session recordings
- Displays interaction details
- Provides navigation controls
- Shows step progress
- Handles playback control

### Session Management Layer

#### Session Manager
- Manages connection lifecycle
- Handles command sequence
- Maintains session state
- Coordinates recording
- Manages error recovery

#### Protocol Handler
- Implements protocol logic
- Validates command sequence
- Tracks nonce values
- Handles protocol errors
- Manages state transitions

### Connection Layer

#### Connection Manager
- Manages TCP connection
- Handles network I/O
- Implements retry logic
- Manages timeouts
- Reports connection status

#### Frame Encoder
- Encodes command frames
- Decodes responses
- Validates checksums
- Handles binary data
- Manages Base64 encoding

### Support Components

#### Command Handler
- Creates protocol commands
- Validates responses
- Manages nonce sequence
- Handles command errors
- Tracks command state

#### Recording Manager
- Records interactions
- Manages session files
- Handles timestamps
- Stores frame data
- Provides replay data

#### Logger
- Manages log files
- Records events
- Handles error logs
- Provides debugging info
- Maintains log format

## Data Flow

### Command Sequence
1. User initiates action
2. TUI sends to Session
3. Session creates Command
4. Command encoded to Frame
5. Frame sent via Connection
6. Response decoded
7. Result displayed in TUI

### Recording Flow
1. Interaction captured
2. Frame data recorded
3. Timestamp added
4. Session ID tracked
5. Data serialized
6. File saved

### Replay Flow
1. Recording loaded
2. Data parsed
3. Steps extracted
4. Interface updated
5. Navigation handled

## State Management

### Session States
- DISCONNECTED
- CONNECTING
- CONNECTED
- HELLO_SENT
- DUMP_IN_PROGRESS
- ERROR

### Connection States
- CLOSED
- CONNECTING
- CONNECTED
- ERROR

### Command States
- PENDING
- SENT
- ACKNOWLEDGED
- FAILED

## Error Handling

### Network Errors
- Connection failures
- Timeouts
- Protocol violations
- State mismatches

### Recovery Mechanisms
- Automatic retry
- Exponential backoff
- State recovery
- User notification

### Error Reporting
- Log entries
- User messages
- Status updates
- Debug information

## Performance Considerations

### Network Optimization
- Efficient encoding
- Minimal overhead
- Quick recovery
- Smart retries

### Memory Management
- Minimal state
- Clean cleanup
- Resource release
- Efficient buffers

### UI Responsiveness
- Async updates
- Quick feedback
- Smooth display
- Efficient rendering

## Security Measures

### Protocol Security
- Frame validation
- Nonce tracking
- Hash verification
- Error isolation

### Data Security
- Safe encoding
- Clean errors
- Secure logging
- Safe storage

## Testing Strategy

### Component Tests
- Unit level
- Integration
- Protocol
- Interface

### Test Coverage
- Happy path
- Error cases
- Edge cases
- Performance

### Validation
- Protocol compliance
- Error handling
- State management
- User interaction
