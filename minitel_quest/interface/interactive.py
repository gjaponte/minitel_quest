"""
Interactive TUI mode for the MiniTel-Lite client
"""

import urwid
from typing import Optional, Callable

from ..utils.constants import TUIKey
from ..utils.logging import get_logger
from ..client.session import Session, SessionState

logger = get_logger(__name__)

class HeaderWidget(urwid.WidgetWrap):
    """Status header widget"""
    
    def __init__(self):
        self.status_text = urwid.Text("")
        self.connection_text = urwid.Text("")
        
        header = urwid.AttrMap(
            urwid.Columns([
                ("weight", 2, urwid.Text("MiniTel-Lite Terminal", align="left")),
                ("weight", 1, self.status_text),
                ("weight", 1, self.connection_text)
            ]),
            "header"
        )
        
        super().__init__(header)
    
    def update_status(self, state: SessionState):
        """Update session state display"""
        self.status_text.set_text(f"Status: {state.name}")
    
    def update_connection(self, connected: bool, host: Optional[str] = None):
        """Update connection status display"""
        status = f"Connected to {host}" if connected else "Disconnected"
        self.connection_text.set_text(status)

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
    
    def add_command(self, command: str, response: Optional[str] = None):
        """Add command and response to log"""
        text = f"> {command}"
        if response:
            text += f" -> {response}"
        
        self.log_items.append(urwid.Text(text))
        self.listbox.set_focus(len(self.log_items) - 1)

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
    
    def add_message(self, message: str, level: str = "INFO"):
        """Add message to log"""
        text = f"[{level}] {message}"
        self.log_items.append(urwid.Text(text))
        self.listbox.set_focus(len(self.log_items) - 1)

class InteractiveTUI:
    """
    Interactive Terminal User Interface
    """
    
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
        """
        Initialize TUI
        
        Args:
            session (Session): Session instance
            on_exit (Callable): Exit callback
        """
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
        
        # Create main loop
        self.loop = urwid.MainLoop(
            self.frame,
            palette=self.palette,
            unhandled_input=self._handle_input
        )
        
        # Register session callback
        self.session.on_state_change = self._handle_state_change
    
    def _create_footer(self) -> urwid.Widget:
        """Create footer with keybindings"""
        text = [
            ("footer", " Q:Quit "),
            "| ",
            ("footer", " H:Help "),
            "| ",
            ("footer", " D:Debug ")
        ]
        return urwid.AttrMap(urwid.Text(text), "footer")
    
    def _handle_input(self, key):
        """Handle keyboard input"""
        if isinstance(key, str):
            key = key.lower()
            
            if key == TUIKey.QUIT.value:
                self._quit()
            elif key == TUIKey.HELP.value:
                self._show_help()
            elif key == TUIKey.DEBUG.value:
                self._toggle_debug()
    
    def _handle_state_change(self, state: SessionState):
        """Handle session state changes"""
        self.header.update_status(state)
        
        if state == SessionState.CONNECTED:
            self.header.update_connection(True, self.session.connection.host)
            self.add_message("Connection established", "SUCCESS")
        elif state == SessionState.DISCONNECTED:
            self.header.update_connection(False)
            self.add_message("Disconnected from server", "WARNING")
        elif state == SessionState.ERROR:
            self.add_message("Error occurred", "ERROR")
    
    def add_command(self, command: str, response: Optional[str] = None):
        """Add command to history"""
        self.command_log.add_command(command, response)
    
    def add_message(self, message: str, level: str = "INFO"):
        """Add system message"""
        self.message_log.add_message(message, level)
    
    def _quit(self):
        """Clean up and exit"""
        self.on_exit()
        raise urwid.ExitMainLoop()
    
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
    
    def _toggle_debug(self):
        """Toggle debug mode"""
        # TODO: Implement debug mode
        self.add_message("Debug mode toggled", "INFO")
    
    def _start_connection(self):
        """Start connection and command sequence"""
        try:
            # Connect to server
            if self.session.connect():
                self.add_message("Starting override code retrieval sequence", "INFO")
                
                # Execute DUMP sequence
                if self.session.execute_dump_sequence():
                    self.add_message(f"Override code retrieved: {self.session.override_code}", "SUCCESS")
                    # Save recording after successful retrieval
                    if self.session.recorder:
                        self.session.recorder.save()
                        logger.info("recording_saved", session_id=self.session.recorder.session_id)
                else:
                    self.add_message("Failed to retrieve override code", "ERROR")
            else:
                self.add_message("Failed to connect to server", "ERROR")
                
        except Exception as e:
            self.add_message(f"Error: {str(e)}", "ERROR")
            logger.error("connection_error", error=str(e))

    def run(self):
        """Start the TUI"""
        # Schedule connection start
        self.loop.set_alarm_in(0.1, lambda loop, _: self._start_connection())
        self.loop.run()
