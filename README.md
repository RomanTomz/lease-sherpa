# Lease Sherpa 🏠🤖

An intelligent agentic AI system for UK leasehold and shared ownership advisory services. Lease Sherpa combines document analysis, legislation research, and expert knowledge to provide personalized housing advice.

## Features

- 📄 **Document Analysis**: Process lease agreements and extract key information
- ⚖️ **Legislation Research**: Stay up-to-date with current housing law
- 💬 **Intelligent Advisory**: Get personalized advice based on your specific situation
- ✉️ **Letter Drafting**: Generate formal correspondence to housing associations
- 📊 **Staircasing Advice**: Comprehensive shared ownership guidance and calculations
- 🔍 **RAG System**: Advanced document search and retrieval

## Architecture

Lease Sherpa uses [Pydantic AI](https://github.com/pydantic/pydantic-ai) as the agentic framework with multiple specialized agents:

- **DocumentAnalyzerAgent**: Processes lease documents and creates RAG embeddings
- **LegislationResearcherAgent**: Researches current housing legislation
- **AdvisoryAgent**: Provides personalized advice combining lease terms with legislation
- **LetterDrafterAgent**: Drafts formal letters using templates and context
- **StaircasingAdvisorAgent**: Specialized shared ownership and staircasing guidance

## Installation

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

```bash
# Clone the repository
git clone <repository-url>
cd lease-sherpa

# Install dependencies
uv sync

# Set up configuration (interactive setup)
uv run lease-sherpa setup

# Or create .env file manually
cp .env.example .env
# Edit .env with your OpenAI API key and preferences
```

### Environment Variables

Create a `.env` file with the following variables:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional (defaults provided)
MODEL_NAME=gpt-4-1106-preview
DEBUG=false
LOG_LEVEL=INFO
VECTOR_DB_PATH=./data/vector_db
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
MAX_FILE_SIZE_MB=50
```

## Usage

### Command Line Interface

```bash
# Interactive mode - chat with the system
uv run lease-sherpa interactive

# Analyze a lease document
uv run lease-sherpa analyze /path/to/lease.pdf --type lease_agreement

# Ask a quick question
uv run lease-sherpa ask "What are my rights regarding service charges?"

# Research legislation on a topic
uv run lease-sherpa legislation "ground rent reform"

# Check system status
uv run lease-sherpa status
```

### Python API

```python
import asyncio
from lease_sherpa import LeaseAdvisorOrchestrator
from lease_sherpa.models import UserQuery, QueryType, DocumentType

async def main():
    # Initialize the orchestrator
    orchestrator = LeaseAdvisorOrchestrator()
    
    # Analyze a document
    result = await orchestrator.analyze_document(
        "/path/to/lease.pdf", 
        DocumentType.LEASE_AGREEMENT
    )
    print(f"Document summary: {result.document.summary}")
    
    # Ask for advice
    query = UserQuery(
        query_type=QueryType.GENERAL_ADVICE,
        question="How do I challenge unreasonable service charges?",
        urgency="normal"
    )
    
    response = await orchestrator.process_user_query(query)
    print(f"Advice: {response.response}")
    print(f"Recommended actions: {response.recommended_actions}")

# Run the example
asyncio.run(main())
```

### Web Interface (Future)

A Streamlit web interface is planned for easier document upload and interaction.

## Project Structure

```
lease-sherpa/
├── src/lease_sherpa/
│   ├── __init__.py              # Main package exports
│   ├── agents/                  # Pydantic AI agents
│   │   ├── base.py             # Base agent class
│   │   ├── document_analyzer.py # Document processing agent
│   │   ├── legislation_researcher.py # Legal research agent
│   │   ├── advisory.py         # Main advisory agent
│   │   ├── letter_drafter.py   # Letter generation agent
│   │   └── staircasing_advisor.py # Shared ownership agent
│   ├── core/
│   │   ├── config.py           # Application configuration
│   │   └── orchestrator.py     # Main orchestrator
│   ├── models/                  # Pydantic models
│   │   └── __init__.py         # All data models
│   ├── services/                # Supporting services
│   │   ├── document_processor.py # Document extraction
│   │   ├── rag_service.py      # Vector embeddings & search
│   │   ├── legislation_service.py # Legal research
│   │   ├── template_service.py # Letter templates
│   │   └── valuation_service.py # Property valuations
│   ├── utils/                   # Utility functions
│   └── cli.py                  # Command line interface
├── data/                       # Data storage
│   ├── templates/              # Letter templates
│   ├── sample_leases/          # Example documents
│   └── vector_db/             # ChromaDB storage
├── tests/                      # Test suite
├── scripts/                    # Utility scripts
├── docs/                       # Documentation
├── pyproject.toml             # Project configuration
└── README.md                  # This file
```

## Key Components

### Agents

Each agent specializes in a specific domain:

- **DocumentAnalyzerAgent**: Uses OCR and NLP to extract structured data from lease documents
- **LegislationResearcherAgent**: Queries legislation databases and government sources
- **AdvisoryAgent**: Combines document analysis with legal research for personalized advice
- **LetterDrafterAgent**: Uses templates and legal knowledge to draft formal correspondence
- **StaircasingAdvisorAgent**: Provides calculations and strategic advice for shared ownership

### Services

Supporting services provide specialized functionality:

- **RAGService**: ChromaDB-based vector storage for document search and retrieval
- **DocumentProcessor**: Multi-format document processing (PDF, DOCX, TXT)
- **LegislationService**: Integration with UK legislation databases and government APIs
- **TemplateService**: Jinja2-based template engine for letter generation
- **ValuationService**: Property valuation and staircasing calculations

### Models

Comprehensive Pydantic models ensure type safety:

- Property and lease details
- Shared ownership terms
- User queries and responses
- Legislation references
- Letter requests and outputs
- Staircasing calculations

## Example Use Cases

### 1. Service Charge Dispute

```python
# User uploads service charge demand
# System analyzes document and lease terms
# Researches relevant legislation (Section 20 consultation requirements)
# Provides advice on challenging unreasonable charges
# Drafts formal complaint letter to management company
```

### 2. Staircasing Decision

```python
# User provides shared ownership details
# System calculates costs for different share increases
# Analyzes market conditions and timing
# Provides strategic recommendation
# Drafts staircasing request letter to housing association
```

### 3. Lease Extension Rights

```python
# System analyzes lease terms and remaining years
# Researches current legislation on lease extensions
# Calculates extension costs and rights under different acts
# Provides strategic advice on timing and approach
# Drafts formal notice to freeholder
```

## Development

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=lease_sherpa

# Run specific test file
uv run pytest tests/test_document_analyzer.py
```

### Code Quality

```bash
# Format code
uv run black src/

# Lint code
uv run ruff check src/

# Type checking
uv run mypy src/
```

### Adding New Features

1. Create new agent in `src/lease_sherpa/agents/`
2. Add supporting service in `src/lease_sherpa/services/`
3. Define models in `src/lease_sherpa/models/`
4. Update orchestrator to coordinate new functionality
5. Add CLI commands if needed
6. Write tests

## Data Sources

- **UK Legislation**: legislation.gov.uk API
- **Government Guidance**: gov.uk content
- **Tribunal Decisions**: Property tribunal databases
- **Property Data**: Rightmove/Zoopla APIs (with proper licenses)
- **Templates**: Legal precedents and standard forms

## Legal Disclaimer

Lease Sherpa provides general information and guidance only. It does not constitute legal advice. Users should:

- Verify all information independently
- Consult qualified legal professionals for complex matters
- Check current legislation and regulations
- Consider professional valuations for financial decisions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:

- Create an issue on GitHub
- Check the documentation in `/docs`
- Review example usage in `/scripts`

## Roadmap

- [ ] Web interface with Streamlit
- [ ] Integration with more data sources
- [ ] Advanced document parsing with ML models
- [ ] Multi-tenant support for professionals
- [ ] Mobile app for quick advice
- [ ] Integration with legal databases
- [ ] Automated letter sending via APIs