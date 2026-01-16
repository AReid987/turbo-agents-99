"""Main screen for managing Daytona sandboxes."""

import asyncio
from textual.app import ComposeResult
from textual.containers import Container, Horizontal
from textual.widgets import Static, Button, Input, Select, Label, LoadingIndicator
from textual import work

from ..core.sandbox_manager import SandboxManager
from ..common.config import get_agents, DEFAULT_AGENTS
from ..widgets.sandbox_list_item import SandboxListItem  # Assuming this will be created


class MainScreen(Screen):
    """Main screen for managing Daytona sandboxes."""

    # Remove sandbox_manager from __init__
    def __init__(self):
        super().__init__()
        # Access sandbox_manager via self.app
        self.active_sandboxes_cache = []

    async def on_mount(self) -> None:
        """Load initial data when the screen is mounted."""
        await self.refresh_sandboxes_list()

    @work(exclusive=True)
    async def refresh_sandboxes_list(self, show_loading: bool = True) -> None:
        """Refresh sandbox list asynchronously."""
        sandboxes_list_container = self.query_one("#sandboxes_list", Container)
        sandboxes_list_container.remove_children()

        loading = LoadingIndicator()
        await sandboxes_list_container.mount(loading)

        try:
            # Access sandbox_manager via self.app
            sandboxes = await self.app.sandbox_manager.list_sandboxes()
            self.active_sandboxes_cache = sandboxes
        finally:
            await loading.remove()

        if not sandboxes:
            await sandboxes_list_container.mount(Static("No active sandboxes found."))
            return

        for sandbox_data in sandboxes:
            # Use get_sandbox_details to get more complete info including the image
            full_sandbox_info = self.manager.get_sandbox_details(sandbox_data["id"])
            image_to_display = "Unknown Image"
            if full_sandbox_info and full_sandbox_info.get("image"):
                image_to_display = full_sandbox_info["image"]
            elif sandbox_data.get(
                "image"
            ):  # Fallback to list_sandboxes image if available
                image_to_display = sandbox_data["image"]

            item = SandboxListItem(
                sandbox_id=sandbox_data["id"],
                name=sandbox_data.get("name", "Unnamed Sandbox"),
                image=image_to_display,
                status=sandbox_data.get("status", "unknown"),
            )
            await sandboxes_list_container.mount(item)

    @work(exclusive=True)
    async def create_new_sandbox(self, name: str, agent_type: str) -> None:
        """Create a new sandbox asynchronously."""
        status_widget = self.query_one("#create_status", Static)
        status_widget.update("Creating sandbox...")

        agents_config = get_agents()
        image_url = agents_config.get(agent_type)

        if not image_url:
            status_widget.update(
                f"[red]Error: Agent type '{agent_type}' not found in configuration.[/red]"
            )
            return

        # Use a default name if not provided
        final_sandbox_name = (
            name if name else f"{agent_type.lower().replace(' ', '-')}-sandbox"
        )

        result = await self.manager.create_sandbox(final_sandbox_name, image_url)

        if result:
            status_widget.update(
                f"[green]Sandbox '{final_sandbox_name}' created successfully![/green]"
            )
            await asyncio.sleep(1)  # Brief pause to show message
            status_widget.update("")  # Clear status
            self.query_one("#sandbox_name_input", Input).value = ""  # Clear input
            await self.refresh_sandboxes_list()
        else:
            status_widget.update(
                "[red]Failed to create sandbox. Check logs for details.[/red]"
            )

    @work(exclusive=True)
    async def stop_and_remove_sandbox(self, sandbox_id: str) -> None:
        """Stop and remove a sandbox asynchronously."""
        # Potentially add a status update here if needed
        success = await self.manager.remove_sandbox(sandbox_id)
        if success:
            await self.refresh_sandboxes_list()
        else:
            # Optionally, show an error message to the user
            pass

    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        button_id = event.button.id

        if button_id == "create_sandbox":
            sandbox_name_input = self.query_one("#sandbox_name_input", Input)
            agent_select = self.query_one("#agent_select", Select)

            name = sandbox_name_input.value
            agent = agent_select.value

            if agent is None:
                self.query_one("#create_status", Static).update(
                    "[red]Please select an agent type.[/red]"
                )
                return

            self.create_new_sandbox(name, str(agent))

        elif button_id == "refresh_sandboxes":
            self.refresh_sandboxes_list()

        elif button_id == "configure_agents_button":
            self.app.push_screen("agent_config_screen")

    # Listener for custom events from SandboxListItem (if we implement them there)
    # For example, if SandboxListItem dispatches custom messages for stop/run
    def on_sandbox_list_item_stop_requested(
        self, event: SandboxListItem.StopRequested
    ) -> None:
        self.stop_and_remove_sandbox(event.sandbox_id)

    def on_sandbox_list_item_run_requested(
        self, event: SandboxListItem.RunRequested
    ) -> None:
        self.app.push_screen("command_screen", {"sandbox_id": event.sandbox_id})

    async def handle_sandbox_action(
        self, message: SandboxListItem.SandboxAction
    ) -> None:
        if message.action == "run":
            status_widget.update(f"Running sandbox {message.sandbox_name}...")
        elif message.action == "stop":
            status_widget.update(f"Stopping sandbox {message.sandbox_name}...")
            try:
                # Handle potential errors during sandbox stop
                # Access sandbox_manager via self.app
                await self.app.sandbox_manager.stop_sandbox(message.sandbox_id)
            except Exception as e:
                status_widget.update(f"[red]Error stopping sandbox: {str(e)}[/red]")
                # Handle potential errors during sandbox stop
                # Access sandbox_manager via self.app
                await self.app.sandbox_manager.stop_sandbox(message.sandbox_id)
