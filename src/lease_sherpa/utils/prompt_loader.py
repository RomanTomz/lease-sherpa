"""
Prompt loader utility for managing external prompt files.
"""

import os
from pathlib import Path
from typing import Dict, Optional


class PromptLoader:
    """Utility class for loading prompts from external files."""
    
    def __init__(self, base_path: Optional[Path] = None):
        """Initialize the prompt loader with base path to prompts directory."""
        if base_path is None:
            # Default to prompts directory in the project root
            current_dir = Path(__file__).parent.parent.parent.parent
            self.base_path = current_dir / "prompts"
        else:
            self.base_path = Path(base_path)
    
    def load(self, agent_name: str, prompt_name: str, **kwargs) -> str:
        """
        Load a prompt file and format it with provided kwargs.
        
        Args:
            agent_name: Name of the agent (subdirectory)
            prompt_name: Name of the prompt file (without extension)
            **kwargs: Variables to substitute in the prompt template
            
        Returns:
            Formatted prompt string
            
        Raises:
            FileNotFoundError: If prompt file doesn't exist
        """
        prompt_path = self.base_path / agent_name / f"{prompt_name}.md"
        
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {prompt_path}")
        
        with open(prompt_path, 'r', encoding='utf-8') as f:
            template = f.read()
        
        try:
            return template.format(**kwargs)
        except KeyError as e:
            raise ValueError(f"Missing required variable for prompt {agent_name}/{prompt_name}: {e}")
    
    def list_prompts(self, agent_name: Optional[str] = None) -> Dict[str, list]:
        """
        List available prompts.
        
        Args:
            agent_name: If provided, list prompts for specific agent only
            
        Returns:
            Dictionary mapping agent names to list of prompt files
        """
        prompts = {}
        
        if agent_name:
            agent_dirs = [self.base_path / agent_name]
        else:
            agent_dirs = [d for d in self.base_path.iterdir() if d.is_dir()]
        
        for agent_dir in agent_dirs:
            if agent_dir.is_dir():
                prompt_files = [
                    f.stem for f in agent_dir.glob("*.md")
                ]
                prompts[agent_dir.name] = prompt_files
        
        return prompts
    
    def validate_prompts(self) -> Dict[str, list]:
        """
        Validate all prompt files can be loaded.
        
        Returns:
            Dictionary of any validation errors found
        """
        errors = {}
        all_prompts = self.list_prompts()
        
        for agent_name, prompt_names in all_prompts.items():
            agent_errors = []
            for prompt_name in prompt_names:
                try:
                    # Try to load without formatting (just check file exists and is readable)
                    prompt_path = self.base_path / agent_name / f"{prompt_name}.md"
                    with open(prompt_path, 'r', encoding='utf-8') as f:
                        f.read()
                except Exception as e:
                    agent_errors.append(f"{prompt_name}: {e}")
            
            if agent_errors:
                errors[agent_name] = agent_errors
        
        return errors


# Global instance for easy access
prompt_loader = PromptLoader()