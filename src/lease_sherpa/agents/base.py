"""
Base agent class for Lease Sherpa agents.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Type, TypeVar, Union

from pydantic import BaseModel
from pydantic_ai import Agent, RunContext

from ..core.config import settings
from ..models import UserQuery, AdvisoryResponse

T = TypeVar('T', bound=BaseModel)


class BaseLeaseAgent(ABC):
    """Base class for all Lease Sherpa agents."""
    
    def __init__(
        self, 
        model_name: Optional[str] = None,
        system_prompt: Optional[str] = None
    ):
        self.model_name = model_name or settings.model_name
        self.system_prompt = system_prompt or self._get_default_system_prompt()
        self._agent: Optional[Agent] = None
    
    @property
    def agent(self) -> Agent:
        """Lazy initialization of the Pydantic AI agent."""
        if self._agent is None:
            self._agent = Agent(
                self.model_name,
                system_prompt=self.system_prompt,
            )
            self._setup_agent_tools()
        return self._agent
    
    @abstractmethod
    def _get_default_system_prompt(self) -> str:
        """Get the default system prompt for this agent."""
        pass
    
    def _setup_agent_tools(self) -> None:
        """Setup tools for the agent. Override in subclasses as needed."""
        pass
    
    @abstractmethod
    async def process(self, query: UserQuery, context: Optional[Dict[str, Any]] = None) -> Any:
        """Process a user query and return a response."""
        pass
    
    async def run_agent(
        self, 
        prompt: str, 
        context: Optional[Dict[str, Any]] = None,
        response_model: Optional[Type[T]] = None
    ) -> Union[str, T]:
        """Run the agent with a prompt and optional context."""
        run_context = RunContext() if context else None
        
        if response_model:
            result = await self.agent.run(
                prompt,
                ctx=run_context,
                response_model=response_model
            )
            return result.data
        else:
            result = await self.agent.run(prompt, ctx=run_context)
            return result.data
    
    def update_system_prompt(self, new_prompt: str) -> None:
        """Update the system prompt and reinitialize the agent."""
        self.system_prompt = new_prompt
        self._agent = None  # Force reinitialization