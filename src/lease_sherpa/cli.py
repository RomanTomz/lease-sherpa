"""
Command Line Interface for Lease Sherpa.
"""

import asyncio
import sys
from pathlib import Path
from typing import Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt

from .core.config import settings
from .core.orchestrator import LeaseAdvisorOrchestrator
from .models import DocumentType, QueryType, UserQuery

console = Console()


class LeaseSherpaCLI:
    """Command line interface for Lease Sherpa."""
    
    def __init__(self):
        self.orchestrator = LeaseAdvisorOrchestrator()
    
    async def interactive_mode(self):
        """Run interactive mode for asking questions."""
        
        console.print(Panel.fit(
            "[bold blue]Welcome to Lease Sherpa[/bold blue]\n"
            "Your AI-powered housing advisor\n\n"
            "Type 'help' for commands, 'quit' to exit",
            title="Lease Sherpa"
        ))
        
        while True:
            try:
                user_input = Prompt.ask("\n[cyan]How can I help you today?[/cyan]")
                
                if user_input.lower() in ['quit', 'exit', 'q']:
                    console.print("[yellow]Goodbye! 👋[/yellow]")
                    break
                elif user_input.lower() == 'help':
                    self._show_help()
                    continue
                elif user_input.lower() == 'status':
                    await self._show_status()
                    continue
                
                # Process the query
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console
                ) as progress:
                    task = progress.add_task("Analyzing your query...", total=None)
                    
                    query = UserQuery(
                        query_type=QueryType.GENERAL_ADVICE,
                        question=user_input
                    )
                    
                    response = await self.orchestrator.process_user_query(query)
                    
                    progress.stop()
                
                console.print(Panel(
                    response.response,
                    title="[green]Advice[/green]",
                    border_style="green"
                ))
                
                if response.recommended_actions:
                    console.print("\n[bold]Recommended Actions:[/bold]")
                    for i, action in enumerate(response.recommended_actions, 1):
                        console.print(f"{i}. {action}")
                
            except KeyboardInterrupt:
                console.print("\n[yellow]Goodbye! 👋[/yellow]")
                break
            except Exception as e:
                console.print(f"[red]Error: {str(e)}[/red]")
    
    def _show_help(self):
        """Show help information."""
        help_text = """
[bold]Available Commands:[/bold]

• [cyan]help[/cyan] - Show this help message
• [cyan]status[/cyan] - Show system status
• [cyan]quit[/cyan] - Exit the application

[bold]Example Questions:[/bold]

• "What are my rights regarding service charges?"
• "How do I complain about my housing association?"
• "Can you explain staircasing in shared ownership?"
• "What should I do about unreasonable ground rent?"
• "How do I challenge maintenance charges?"

[bold]Features:[/bold]

• Document analysis (upload lease agreements)
• Legislation research and updates
• Letter drafting assistance
• Staircasing calculations
• Personalized advice based on your lease terms
        """
        
        console.print(Panel(help_text, title="[blue]Help[/blue]"))
    
    async def _show_status(self):
        """Show system status."""
        status = await self.orchestrator.health_check()
        
        status_text = f"""
[bold]System Status:[/bold]

• Orchestrator: {status['orchestrator']}
• Model: {status['configuration']['model']}
• Debug Mode: {status['configuration']['debug_mode']}

[bold]Agent Status:[/bold]
"""
        
        for agent_name, agent_status in status['agents'].items():
            emoji = "✅" if agent_status == "healthy" else "❌"
            status_text += f"• {agent_name}: {emoji} {agent_status}\n"
        
        console.print(Panel(status_text, title="[blue]System Status[/blue]"))


@click.group()
@click.version_option(version=settings.version, prog_name="lease-sherpa")
def cli():
    """Lease Sherpa - AI-powered housing advisor for UK leasehold and shared ownership."""
    pass


@cli.command()
def interactive():
    """Start interactive question and answer mode."""
    cli_app = LeaseSherpaCLI()
    asyncio.run(cli_app.interactive_mode())


@cli.command()
@click.argument('file_path', type=click.Path(exists=True))
@click.option('--type', 'doc_type',
              type=click.Choice(['lease_agreement', 'shared_ownership_lease', 'service_charge_bill']),
              required=True,
              help='Type of document being analyzed')
def analyze(file_path: str, doc_type: str):
    """Analyze a lease document or related file."""
    
    async def _analyze_document():
        orchestrator = LeaseAdvisorOrchestrator()
        
        console.print(f"[blue]Analyzing document: {file_path}[/blue]")
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Processing document...", total=None)
            
            doc_type_enum = DocumentType(doc_type)
            result = await orchestrator.analyze_document(file_path, doc_type_enum)
        
        console.print(Panel(
            f"[bold]Document Summary:[/bold]\n{result.document.summary}\n\n"
            f"[bold]Key Insights:[/bold]\n" + "\n".join(f"• {insight}" for insight in result.key_insights),
            title=f"[green]Analysis Complete[/green]",
            border_style="green"
        ))
        
        if result.potential_issues:
            console.print("\n[bold red]Potential Issues:[/bold red]")
            for issue in result.potential_issues:
                console.print(f"⚠️  {issue}")
    
    asyncio.run(_analyze_document())


@cli.command()
@click.argument('question')
def ask(question: str):
    """Ask a quick question and get advice."""
    
    async def _ask_question():
        orchestrator = LeaseAdvisorOrchestrator()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Getting advice...", total=None)
            response = await orchestrator.get_quick_answer(question)
        
        console.print(Panel(response, title="[green]Quick Advice[/green]", border_style="green"))
    
    asyncio.run(_ask_question())


@cli.command()
@click.argument('topic')
def legislation(topic: str):
    """Research legislation on a specific housing topic."""
    
    async def _research_legislation():
        orchestrator = LeaseAdvisorOrchestrator()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Researching legislation...", total=None)
            
            query = UserQuery(
                query_type=QueryType.LEGISLATION_LOOKUP,
                question=f"Research current legislation on {topic}"
            )
            
            response = await orchestrator.process_user_query(query)
        
        console.print(Panel(
            response.response,
            title=f"[blue]Legislation Research: {topic}[/blue]",
            border_style="blue"
        ))
        
        if response.legislation_references:
            console.print("\n[bold]Relevant Legislation:[/bold]")
            for ref in response.legislation_references:
                console.print(f"📜 {ref.title}")
                if ref.url:
                    console.print(f"   🔗 {ref.url}")
                console.print(f"   📝 {ref.summary}\n")
    
    asyncio.run(_research_legislation())


@cli.command()
def status():
    """Show system status and health check."""
    
    async def _show_status():
        orchestrator = LeaseAdvisorOrchestrator()
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Checking system status...", total=None)
            
            health_status = await orchestrator.health_check()
            stats = await orchestrator.get_system_stats()
        
        # System health
        console.print("\n[bold blue]System Health:[/bold blue]")
        for component, status in health_status['agents'].items():
            emoji = "✅" if status == "healthy" else "❌"
            console.print(f"{emoji} {component}: {status}")
        
        # System stats  
        console.print(f"\n[bold blue]System Statistics:[/bold blue]")
        console.print(f"📊 Version: {stats['version']}")
        console.print(f"🤖 Model: {stats['configuration']['model_name']}")
        console.print(f"🗂️  Vector DB: {stats['configuration']['vector_db_path']}")
        console.print(f"📏 Chunk Size: {stats['configuration']['chunk_size']}")
    
    asyncio.run(_show_status())


@cli.command()
@click.option('--env-file', default='.env', help='Path to environment file')
def setup(env_file: str):
    """Set up Lease Sherpa configuration."""
    
    console.print("[bold blue]Lease Sherpa Setup[/bold blue]\n")
    
    # Check if .env file exists
    env_path = Path(env_file)
    
    if env_path.exists():
        console.print(f"[yellow]Environment file already exists: {env_file}[/yellow]")
        if not Prompt.ask("Overwrite?", choices=['y', 'n'], default='n') == 'y':
            return
    
    # Collect configuration
    console.print("Please provide the following configuration:")
    
    api_key = Prompt.ask("[cyan]OpenAI API Key[/cyan]", password=True)
    model_name = Prompt.ask("[cyan]Model Name[/cyan]", default="gpt-4-1106-preview")
    debug_mode = Prompt.ask("[cyan]Debug Mode[/cyan]", choices=['true', 'false'], default='false')
    
    # Write .env file
    env_content = f"""# Lease Sherpa Configuration
OPENAI_API_KEY={api_key}
MODEL_NAME={model_name}
DEBUG={debug_mode}
LOG_LEVEL=INFO

# Database Configuration  
VECTOR_DB_PATH=./data/vector_db
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# Application Settings
MAX_FILE_SIZE_MB=50
"""
    
    with open(env_file, 'w') as f:
        f.write(env_content)
    
    console.print(f"[green]✅ Configuration saved to {env_file}[/green]")
    console.print("\n[yellow]Next steps:[/yellow]")
    console.print("1. Run 'lease-sherpa interactive' to start asking questions")
    console.print("2. Use 'lease-sherpa analyze' to process lease documents")
    console.print("3. Try 'lease-sherpa ask \"your question\"' for quick advice")


def main():
    """Entry point for the CLI."""
    try:
        cli()
    except KeyboardInterrupt:
        console.print("\n[yellow]Goodbye! 👋[/yellow]")
        sys.exit(0)
    except Exception as e:
        console.print(f"[red]Error: {str(e)}[/red]")
        sys.exit(1)


if __name__ == '__main__':
    main()
