"""Screen for adding or editing an agent configuration."""

from textual.app import ComposeResult
from textual.containers import Container, Horizontal
from textual.widgets import Static, Input, Button, Label
from textual.screen import Screen

from ..common.config import get_agents, update_agent as save_agent_to_config, DEFAULT_AGENTS

class EditAgentScreen(Screen):
    """Screen for adding or editing an agent."""

    BINDINGS = [("escape", "cancel_edit", "Cancel")]

    def __init__(self, edit_mode: bool = False, agent_name: str = ""):
        super().__init__()
        self.edit_mode = edit_mode
        self.original_agent_name = agent_name # Store original name for editing
    
    def compose(self) -> ComposeResult:
        title = "# Edit Agent" if self.edit_mode else "# Add New Agent"
        current_name = ""
        current_image = ""

        if self.edit_mode:
            agents = get_agents()
            current_name = self.original_agent_name
            current_image = agents.get(self.original_agent_name, "")
            title = f"# Edit Agent: {self.original_agent_name}"

        yield Container(
            Static(title, id="screen_title", classes="title"),
            Horizontal(
                Label("Name:", classes="form_label"),
                Input(
                    value=current_name,
                    placeholder="Enter agent name (e.g., My Custom Agent)",
                    id="agent_name_input",
                    disabled=self.edit_mode # Name is not editable in edit mode
                ),
                classes="form_row"
            ),
            Horizontal(
                Label("Image:", classes="form_label"),
                Input(
                    value=current_image,
                    placeholder="Enter Docker image (e.g., user/my-agent:latest)",
                    id="agent_image_input"
                ),
                classes="form_row"
            ),
            Static("", id="edit_agent_status", classes="status_message"),
            Horizontal(
                Button("Save Agent", variant="primary", id="save_agent_button"),
                Button("Cancel", id="cancel_button"),
                classes="action_buttons_row"
            ),
            classes="edit_agent_container"
        )
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        button_id = event.button.id
        status_widget = self.query_one("#edit_agent_status", Static)

        if button_id == "cancel_button":
            self.app.pop_screen()
        
        elif button_id == "save_agent_button":
            name_input = self.query_one("#agent_name_input", Input)
            image_input = self.query_one("#agent_image_input", Input)
            
            new_name = name_input.value.strip()
            new_image = image_input.value.strip()

            if not new_name:
                status_widget.update("[red]Agent name cannot be empty.[/red]")
                return
            if not new_image:
                status_widget.update("[red]Agent image cannot be empty.[/red]")
                return
            
            # If not in edit mode, check if agent name already exists
            if not self.edit_mode:
                current_agents = get_agents()
                if new_name in current_agents:
                    status_widget.update(f"[red]Agent name '{new_name}' already exists.[/red]")
                    return
            
            save_agent_to_config(new_name, new_image)
            status_widget.update("[green]Agent saved successfully![/green]")
            self.app.pop_screen() # Go back to the agent config screen
    
    def action_cancel_edit(self) -> None:
        """Action to cancel editing and pop the screen."""
        self.app.pop_screen()