"""Configuration management for the Daytona TUI application."""

import os
import json
from typing import Dict, Optional

# Default configuration paths
CONFIG_DIR = os.path.expanduser("~/.config/daytona-manager")
CONFIG_FILE = os.path.join(CONFIG_DIR, "config.json")

# Default agent images
DEFAULT_AGENTS = {
    "Agent Zero": "daytonaio/agent-zero:latest",
    "Hacker Zero": "daytonaio/hacker-zero:latest",
    "Agent Reid": "antonioreid/agent-reid:latest",
    "OpenHands": "daytonaio/openhands:latest",
    "Aider": "daytonaio/aider:latest"
}


def ensure_config_dir() -> None:
    """Ensure the configuration directory exists."""
    os.makedirs(CONFIG_DIR, exist_ok=True)


def load_config() -> dict:
    """Load configuration from file.
    
    Returns:
        dict: Configuration dictionary with default values if file doesn't exist.
    """
    ensure_config_dir()
    
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading config: {e}")
    
    # Return default configuration
    return {
        "api_key": "",
        "agents": DEFAULT_AGENTS,
        "active_sandboxes": {}
    }


def save_config(config: dict) -> None:
    """Save configuration to file.
    
    Args:
        config (dict): Configuration dictionary to save.
    """
    ensure_config_dir()
    
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=2)
    except Exception as e:
        print(f"Error saving config: {e}")


def get_api_key() -> str:
    """Get the Daytona API key from configuration.
    
    Returns:
        str: The API key or empty string if not set.
    """
    return load_config().get("api_key", "")


def set_api_key(api_key: str) -> None:
    """Set the Daytona API key in configuration.
    
    Args:
        api_key (str): The API key to save.
    """
    config = load_config()
    config["api_key"] = api_key
    save_config(config)


def get_agents() -> Dict[str, str]:
    """Get the configured agent images.
    
    Returns:
        Dict[str, str]: Dictionary of agent names and their Docker images.
    """
    return load_config().get("agents", DEFAULT_AGENTS)


def update_agent(name: str, image: str) -> None:
    """Update or add an agent configuration.
    
    Args:
        name (str): Name of the agent.
        image (str): Docker image for the agent.
    """
    config = load_config()
    agents = config.get("agents", {})
    agents[name] = image
    config["agents"] = agents
    save_config(config)


def remove_agent(name: str) -> bool:
    """Remove an agent configuration.
    
    Args:
        name (str): Name of the agent to remove.
    
    Returns:
        bool: True if agent was removed, False if not found.
    """
    config = load_config()
    agents = config.get("agents", {})
    
    if name in agents:
        del agents[name]
        config["agents"] = agents
        save_config(config)
        return True
    return False