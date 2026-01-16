"""Manages Daytona sandboxes using the Daytona SDK."""

import asyncio
from typing import Dict, List, Optional

from daytona_sdk import Daytona
from ..common.config import get_api_key, load_config, save_config

class SandboxManager:
    """Manage Daytona sandboxes."""
    
    def __init__(self):
        self.api_key: Optional[str] = get_api_key()
        self.daytona: Optional[Daytona] = Daytona(api_key=self.api_key) if self.api_key else None
        self.active_sandboxes: Dict[str, dict] = load_config().get("active_sandboxes", {})

    async def set_api_key(self, api_key: str) -> bool:
        """Set API key and initialize Daytona client.
        
        Args:
            api_key (str): The Daytona API key.
            
        Returns:
            bool: True if API key is valid and client initialized, False otherwise.
        """
        self.api_key = api_key
        try:
            self.daytona = Daytona(api_key=api_key)
            # Test API key by listing sandboxes
            await self.daytona.list()
            return True
        except Exception as e:
            print(f"Error setting API key: {e}")
            self.daytona = None # Reset client if key is invalid
            return False

    async def create_sandbox(self, name: str, image: str) -> Optional[dict]:
        """Create a new sandbox.
        
        Args:
            name (str): Name for the new sandbox.
            image (str): Docker image to use for the sandbox.
            
        Returns:
            Optional[dict]: Sandbox information if created successfully, None otherwise.
        """
        if not self.daytona:
            print("Daytona client not initialized. Set API key first.")
            return None
        
        try:
            sandbox = await self.daytona.create({
                "name": name,
                "image": image,
                "api_key": self.api_key # Ensure API key is passed if required by SDK
            })
            
            # Wait for sandbox to be ready (assuming start makes it ready)
            await sandbox.start()
            
            # Store sandbox info
            sandbox_info = {
                "id": sandbox.id,
                "name": name,
                "image": image,
                "status": sandbox.status
            }
            self.active_sandboxes[sandbox.id] = sandbox_info
            
            # Save configuration
            config = load_config()
            config["active_sandboxes"] = self.active_sandboxes
            save_config(config)
            
            return sandbox_info
        except Exception as e:
            print(f"Error creating sandbox: {e}")
            return None

    async def list_sandboxes(self) -> List[dict]:
        """List all sandboxes.
        
        Returns:
            List[dict]: A list of sandbox information dictionaries.
        """
        if not self.daytona:
            print("Daytona client not initialized. Set API key first.")
            return []
        
        try:
            sandboxes = await self.daytona.list()
            result = []
            for sandbox in sandboxes:
                # Augment with locally stored image info if available
                local_info = self.active_sandboxes.get(sandbox.id, {})
                result.append({
                    "id": sandbox.id,
                    "name": sandbox.name,
                    "status": sandbox.status,
                    "image": local_info.get("image", "Unknown Image") # Fallback if not in local store
                })
            return result
        except Exception as e:
            print(f"Error listing sandboxes: {e}")
            return []

    async def remove_sandbox(self, sandbox_id: str) -> bool:
        """Remove a sandbox.
        
        Args:
            sandbox_id (str): ID of the sandbox to remove.
            
        Returns:
            bool: True if sandbox was removed successfully, False otherwise.
        """
        if not self.daytona:
            print("Daytona client not initialized. Set API key first.")
            return False
        
        try:
            sandboxes = await self.daytona.list() # Need to get the sandbox object
            for sandbox in sandboxes:
                if sandbox.id == sandbox_id:
                    await sandbox.remove()
                    if sandbox_id in self.active_sandboxes:
                        del self.active_sandboxes[sandbox_id]
                    
                    # Save configuration
                    config = load_config()
                    config["active_sandboxes"] = self.active_sandboxes
                    save_config(config)
                    
                    return True
            print(f"Sandbox with ID {sandbox_id} not found.")
            return False
        except Exception as e:
            print(f"Error removing sandbox: {e}")
            return False

    async def run_command(self, sandbox_id: str, command: str) -> Optional[str]:
        """Run a command in a sandbox.
        
        Args:
            sandbox_id (str): ID of the sandbox to run the command in.
            command (str): The command to execute.
            
        Returns:
            Optional[str]: The result of the command execution, or None on error.
        """
        if not self.daytona:
            print("Daytona client not initialized. Set API key first.")
            return None
        
        try:
            sandboxes = await self.daytona.list() # Need to get the sandbox object
            for sandbox in sandboxes:
                if sandbox.id == sandbox_id:
                    response = await sandbox.process.run(command)
                    return response.result
            print(f"Sandbox with ID {sandbox_id} not found for running command.")
            return None
        except Exception as e:
            print(f"Error running command in sandbox {sandbox_id}: {e}")
            return None

    def get_sandbox_details(self, sandbox_id: str) -> Optional[dict]:
        """Get details of a specific sandbox from the local cache.

        Args:
            sandbox_id (str): The ID of the sandbox.

        Returns:
            Optional[dict]: The sandbox details if found, else None.
        """
        return self.active_sandboxes.get(sandbox_id)