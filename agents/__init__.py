"""
Dynamic Agent Prompt Loader

Loads agent prompts from markdown files in the lyra/agents/ directory.
- main.md -> Orchestrator prompt
- Other .md files -> Sub-agent prompts (filename without .md = agent name)
"""

import os
import logging
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, Optional

logger = logging.getLogger(__name__)

# Get the directory where this module is located
AGENTS_DIR = Path(__file__).parent


@dataclass
class AgentPrompt:
    """Represents a loaded agent prompt."""
    name: str
    content: str
    file_path: Path

    def get_prompt(self, project_path: str = "/app/nextjs-project") -> str:
        """Get the prompt with project path substituted."""
        return self.content.replace("/app/nextjs-project", project_path)


# Cache for loaded prompts
_prompts_cache: Dict[str, AgentPrompt] = {}
_prompts_loaded: bool = False


def _load_prompt_file(file_path: Path) -> Optional[AgentPrompt]:
    """Load a single prompt file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        name = file_path.stem  # filename without extension
        return AgentPrompt(
            name=name,
            content=content,
            file_path=file_path
        )
    except Exception as e:
        logger.error(f"Failed to load prompt from {file_path}: {e}")
        return None


def load_all_prompts(force_reload: bool = False) -> Dict[str, AgentPrompt]:
    """
    Load all agent prompts from the agents directory.

    Returns:
        Dictionary mapping agent name to AgentPrompt object.
        'main' is the orchestrator, others are sub-agents.
    """
    global _prompts_cache, _prompts_loaded

    if _prompts_loaded and not force_reload:
        return _prompts_cache

    _prompts_cache = {}

    # Find all .md files in the agents directory
    for file_path in AGENTS_DIR.glob("*.md"):
        prompt = _load_prompt_file(file_path)
        if prompt:
            _prompts_cache[prompt.name] = prompt
            logger.debug(f"Loaded agent prompt: {prompt.name}")

    _prompts_loaded = True
    logger.info(f"Loaded {len(_prompts_cache)} agent prompts: {list(_prompts_cache.keys())}")

    return _prompts_cache


def get_orchestrator_prompt(project_path: str = "/app/nextjs-project") -> str:
    """
    Get the main orchestrator prompt.

    Args:
        project_path: Path to substitute for /app/nextjs-project

    Returns:
        The orchestrator prompt string
    """
    prompts = load_all_prompts()

    if 'main' not in prompts:
        logger.warning("main.md not found, using empty prompt")
        return ""

    return prompts['main'].get_prompt(project_path)


def get_subagent_prompt(agent_name: str, project_path: str = "/app/nextjs-project") -> str:
    """
    Get a sub-agent prompt by name.

    Args:
        agent_name: Name of the agent (e.g., 'agent_creator', 'ui_generator')
        project_path: Path to substitute for /app/nextjs-project

    Returns:
        The agent prompt string
    """
    prompts = load_all_prompts()

    if agent_name not in prompts:
        logger.warning(f"Agent prompt '{agent_name}' not found")
        return ""

    return prompts[agent_name].get_prompt(project_path)


def get_all_subagent_names() -> list:
    """
    Get list of all available sub-agent names (excludes 'main').

    Returns:
        List of agent names
    """
    prompts = load_all_prompts()
    return [name for name in prompts.keys() if name != 'main']


def reload_prompts() -> Dict[str, AgentPrompt]:
    """Force reload all prompts from disk."""
    return load_all_prompts(force_reload=True)


# Convenience function for backwards compatibility
def get_prompt(agent_name: str, project_path: str = "/app/nextjs-project") -> str:
    """
    Get any agent prompt by name.

    Args:
        agent_name: 'main' for orchestrator, or sub-agent name
        project_path: Path to substitute for /app/nextjs-project

    Returns:
        The prompt string
    """
    if agent_name == 'main' or agent_name == 'orchestrator':
        return get_orchestrator_prompt(project_path)
    return get_subagent_prompt(agent_name, project_path)
