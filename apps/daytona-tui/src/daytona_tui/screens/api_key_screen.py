"""Screen for setting and validating the Daytona API key."""

import asyncio
from textual.app import ComposeResult
from textual.containers import Container
from textual.widgets import Static, Input, Button
from textual import work

from ..core.sandbox_manager import SandboxManager
from ..common.config import get_api_key, set_api_key as save_api_key_to_config
from textual.screen import Screen


class APIKeyScreen(Screen):
    """Screen for API key input and validation."""

    # Remove sandbox_manager from __init__
    def __init__(self):
        super().__init__()
        # Access sandbox_manager via self.app once the screen is part of an app

    def compose(self) -> ComposeResult:
        current_api_key = get_api_key()

        yield Container(
            Static("# Daytona Manager", classes="title"),
            Static(
                "Please enter your Daytona API key to continue:", classes="instructions"
            ),
            Input(
                value=current_api_key,
                password=True,
                placeholder="Enter your Daytona API key",
                id="api_key_input",
            ),
            Button("Save API Key", variant="primary", id="save_api_key"),
            Static("", id="api_key_status"),
            classes="api_key_container",
        )

    @work(exclusive=True)
    async def validate_api_key(self, api_key: str) -> None:
        """Validate API key asynchronously."""
        status_widget = self.query_one("#api_key_status", Static)
        status_widget.update("Validating API key...")

        success = await self.manager.set_api_key(api_key)

        if success:
            status_widget.update("[green]API key is valid![/green]")
            save_api_key_to_config(api_key)  # Save to config file

            # Switch to main screen after a short delay
            await asyncio.sleep(1)
            self.app.push_screen("main_screen")
        else:
            status_widget.update("[red]Invalid API key. Please try again.[/red]")

    async def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        if event.button.id == "save_api_key_button":
            api_key_input = self.query_one("#api_key_input", Input)
            api_key = api_key_input.value.strip()
            if api_key:
                # Access sandbox_manager via self.app
                is_valid = await self.app.sandbox_manager.set_api_key_and_validate(api_key)
                if is_valid:
                    self.validate_api_key(api_key)
            else:
                status_widget = self.query_one("#api_key_status", Static)
                status_widget.update("[yellow]API key cannot be empty.[/yellow]")
