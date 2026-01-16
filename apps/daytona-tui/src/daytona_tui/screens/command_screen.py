"""Screen for running commands in a Daytona sandbox."""

from textual.app import ComposeResult
from textual.containers import Container
from textual.widgets import Static, Input, Button, Markdown
from textual.screen import Screen
from textual import work

from ..core.sandbox_manager import SandboxManager

class CommandScreen(Screen):
    """Screen for running commands in a sandbox."""
    
    BINDINGS = [("escape", "pop_screen", "Back to Sandboxes")]

    def __init__(self, manager: SandboxManager, sandbox_id: str, sandbox_name: str):
        super().__init__()
        self.manager = manager
        self.sandbox_id = sandbox_id
        self.sandbox_name = sandbox_name
    
    def compose(self) -> ComposeResult:
        yield Container(
            Static(f"# Run Command in '{self.sandbox_name}'", classes="title"),
            Input(placeholder="Enter command to run", id="command_input"),
            Button("Run Command", variant="primary", id="run_command_button"),
            Markdown("", id="command_output_markdown", classes="command_output"),
            Button("Back to Sandboxes", id="back_button"),
            classes="command_container"
        )
    
    @work(exclusive=True)
    async def execute_command(self, command: str) -> None:
        """Run a command in the sandbox asynchronously."""
        output_markdown = self.query_one("#command_output_markdown", Markdown)
        output_markdown.update("Running command...")
        
        result = await self.manager.run_command(self.sandbox_id, command)
        
        if result is not None:
            # Format as a code block for better readability
            output_markdown.update(f"```\n{result}\n```")
        else:
            output_markdown.update("[red]Failed to run command. Check logs for details.[/red]")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button press events."""
        button_id = event.button.id
        
        if button_id == "run_command_button":
            command_input_widget = self.query_one("#command_input", Input)
            command = command_input_widget.value
            if command:
                self.execute_command(command)
            else:
                output_markdown = self.query_one("#command_output_markdown", Markdown)
                output_markdown.update("[yellow]Please enter a command.[/yellow]")
        
        elif button_id == "back_button":
            self.app.pop_screen()
    
    def action_pop_screen(self) -> None:
        """Action to pop the current screen (called by binding)."""
        self.app.pop_screen()