# Daytona Manager

Daytona Manager is a Textual TUI (Text-based User Interface) application designed to simplify the management of AI agent sandboxes using the Daytona SDK. It allows users to configure API keys, manage agent Docker images, create and stop sandboxes, and run commands within them.

## Features

-   **API Key Management**: Securely store and use your Daytona API key.
-   **Agent Configuration**: Define and manage a list of AI agents with their corresponding Docker images.
-   **Sandbox Management**: 
    -   Create new sandboxes based on pre-configured or custom agent images.
    -   List active sandboxes with their status.
    -   Stop running sandboxes.
-   **Command Execution**: Run commands directly within selected sandboxes and view their output.
-   **Textual Interface**: A user-friendly and responsive terminal interface.

## Prerequisites

-   Python 3.9 or higher
-   PDM (Python Dependency Management)
-   Docker (for running agent images, though the TUI itself doesn't directly require it if Daytona handles remote environments)
-   An active Daytona instance and a valid API key.

## Setup and Installation

1.  **Clone the repository (if applicable) or navigate to the project directory.**

2.  **Install PDM** (if you haven't already):
    ```bash
    pip install pdm
    ```

3.  **Install project dependencies using PDM**:
    This will create a virtual environment and install all necessary packages listed in `pyproject.toml`.
    ```bash
    pdm install
    ```

## Running the Application

Once the dependencies are installed, you can run the application using the PDM script defined in `pyproject.toml`:

```bash
pdm run start
```

Alternatively, you can activate the PDM virtual environment and run the Python module directly:

```bash
pdm shell
python -m daytona_tui.app
```

Upon first launch, you will be prompted to enter your Daytona API key. This key will be stored locally for future sessions.

## Project Structure

```
daytona-tui/
├── .gitignore
├── README.md
├── main.example.py  # Original pseudocode, not used by the app
├── pyproject.toml   # Project metadata and dependencies
├── pdm.lock         # PDM lock file
└── src/
    └── daytona_tui/
        ├── __init__.py
        ├── app.py             # Main Textual application logic
        ├── style.css          # CSS for Textual styling
        ├── common/
        │   ├── __init__.py
        │   └── config.py      # Configuration management (API key, agents)
        ├── core/
        │   ├── __init__.py
        │   └── sandbox_manager.py # Handles Daytona SDK interactions
        ├── screens/
        │   ├── __init__.py
        │   ├── agent_config_screen.py # Screen for managing agent configs
        │   ├── api_key_screen.py    # Screen for API key input
        │   ├── command_screen.py    # Screen for running commands in a sandbox
        │   ├── edit_agent_screen.py # Screen for adding/editing agents
        │   └── main_screen.py       # Main screen for listing/managing sandboxes
        └── widgets/
            ├── __init__.py
            └── sandbox_list_item.py # Widget for displaying a single sandbox
```

## Contributing

(Details on how to contribute can be added here if the project becomes open source or collaborative.)

## License

(License information can be added here.)