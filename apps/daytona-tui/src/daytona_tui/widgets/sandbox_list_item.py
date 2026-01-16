"""Widget for displaying a sandbox item in the list."""

from dataclasses import dataclass
from textual.app import ComposeResult
from textual.containers import Container, Horizontal
from textual.widgets import Static, Button
from textual.message import Message

class SandboxListItem(Static):
    """Widget to display a sandbox item with controls."""
    
    # Custom messages for sandbox actions
    @dataclass
    class StopRequested(Message):
        """Message sent when stop button is pressed."""
        sandbox_id: str
    
    @dataclass
    class RunRequested(Message):
        """Message sent when run command button is pressed."""
        sandbox_id: str
    
    def __init__(self, sandbox_id: str, name: str, image: str, status: str):
        super().__init__()
        self.sandbox_id = sandbox_id
        self.name = name
        self.image = image
        self.status = status
    
    def compose(self) -> ComposeResult:
        status_color = "green" if self.status.lower() == "running" else "yellow"
        
        yield Container(
            Horizontal(
                Static(f"[b]{self.name}[/b]", classes="sandbox_name"),
                Static(f"[dim]{self.image}[/dim]", classes="sandbox_image"),
                Static(
                    f"[{status_color}]{self.status}[/{status_color}]",
                    classes="sandbox_status"
                ),
                Button(
                    "Run Command",
                    variant="primary",
                    disabled=self.status.lower() != "running",
                    id=f"run_{self.sandbox_id}"
                ),
                Button(
                    "Stop",
                    variant="error",
                    disabled=self.status.lower() != "running",
                    id=f"stop_{self.sandbox_id}"
                ),
                classes="sandbox_item_row"
            ),
            classes="sandbox_item"
        )
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        button_id = event.button.id
        
        if button_id == f"stop_{self.sandbox_id}":
            self.post_message(self.StopRequested(self.sandbox_id))
        elif button_id == f"run_{self.sandbox_id}":
            self.post_message(self.RunRequested(self.sandbox_id))