# MiniTel-Lite Client Components

## Connection Manager

### Purpose
Manages TCP connection to the server, handling network I/O and connection lifecycle.

### Key Features
- TCP socket management
- Connection state tracking
- Timeout handling
- Error recovery
- Frame transmission

### Implementation
```python
class ConnectionManager:
    def __init__(self, host: str, port: int):
        self.host = host
        self.port = port
        self.socket = None
        self._connected = False

    def connect(self) -> bool:
        """Establish TCP connection"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            self._connected = True
            return True
        except Exception:
            self._connected = False
            return False

    def send_frame(self, frame: Frame) -> bool:
        """Send frame to server"""
        if not self._connected:
            return False
        try:
            self.socket.sendall(frame.encode())
            return True
        except Exception:
            self._connected = False
            return False

    def receive_frame(self) -> Optional[Frame]:
        """Receive frame from server"""
        if not self._connected:
            return None
        try:
            # Read length prefix
            length_bytes = self.socket.recv(2)
            if not length_bytes:
                return None
            
            # Get frame length
            length = int.from_bytes(length_bytes, 'big')
            
            # Read frame data
            data = self.socket.recv(length)
            if not data:
                return None
                
            # Decode frame
            return Frame.decode(data)
            
        except Exception:
            self._connected = False
            return None
```

## Session Manager

### Purpose
Manages protocol session state and command sequence execution.

### Key Features
- State management
- Command sequencing
- Error recovery
- Recording coordination
- Event notification

### Implementation
```python
class Session:
    def __init__(
        self,
        connection: ConnectionManager,
        on_state_change: Optional[Callable] = None,
        recorder = None
    ):
        self.connection = connection
        self.command_handler = CommandHandler()
        self.state = SessionState.DISCONNECTED
        self.on_state_change = on_state_change
        self.recorder = recorder
        self._retry_count = 0

    def connect(self) -> bool:
        """Establish connection and perform handshake"""
        try:
            self._set_state(SessionState.CONNECTING)
            
            if not self.connection.connect():
                return False
                
            self._set_state(SessionState.CONNECTED)
            return self._send_hello()
            
        except Exception:
            self._set_state(SessionState.ERROR)
            return False

    def execute_dump_sequence(self) -> bool:
        """Execute double DUMP command sequence"""
        try:
            self._set_state(SessionState.DUMP_IN_PROGRESS)
            
            # First DUMP
            first_dump = self.command_handler.create_dump()
            self.connection.send_frame(first_dump)
            response = self.connection.receive_frame()
            
            if not response:
                raise SessionError("No response")
                
            self.command_handler.validate_response(first_dump, response)
            
            if self.recorder:
                self.recorder.record_interaction(first_dump, response)
            
            # Second DUMP
            second_dump = self.command_handler.create_dump()
            self.connection.send_frame(second_dump)
            response = self.connection.receive_frame()
            
            if not response:
                raise SessionError("No response")
                
            self.command_handler.validate_response(second_dump, response)
            
            if self.recorder:
                self.recorder.record_interaction(second_dump, response)
            
            return self.command_handler.is_dump_successful(response)
            
        except Exception:
            self._set_state(SessionState.ERROR)
            return False
```

## Command Handler

### Purpose
Creates and validates protocol commands, managing nonce sequence.

### Key Features
- Command creation
- Response validation
- Nonce management
- Error detection
- State tracking

### Implementation
```python
class CommandHandler:
    def __init__(self):
        self._nonce = 0

    def create_hello(self) -> Frame:
        """Create HELLO command frame"""
        return Frame(
            cmd=Command.HELLO,
            nonce=self._nonce,
            payload=b''
        )

    def create_dump(self) -> Frame:
        """Create DUMP command frame"""
        return Frame(
            cmd=Command.DUMP,
            nonce=self._nonce,
            payload=b''
        )

    def validate_response(self, request: Frame, response: Frame):
        """Validate response frame"""
        # Check nonce sequence
        if response.nonce != request.nonce + 1:
            raise CommandError("Invalid nonce")
            
        # Update nonce
        self._nonce = response.nonce + 1
        
        # Check command pairing
        if not self._is_valid_response(request.cmd, response.cmd):
            raise CommandError("Invalid response")

    def is_dump_successful(self, response: Frame) -> bool:
        """Check if DUMP was successful"""
        return response.cmd == Command.DUMP_OK
```

## Error Handling

### Recovery Strategy
1. Detect error condition
2. Log error details
3. Update state
4. Notify user
5. Attempt recovery

### Retry Logic
```python
def retry_with_backoff(self, operation: Callable[[], bool]) -> bool:
    """Execute operation with exponential backoff"""
    while self._retry_count < MAX_RETRIES:
        try:
            if operation():
                self._retry_count = 0
                return True
                
        except Exception as e:
            delay = min(
                RETRY_DELAY_BASE * (2 ** self._retry_count),
                MAX_RETRY_DELAY
            )
            
            time.sleep(delay)
            self._retry_count += 1
            
            if isinstance(e, ConnectionError):
                self.connect()
    
    self._retry_count = 0
    return False
```

## State Management

### State Transitions
```
DISCONNECTED
    ↓
CONNECTING
    ↓
CONNECTED
    ↓
HELLO_SENT
    ↓
DUMP_IN_PROGRESS
    ↓
[SUCCESS/ERROR]
```

### State Handling
```python
def _set_state(self, state: SessionState):
    """Update session state"""
    self.state = state
    if self.on_state_change:
        self.on_state_change(state)
```

## Testing Strategy

### Unit Tests
- Connection management
- Session state
- Command handling
- Error recovery
- Frame processing

### Integration Tests
- Full command sequence
- Error conditions
- State transitions
- Timeout handling
- Recovery procedures
