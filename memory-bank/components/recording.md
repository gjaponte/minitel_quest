# MiniTel-Lite Recording Components

## Session Recorder

### Purpose
Records and replays protocol interactions for analysis and debugging.

### Key Features
- JSON-based storage
- Timestamped entries
- Frame data capture
- Session management
- Replay support

### Implementation

#### Main Class
```python
class SessionRecorder:
    """Records protocol interactions"""
    
    def __init__(self):
        self.session_id = self._generate_session_id()
        self.interactions = []
        self._recording = True
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"session_{timestamp}"
```

#### Recording Interface
```python
def record_interaction(
    self,
    request: Frame,
    response: Frame
) -> None:
    """Record protocol interaction"""
    if not self._recording:
        return
        
    interaction = {
        "timestamp": datetime.now().isoformat(),
        "request": {
            "command": request.cmd,
            "nonce": request.nonce,
            "payload": base64.b64encode(request.payload).decode('utf-8')
        },
        "response": {
            "command": response.cmd,
            "nonce": response.nonce,
            "payload": base64.b64encode(response.payload).decode('utf-8')
        }
    }
    
    self.interactions.append(interaction)
```

#### File Operations
```python
def save(self) -> None:
    """Save recording to file"""
    recording = {
        "session_id": self.session_id,
        "timestamp": datetime.now().isoformat(),
        "interactions": self.interactions
    }
    
    filename = f"recordings/{self.session_id}.json"
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    with open(filename, 'w') as f:
        json.dump(recording, f, indent=2)

def load(self, path: str) -> None:
    """Load recording from file"""
    with open(path, 'r') as f:
        recording = json.load(f)
        
    self.session_id = recording["session_id"]
    self.interactions = recording["interactions"]
    self._recording = False
```

## Recording Format

### Session File
```json
{
  "session_id": "session_20250917_231635",
  "timestamp": "2025-09-17T23:16:35.121312Z",
  "interactions": [
    {
      "timestamp": "2025-09-17T23:16:35.317148Z",
      "request": {
        "command": 1,
        "nonce": 0,
        "payload": ""
      },
      "response": {
        "command": 129,
        "nonce": 1,
        "payload": ""
      }
    },
    {
      "timestamp": "2025-09-17T23:16:35.514031Z",
      "request": {
        "command": 2,
        "nonce": 2,
        "payload": ""
      },
      "response": {
        "command": 130,
        "nonce": 3,
        "payload": ""
      }
    }
  ]
}
```

## Replay Support

### Interaction Access
```python
def get_interaction(self, index: int) -> Optional[dict]:
    """Get interaction at index"""
    if 0 <= index < len(self.interactions):
        return self.interactions[index]
    return None

def interaction_count(self) -> int:
    """Get total interactions"""
    return len(self.interactions)
```

### Frame Recreation
```python
def _recreate_frame(self, data: dict) -> Frame:
    """Recreate frame from recorded data"""
    return Frame(
        cmd=data["command"],
        nonce=data["nonce"],
        payload=base64.b64decode(data["payload"])
    )

def get_frames(self, index: int) -> Tuple[Optional[Frame], Optional[Frame]]:
    """Get request/response frames for interaction"""
    interaction = self.get_interaction(index)
    if not interaction:
        return None, None
        
    request = self._recreate_frame(interaction["request"])
    response = self._recreate_frame(interaction["response"])
    
    return request, response
```

## Directory Management

### Structure
```
recordings/
├── session_20250917_231635.json
├── session_20250917_232110.json
└── session_20250917_232344.json
```

### File Management
```python
def list_recordings(directory: str) -> List[str]:
    """List available recordings"""
    pattern = os.path.join(directory, "session_*.json")
    return glob.glob(pattern)

def clean_old_recordings(
    directory: str,
    max_age_days: int = 7
) -> None:
    """Remove old recording files"""
    now = datetime.now()
    for path in list_recordings(directory):
        mtime = datetime.fromtimestamp(os.path.getmtime(path))
        age = (now - mtime).days
        
        if age > max_age_days:
            os.remove(path)
```

## Integration Points

### Session Integration
```python
class Session:
    def __init__(
        self,
        connection: ConnectionManager,
        recorder: Optional[SessionRecorder] = None
    ):
        self.recorder = recorder
        
    def execute_dump_sequence(self) -> bool:
        # Record first DUMP
        if self.recorder:
            self.recorder.record_interaction(first_dump, response)
            
        # Record second DUMP
        if self.recorder:
            self.recorder.record_interaction(second_dump, response)
```

### Replay Interface
```python
class ReplayTUI:
    def __init__(self, recording_path: str):
        self.recorder = SessionRecorder()
        self.recorder.load(recording_path)
        
    def _show_interaction(self, index: int):
        interaction = self.recorder.get_interaction(index)
        if interaction:
            self.details.update(interaction)
```

## Testing Strategy

### Unit Tests
- Recording creation
- File operations
- Frame recreation
- Directory management
- Error handling

### Integration Tests
- Session recording
- File persistence
- Replay functionality
- UI integration
- Data integrity

### Test Cases
```python
def test_record_interaction():
    recorder = SessionRecorder()
    request = Frame(cmd=Command.HELLO, nonce=0, payload=b'')
    response = Frame(cmd=Command.HELLO_ACK, nonce=1, payload=b'')
    
    recorder.record_interaction(request, response)
    assert len(recorder.interactions) == 1
    
    interaction = recorder.interactions[0]
    assert interaction["request"]["command"] == Command.HELLO
    assert interaction["response"]["command"] == Command.HELLO_ACK
