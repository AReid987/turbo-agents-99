"""Screen for configuring agent Docker images."""

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, VerticalScroll
from textual.widgets import Static, Button, Label
from textual.screen import Screen

from ..common.config import get_agents, remove_agent as remove_agent_from_config, DEFAULT_AGENTS

class AgentConfigScreen(Screen):
    """Screen for configuring agent images."""

    BINDINGS = [("escape", "pop_screen", "Back to Main")]

    def compose(self) -> ComposeResult:
        yield Container(
            Static("# Configure Agent Images", classes="title"),
            VerticalScroll(id="agents_list_container"),
            Horizontal(
                Button("Add New Agent", variant="success", id="add_agent_button"),
                Button("Back to Main", id="back_to_main_button"),
                classes="action_buttons_row"
            ),
            classes="config_container"
        )
    
    def on_mount(self) -> None:
        """Load agent configurations when screen is mounted."""
        self.refresh_agents_list()
    
    def on_screen_resume(self) -> None:
        """Refresh list when returning to this screen (e.g., after editing an agent)."""
        self.refresh_agents_list()

    def refresh_agents_list(self) -> None:
        """Refresh agent configurations list."""
        agents_list_container = self.query_one("#agents_list_container", VerticalScroll)
        agents_list_container.remove_children()
        
        current_agents = get_agents()
        if not current_agents: # Fallback if config is empty
            current_agents = DEFAULT_AGENTS

        if not current_agents:
            agents_list_container.mount(Static("No agent configurations found."))
            return

        for name, image in current_agents.items():
            agents_list_container.mount(
                Container(
                    Horizontal(
                        Label(f"[b]{name}[/b]", classes="agent_name_label"),
                        Label(f"[dim]{image}[/dim]", classes="agent_image_label"),
                        Button("Edit", id=f"edit_agent_{name}", classes="agent_button"),
                        Button("Remove", variant="error", id=f"remove_agent_{name}", classes="agent_button"),
                        classes="agent_item_row"
                    ),
                    classes="agent_item_container"
                )
            )
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        button_id = event.button.id
        
        if button_id == "back_to_main_button":
            self.app.pop_screen()
        
        elif button_id == "add_agent_button":
            self.app.push_screen("edit_agent_screen", {"edit_mode": False})
        
        elif button_id and button_id.startswith("edit_agent_"):
            agent_name_to_edit = button_id[len("edit_agent_"):]
            self.app.push_screen("edit_agent_screen", {
                "edit_mode": True,
                "agent_name": agent_name_to_edit
            })
        
        elif button_id and button_id.startswith("remove_agent_"):
            agent_name_to_remove = button_id[len("remove_agent_"):]
            if remove_agent_from_config(agent_name_to_remove):
                self.refresh_agents_list()
            else:
                # Optionally, show a notification if removal failed (e.g., agent not found)
                pass 

    def action_pop_screen(self) -> None:
        """Action to pop the current screen (called by binding)."""
        self.app.pop_screen()