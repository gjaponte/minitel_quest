"""
Replay TUI mode for the MiniTel-Lite client
"""

import urwid
import json
from typing import Dict, List

from ..utils.constants import TUIKey, RecordingField
from ..utils.logging import get_logger
from ..recording.recorder import SessionRecorder

logger = get_logger(__name__)

class StepInfoWidget(urwid.WidgetWrap):
    """Step counter and navigation widget"""
    
    def __init__(self):
        self.step_text = urwid.Text("Step: 0/0")
        
        header = urwid.AttrMap(
            urwid.Columns([
                ("weight", 2, urwid.Text("Session Replay", align="left")),
                ("weight", 1, self.step_text)
            ]),
            "header"
        )
        
        super().__init__(header)
    
    def update_step(self, current: int, total: int):
        """Update step counter display"""
        self.step_text.set_text(f"Step: {current}/{total}")

class DetailWidget(urwid.WidgetWrap):
    """Interaction detail display widget"""
    
    def __init__(self):
        self.content = urwid.Text("")
        
        frame = urwid.LineBox(
            urwid.Filler(self.content),
            title="Interaction Details"
        )
        
        super().__init__(frame)
    
    def update_content(self, interaction: Dict):
        """Update displayed interaction details"""
        if not interaction:
            self.content.set_text("No interaction selected")
            return
        
        # Format interaction details
        lines = [
            f"Timestamp: {interaction[RecordingField.TIMESTAMP.value]}",
            "",
            "Request:",
            f"  Command: {interaction[RecordingField.REQUEST.value][RecordingField.COMMAND.value]}",
            f"  Nonce: {interaction[RecordingField.REQUEST.value][RecordingField.NONCE.value]}",
            ""
        ]
        
        if RecordingField.RESPONSE.value in interaction:
            response = interaction[RecordingField.RESPONSE.value]
            lines.extend([
                "Response:",
                f"  Command: {response[RecordingField.COMMAND.value]}",
                f"  Nonce: {response[RecordingField.NONCE.value]}",
            ])
        else:
            lines.append("No response received")
        
        self.content.set_text("\n".join(lines))

class ReplayTUI:
    """
    Session replay Terminal User Interface
    """
    
    palette = [
        ("header", "white", "dark blue"),
        ("footer", "white", "dark red"),
        ("bg", "white", "black"),
        ("key", "yellow", "black"),
        ("title", "light cyan", "black"),
    ]
    
    def __init__(self, recording_file: str):
        """
        Initialize replay TUI
        
        Args:
            recording_file (str): Path to recording file
        """
        # Load recording
        self.recording = SessionRecorder.load(recording_file)
        self.interactions = self.recording.get("interactions", [])
        self.current_step = 0
        
        # Create widgets
        self.step_info = StepInfoWidget()
        self.detail_view = DetailWidget()
        
        # Create layout
        self.main_layout = urwid.Pile([
            ("pack", self.step_info),
            ("weight", 1, self.detail_view)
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
        
        # Update initial display
        self._update_display()
    
    def _create_footer(self) -> urwid.Widget:
        """Create footer with keybindings"""
        text = [
            ("footer", " N:Next "),
            "| ",
            ("footer", " P:Previous "),
            "| ",
            ("footer", " Q:Quit "),
            "| ",
            ("footer", " H:Help ")
        ]
        return urwid.AttrMap(urwid.Text(text), "footer")
    
    def _handle_input(self, key):
        """Handle keyboard input"""
        if isinstance(key, str):
            key = key.lower()
            
            if key == TUIKey.NEXT.value:
                self._next_step()
            elif key == TUIKey.PREV.value:
                self._previous_step()
            elif key == TUIKey.QUIT.value:
                raise urwid.ExitMainLoop()
            elif key == TUIKey.HELP.value:
                self._show_help()
    
    def _next_step(self):
        """Move to next interaction"""
        if self.current_step < len(self.interactions) - 1:
            self.current_step += 1
            self._update_display()
    
    def _previous_step(self):
        """Move to previous interaction"""
        if self.current_step > 0:
            self.current_step -= 1
            self._update_display()
    
    def _update_display(self):
        """Update display with current interaction"""
        total_steps = len(self.interactions)
        self.step_info.update_step(self.current_step + 1, total_steps)
        
        if total_steps > 0:
            interaction = self.interactions[self.current_step]
            self.detail_view.update_content(interaction)
    
    def _show_help(self):
        """Show help overlay"""
        text = urwid.Text([
            ("header", " Replay Mode Help "), "\n\n",
            "Navigation:\n",
            "  N - Next interaction\n",
            "  P - Previous interaction\n",
            "  Q - Quit replay\n",
            "  H - Show this help\n",
            "\nPress ESC to close"
        ])
        
        overlay = urwid.Overlay(
            urwid.LineBox(text),
            self.frame,
            "center", ("relative", 50),
            "middle", ("relative", 50)
        )
        
        self.loop.widget = overlay
    
    def run(self):
        """Start the replay TUI"""
        if not self.interactions:
            logger.error("no_interactions_found", recording=self.recording.get("session_id"))
            return
        
        logger.info(
            "replay_started",
            session_id=self.recording.get("session_id"),
            interaction_count=len(self.interactions)
        )
        
        self.loop.run()
