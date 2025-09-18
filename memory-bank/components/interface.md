# MiniTel-Lite Interface Components

## Interactive TUI

### Purpose
Provides terminal-based user interface for protocol interaction and status display.

### Key Features
- Connection status display
- Command history
- System messages
- State visualization
- Help documentation

### Implementation

#### Main Interface
```python
class InteractiveTUI:
    """Interactive Terminal User Interface"""
    
    palette = [
        ("header", "white", "dark blue"),
        ("footer", "white", "dark red"),
        ("bg", "white", "black"),
        ("success", "dark green", "black"),
        ("error", "dark red", "black"),
        ("warning", "yellow", "black"),
    ]
    
    def __init__(
        self,
        session: Session,
        on_exit: Callable[[], None]
    ):
        self.session = session
        self.on_exit = on_exit
        
        # Create widgets
        self.header = HeaderWidget()
        self.command_log = CommandLogWidget()
        self.message_log = MessageLogWidget()
        
        # Create layout
        self.main_layout = urwid.Pile([
            ("pack", self.header),
            ("weight", 2, self.command_log),
            ("weight", 1, self.message_log)
        ])
        
        # Create frame
        self.frame = urwid.Frame(
            urwid.AttrMap(self.main_layout, "bg"),
            footer=self._create_footer()
        )
```

#### Header Widget
```python
class HeaderWidget(urwid.WidgetWrap):
    """Status header widget"""
    
    def __init__(self):
        self.status_text = urwid.Text("")
        self.connection_text = urwid.Text("")
        
        header = urwid.AttrMap(
            urwid.Columns([
                ("weight", 2, urwid.Text("MiniTel-Lite Terminal")),
                ("weight", 1, self.status_text),
                ("weight", 1, self.connection_text)
            ]),
            "header"
        )
        
        super().__init__(header)
```

#### Command Log
```python
class CommandLogWidget(urwid.WidgetWrap):
    """Command history log widget"""
    
    def __init__(self):
        self.log_items = urwid.SimpleListWalker([])
        self.listbox = urwid.ListBox(self.log_items)
        
        frame = urwid.LineBox(
            self.listbox,
            title="Command History"
        )
        
        super().__init__(frame)
```

#### Message Log
```python
class MessageLogWidget(urwid.WidgetWrap):
    """System message log widget"""
    
    def __init__(self):
        self.log_items = urwid.SimpleListWalker([])
        self.listbox = urwid.ListBox(self.log_items)
        
        frame = urwid.LineBox(
            self.listbox,
            title="System Messages"
        )
        
        super().__init__(frame)
```

## Replay Interface

### Purpose
Provides TUI for reviewing recorded protocol sessions.

### Key Features
- Session loading
- Step navigation
- Interaction details
- Progress tracking
- Playback control

### Implementation

#### Main Interface
```python
class ReplayTUI:
    """Session replay interface"""
    
    palette = [
        ("header", "white", "dark blue"),
        ("footer", "white", "dark red"),
        ("bg", "white", "black")
    ]
    
    def __init__(self, recording_path: str):
        self.recorder = SessionRecorder()
        self.recorder.load(recording_path)
        self.current_step = 0
        
        # Create widgets
        self.header = HeaderWidget()
        self.details = DetailsWidget()
        
        # Create layout
        self.main_layout = urwid.Pile([
            ("pack", self.header),
            ("weight", 1, self.details)
        ])
        
        # Create frame
        self.frame = urwid.Frame(
            urwid.AttrMap(self.main_layout, "bg"),
            footer=self._create_footer()
        )
```

#### Navigation Controls
```python
def _handle_input(self, key):
    """Handle keyboard input"""
    if isinstance(key, str):
        key = key.lower()
        
        if key == 'n':  # Next
            self._next_step()
        elif key == 'p':  # Previous
            self._previous_step()
        elif key == 'q':  # Quit
            raise urwid.ExitMainLoop()
```

## User Interface Features

### State Display
- Current session state
- Connection status
- Command progress
- Error conditions

### Command History
- Command sequence
- Response details
- Timestamps
- Status indicators

### System Messages
- Status updates
- Error reports
- Success notifications
- Help information

### Help System
```python
def _show_help(self):
    """Show help overlay"""
    text = urwid.Text([
        ("header", " MiniTel-Lite Help "), "\n\n",
        "Keybindings:\n",
        "  Q - Quit application\n",
        "  H - Show this help\n",
        "  D - Toggle debug mode\n",
        "\nPress ESC to close"
    ])
    
    overlay = urwid.Overlay(
        urwid.LineBox(text),
        self.frame,
        "center", ("relative", 50),
        "middle", ("relative", 50)
    )
    
    self.loop.widget = overlay
```

## Event Handling

### State Changes
```python
def _handle_state_change(self, state: SessionState):
    """Handle session state changes"""
    self.header.update_status(state)
    
    if state == SessionState.CONNECTED:
        self.header.update_connection(True, self.session.connection.host)
        self.add_message("Connection established", "SUCCESS")
    elif state == SessionState.DISCONNECTED:
        self.header.update_connection(False)
        self.add_message("Disconnected from server", "WARNING")
```

### Command Execution
```python
def _start_connection(self):
    """Start connection and command sequence"""
    try:
        if self.session.connect():
            self.add_message("Starting override code retrieval")
            
            if self.session.execute_dump_sequence():
                self.add_message(
                    f"Override code retrieved: {self.session.override_code}",
                    "SUCCESS"
                )
            else:
                self.add_message("Failed to retrieve code", "ERROR")
    except Exception as e:
        self.add_message(f"Error: {str(e)}", "ERROR")
```

## Testing Strategy

### Unit Tests
- Widget rendering
- Event handling
- State display
- Message logging
- Help system

### Integration Tests
- Full UI workflow
- State transitions
- Error handling
- Recording playback
- User interaction
