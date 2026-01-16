"""Main application file for the Daytona TUI."""

from textual.app import App, ComposeResult
from textual.widgets import Header, Footer

from .core.sandbox_manager import SandboxManager
from .common.config import get_api_key, ensure_config_dir
from .screens.api_key_screen import APIKeyScreen
from .screens.main_screen import MainScreen
from .screens.command_screen import CommandScreen
from .screens.agent_config_screen import AgentConfigScreen
from .screens.edit_agent_screen import EditAgentScreen


class DaytonaManagerApp(App):
    """Textual TUI application for managing Daytona sandboxes."""

    CSS_PATH = "style.css"
    TITLE = "Daytona AI Agent Manager"

    # Revert SCREENS to a class attribute
    # The lambda functions will be called by Textual, and 'self' will refer to the screen instance
    # Screens will access the sandbox_manager via self.app.sandbox_manager
    SCREENS = {
        "api_key_screen": APIKeyScreen,  # Pass the class directly
        "main_screen": MainScreen,  # Pass the class directly
        "agent_config_screen": AgentConfigScreen,
        # CommandScreen and EditAgentScreen are pushed with context, so no change here
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        ensure_config_dir()
        self.sandbox_manager = SandboxManager()
        # No longer defining self.SCREENS here

    def on_mount(self) -> None:
        """Called when the app is mounted."""
        # Check if API key is set, if not, go to APIKeyScreen
        if not get_api_key() or not self.sandbox_manager.daytona:
            self.push_screen("api_key_screen")
        else:
            self.push_screen("main_screen")

    def compose(self) -> ComposeResult:
        """Compose the application's layout."""
        yield Header()
        yield Footer()

    # Screen pushing methods that handle arguments
    def action_push_screen(self, screen_name: str, context: dict = None) -> None:
        if screen_name == "command_screen":
            if context and "sandbox_id" in context and "sandbox_name" in context:
                self.push_screen(
                    CommandScreen(
                        self.sandbox_manager,
                        context["sandbox_id"],
                        context["sandbox_name"],
                    )
                )
            else:
                # Handle error or default behavior
                print("Error: sandbox_id and sandbox_name required for CommandScreen")
        elif screen_name == "edit_agent_screen":
            edit_mode = context.get("edit_mode", False) if context else False
            agent_name = context.get("agent_name", "") if context else ""
            self.push_screen(
                EditAgentScreen(edit_mode=edit_mode, agent_name=agent_name)
            )
        else:
            super().action_push_screen(screen_name)


def main():
    """Run the application."""
    app = DaytonaManagerApp()
    app.run()


if __name__ == "__main__":
    main()
