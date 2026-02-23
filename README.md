# Lease Sherpa 🏠🤖

An intelligent agentic AI system for UK leasehold and shared ownership advisory services. Lease Sherpa combines document analysis, legislation research, and expert knowledge to provide personalized housing advice with comprehensive case management and proper legal citations.

## Core Features

- 📄 **Document Analysis**: Process lease agreements and extract key information with structured data extraction
- ⚖️ **Legislation Research**: Stay up-to-date with current housing law with proper legal citations and sources
- 💬 **Intelligent Advisory**: Get personalized advice with confidence levels and trust scoring
- ✉️ **Letter Drafting**: Generate formal correspondence to housing associations with legal precedents
- 📊 **Staircasing Advice**: Comprehensive shared ownership guidance and calculations
- 🔍 **RAG System**: Advanced document search and retrieval with ChromaDB and OpenAI embeddings
- 📁 **Case Management**: Complete case lifecycle tracking from initial assessment to resolution
- 🎯 **Citation System**: Proper legal citations with sources, URLs, and relevance scoring
- 🔒 **Trust & Validation**: Confidence levels, domain-specific trust tests, and explicit source/mode controls

## Architecture

Lease Sherpa uses [Pydantic AI](https://github.com/pydantic/pydantic-ai) as the agentic framework with dependency injection architecture and multiple specialized agents:

- **DocumentAnalyzerAgent**: Processes lease documents and creates RAG embeddings with structured extraction
- **LegislationResearcherAgent**: Researches current housing legislation with proper citation tracking
- **AdvisoryAgent**: Provides personalized advice with confidence scoring and trust validation
- **LetterDrafterAgent**: Drafts formal letters using templates with legal precedent integration
- **StaircasingAdvisorAgent**: Specialized shared ownership guidance with financial modeling
- **Case tracking in orchestrator**: Lightweight in-memory case lifecycle tracking for intake and status updates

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
# Required - AI Operations
OPENAI_API_KEY=your_openai_api_key_here

# AI Configuration (Enhanced defaults)
MODEL_NAME=gpt-4o                   # Latest GPT-4 model with enhanced capabilities
TEMPERATURE=0.1                     # Low temperature for consistent legal advice
MAX_TOKENS=4000                     # Sufficient for detailed responses

# Trust & Validation
MIN_CONFIDENCE_THRESHOLD=0.6         # Minimum confidence for advice
CITATION_REQUIRED=true              # Require citations for legal advice
VALIDATION_ENABLED=true             # Enable domain-specific validation

# Vector Database (ChromaDB)
VECTOR_DB_PATH=./data/vector_db
EMBEDDING_MODEL=text-embedding-3-small  # OpenAI embedding model
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
OCR_ENABLED=false                 # Enable OCR fallback for scanned PDFs
OCR_LANGUAGE=eng                 # OCR language (Tesseract language code)
ALLOW_MOCK_LEGISLATION_DATA=false # Keep false in production for trustworthy legal sourcing

# Case Management
CASE_STORAGE_PATH=./data/cases      # Case data storage
EVIDENCE_PATH=./data/evidence       # Evidence file storage

# Processing & Storage
MAX_FILE_SIZE_MB=50
DEBUG=false
LOG_LEVEL=INFO
```

## Usage

### Command Line Interface

```bash
# Interactive mode - chat with the system
uv run lease-sherpa interactive

# Case Management
uv run lease-sherpa case create "Service charge dispute" --issue-type service_charge
uv run lease-sherpa case list
uv run lease-sherpa case update CASE-ID --status gathering_evidence
uv run lease-sherpa case add-evidence CASE-ID /path/to/document.pdf

# Document Analysis with Enhanced Processing
uv run lease-sherpa analyze /path/to/lease.pdf --type lease_agreement --extract-citations
uv run lease-sherpa analyze /path/to/service_charge.pdf --type service_charge_bill --confidence-check

# Advanced Advisory with Trust Scoring
uv run lease-sherpa ask "What are my rights regarding service charges?" --require-citations --min-confidence 0.8
uv run lease-sherpa advice "Challenge excessive service charges" --case-id CASE-ID

# Research with Proper Citations
uv run lease-sherpa legislation "ground rent reform" --include-sources --recent-changes
uv run lease-sherpa research "Section 20 consultation requirements" --format citations

# System Diagnostics
uv run lease-sherpa status
uv run lease-sherpa trust-test  # Run domain-specific validation tests
uv run lease-sherpa validate-config  # Check configuration and API keys
```

### Python API

```python
import asyncio
from lease_sherpa import LeaseAdvisorOrchestrator
from lease_sherpa.models import UserQuery, QueryType, DocumentType

async def main():
    # Initialize the orchestrator with enhanced configuration
    orchestrator = LeaseAdvisorOrchestrator()
    
    # Create a new case
    case = await orchestrator.create_case(
        title="Service Charge Dispute",
        issue_type=CaseIssueType.SERVICE_CHARGE,
        property_address="123 Example Street, London",
        issue_description="Excessive service charges without proper consultation",
        outcome_sought="Reduction of charges and proper consultation process"
    )
    print(f"Created case: {case.case_id}")
    
    # Analyze a document with citation extraction
    result = await orchestrator.analyze_document(
        "/path/to/lease.pdf",
        DocumentType.LEASE_AGREEMENT,
        case_id=case.case_id,
        extract_citations=True
    )
    print(f"Document summary: {result.document.summary}")
    print(f"Citations found: {len(result.citations)}")
    
    # Get advice with confidence scoring
    query = UserQuery(
        query_type=QueryType.GENERAL_ADVICE,
        question="How do I challenge unreasonable service charges?",
        case_id=case.case_id,
        require_citations=True,
        min_confidence=0.8
    )
    
    response = await orchestrator.get_cited_advisory(query)
    print(f"Advice: {response.advice}")
    print(f"Confidence: {response.confidence_level}")
    print(f"Citations: {len(response.citations)}")
    print(f"Recommended actions: {response.recommended_actions}")
    
    # Update case with findings
    await orchestrator.update_case_status(case.case_id, CaseStatus.FORMAL_COMPLAINT)
    
    # Add evidence to case
    evidence = await orchestrator.add_case_evidence(
        case.case_id,
        evidence_type="document",
        description="Original lease agreement",
        file_path="/path/to/lease.pdf"
    )

# Run the example
asyncio.run(main())
```

### Web Interface (Future)

A Streamlit web interface is planned for easier document upload and interaction.

## Project Structure

```
lease-sherpa/
├── src/lease_sherpa/
│   ├── __init__.py              # Main package exports with enhanced models
│   ├── agents/                  # Pydantic AI agents with dependency injection
│   │   ├── base.py             # Enhanced base agent with trust validation
│   │   ├── document_analyzer.py # Document processing with citation extraction
│   │   ├── legislation_researcher.py # Legal research with source tracking
│   │   ├── advisory.py         # Advisory agent with confidence scoring
│   │   ├── letter_drafter.py   # Letter generation with legal precedents
│   │   ├── staircasing_advisor.py # Shared ownership with financial modeling
│   │   └── case_manager.py     # Case lifecycle management agent
│   ├── core/
│   │   ├── config.py           # Enhanced configuration with fail-fast validation
│   │   └── orchestrator.py     # Dependency injection orchestrator with shared services
│   ├── models/                  # Enhanced Pydantic models
│   │   └── __init__.py         # All data models with citations and case management
│   ├── services/                # Enhanced supporting services
│   │   ├── document_processor.py # Multi-format extraction with metadata
│   │   ├── rag_service.py      # ChromaDB with explicit OpenAI embeddings
│   │   ├── legislation_service.py # Legal research with citation tracking
│   │   ├── template_service.py # Enhanced templates with legal precedents
│   │   ├── valuation_service.py # Advanced property valuations
│   │   ├── citation_service.py # Legal citation management and validation
│   │   └── case_service.py     # Case management and workflow orchestration
│   ├── utils/                   # Enhanced utilities with validation
│   ├── cli.py                  # Extended CLI with case management commands
│   └── tests/                  # Comprehensive test suite with trust validation
├── data/                       # Enhanced data storage
│   ├── templates/              # Letter templates with legal precedents
│   ├── sample_leases/          # Example documents with annotations
│   ├── vector_db/             # ChromaDB storage with OpenAI embeddings
│   ├── cases/                 # Case management data storage
│   ├── evidence/              # Case evidence and document storage
│   └── citations/             # Legal citation database and cache
├── tests/                      # Comprehensive test suite
│   ├── unit/                  # Unit tests for all components
│   ├── integration/           # Integration tests for workflows
│   ├── trust/                 # Domain-specific trust and validation tests
│   └── fixtures/              # Test data and mock documents
├── scripts/                    # Enhanced utility scripts
│   ├── setup.py              # Environment and database initialization
│   ├── trust_validation.py   # Trust testing and validation scripts
│   └── citation_import.py     # Legal citation database population
├── docs/                       # Comprehensive documentation
│   ├── ARCHITECTURE.md        # Technical architecture with enhancements
│   ├── QUICKSTART.md         # User guide with case management examples
│   ├── API.md                # Complete API documentation
│   └── TROUBLESHOOTING.md    # Common issues and solutions
├── pyproject.toml             # Enhanced project configuration with all dependencies
├── CONVERSATION_HISTORY.md    # Development conversation tracking
└── README.md                  # This comprehensive overview
```

## Key Components

### Enhanced Agents

Each agent specializes in a specific domain with advanced capabilities:

- **DocumentAnalyzerAgent**: Advanced OCR and NLP with structured data extraction, citation discovery, and metadata enrichment
- **LegislationResearcherAgent**: Government database integration with source tracking, relevance scoring, and change monitoring
- **AdvisoryAgent**: Context-aware advice with confidence scoring, trust validation, and risk assessment
- **LetterDrafterAgent**: Template-driven generation with legal precedent integration and formal tone management
- **StaircasingAdvisorAgent**: Financial modeling with market analysis, scenario planning, and strategic timing advice
- **CaseManagerAgent**: Complete case lifecycle management with evidence tracking, status progression, and outcome monitoring

### Core Services

Enhanced supporting services provide specialized functionality:

- **RAGService**: ChromaDB-based vector storage with explicit OpenAI embeddings (text-embedding-3-small) for semantic search
- **DocumentProcessor**: Multi-format processing with metadata extraction, citation discovery, and structured content parsing
- **LegislationService**: UK legislation database integration with proper source attribution and change tracking
- **TemplateService**: Jinja2-based templates with legal precedent integration and context-aware customization
- **ValuationService**: Advanced property valuation with market data integration and scenario modeling
- **CitationService**: Legal citation management with source validation, URL verification, and relevance scoring
- **CaseService**: Complete case workflow orchestration with evidence management and progress tracking

### Enhanced Models

Comprehensive Pydantic models with advanced validation:

- **Property and lease details** with enhanced validation and structured extraction
- **Case management models**: Case, CaseEvidence, CaseAction with complete lifecycle tracking
- **Legal citation models**: LegalCitation with source attribution, URLs, and relevance scoring
- **User queries and responses** with confidence levels and trust validation
- **Cited advisory responses** with proper legal references and disclaimer management
- **Enhanced legislation references** with source tracking and change monitoring
- **Letter requests and outputs** with template integration and legal precedent support
- **Advanced staircasing calculations** with scenario modeling and strategic recommendations

## Example Use Cases

### 1. Service Charge Dispute with Case Management

```python
# Complete workflow with case tracking and citations
case = await orchestrator.create_case(
    title="Excessive Service Charges",
    issue_type=CaseIssueType.SERVICE_CHARGE,
    property_address="Flat 12, Riverside Court, London",
    issue_description="Service charges increased 60% without Section 20 consultation",
    outcome_sought="Charge reduction and proper consultation process"
)

# Analyze service charge demand with citation extraction
analysis = await orchestrator.analyze_document(
    "service_charge_demand_2024.pdf", 
    DocumentType.SERVICE_CHARGE_BILL,
    case_id=case.case_id,
    extract_citations=True
)

# Research relevant legislation with proper sources
legislation = await orchestrator.research_legislation(
    "Section 20 consultation requirements",
    include_sources=True
)

# Get comprehensive advice with confidence scoring
advice = await orchestrator.get_cited_advisory(
    UserQuery(
        question="Challenge excessive service charges without consultation",
        case_id=case.case_id,
        require_citations=True,
        min_confidence=0.8
    )
)

# Draft formal complaint letter with legal precedents
letter = await orchestrator.draft_letter(
    LetterRequest(
        letter_type=LetterType.COMPLAINT,
        recipient="Management Company",
        case_id=case.case_id,
        include_citations=True
    )
)
```

### 2. Staircasing Decision with Financial Modeling

```python
# Comprehensive shared ownership analysis
staircasing = await orchestrator.analyze_staircasing_opportunity(
    current_share=40,
    property_value=350000,
    target_shares=[60, 80, 100],
    financial_situation={
        "income": 65000,
        "savings": 25000,
        "mortgage_capacity": 200000
    }
)

# Market timing analysis with confidence levels
market_advice = await orchestrator.get_market_timing_advice(
    property_type="shared_ownership_flat",
    location="London_Zone_3",
    confidence_required=True
)

# Strategic recommendation with risk assessment
recommendation = await orchestrator.get_staircasing_strategy(
    staircasing_analysis=staircasing,
    market_conditions=market_advice,
    user_priorities=["reduce_rent", "build_equity"]
)
```

### 3. Lease Extension Rights with Citation Tracking

```python
# Comprehensive lease analysis
lease_analysis = await orchestrator.analyze_lease_extension_rights(
    remaining_years=75,
    property_value=400000,
    ground_rent=250,
    lease_terms_extracted=True
)

# Legal research with proper citations
legislation = await orchestrator.research_legislation(
    "Leasehold Reform Act lease extension rights",
    recent_changes=True,
    include_tribunal_cases=True
)

# Calculate costs with multiple scenarios
cost_analysis = await orchestrator.calculate_extension_costs(
    remaining_years=75,
    property_value=400000,
    ground_rent=250,
    scenarios=["statutory_route", "voluntary_agreement"]
)

# Draft formal notice with legal precedents
notice = await orchestrator.draft_lease_extension_notice(
    cost_analysis=cost_analysis,
    legal_citations=legislation.citations,
    formal_tone=True
)
```

## Development

### Enhanced Testing

```bash
# Comprehensive test suite
uv run pytest
# or local python invocation
PYTHONPATH=src pytest

# Test with coverage analysis
uv run pytest --cov=lease_sherpa --cov-report=html

# Domain-specific trust tests
uv run pytest tests/trust/ -v

# Integration tests with real scenarios
uv run pytest tests/integration/ -v

# Run specific test categories
uv run pytest tests/test_document_analyzer.py -k "citation_extraction"
uv run pytest tests/test_case_management.py -k "workflow"
```

### Code Quality & Validation

```bash
# Format code with enhanced rules
uv run black src/ --line-length 100

# Comprehensive linting
uv run ruff check src/ --fix

# Type checking with strict mode
uv run mypy src/ --strict

# Trust and validation tests
uv run python scripts/trust_validation.py

# Configuration validation
uv run lease-sherpa validate-config
```

### Enhanced Development Workflow

1. **Create new enhanced agent** in `src/lease_sherpa/agents/`
2. **Add supporting service** in `src/lease_sherpa/services/` with proper citations
3. **Define models** in `src/lease_sherpa/models/` with validation
4. **Update orchestrator** for dependency injection and coordination
5. **Add CLI commands** with case management integration
6. **Write comprehensive tests** including trust validation
7. **Update documentation** with usage examples and architectural notes

## Enhanced Data Sources

- **UK Legislation**: legislation.gov.uk API with proper citation tracking and change monitoring
- **Government Guidance**: gov.uk content with source attribution and relevance scoring
- **Tribunal Decisions**: Property tribunal databases with case law integration and precedent analysis
- **Property Data**: Rightmove/Zoopla APIs (with proper licenses) for market valuations and trends
- **Legal Templates**: Precedent-based templates with professional legal formatting
- **Citation Database**: Comprehensive legal citation management with source validation
- **Case Law Database**: Tribunal and court decisions with searchable precedents
- **Market Data**: Real-time property valuations and staircasing calculations

## Enhanced Legal Disclaimer

Lease Sherpa provides AI-generated information and guidance for educational purposes only. **This does not constitute legal advice.** Users must:

- ✅ **Verify all information independently** through qualified legal professionals
- ✅ **Check current legislation** as laws change frequently
- ✅ **Validate citations and sources** provided by the system
- ✅ **Consider professional valuations** for significant financial decisions
- ✅ **Understand confidence levels** and trust scores in all advice
- ✅ **Seek qualified legal advice** for complex matters and formal proceedings
- ✅ **Review case management data** for accuracy and completeness

**Confidence & Trust**: The system provides confidence levels and trust scores for all advice. Lower confidence recommendations should be independently verified. High-stakes decisions should always involve qualified professionals.

**Data-source integrity**: By default, mock legislation datasets are disabled. If enabled for demos/testing, outputs should be treated as non-authoritative.

**Data Privacy**: Case data and evidence files are stored locally. No personal information is transmitted to external services without explicit consent.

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

## Enhanced Roadmap

### Phase 1: Core Enhancements ✅ COMPLETED
- [x] **Citation System**: Proper legal citations with source attribution
- [x] **Case Management**: Complete lifecycle tracking from intake to resolution
- [x] **Trust Validation**: Confidence scoring and domain-specific trust tests
- [x] **Enhanced Configuration**: Fail-fast validation and updated model defaults
- [x] **Dependency Injection**: Shared services architecture with ChromaDB fixes

### Phase 2: Advanced Features (In Progress)
- [ ] **Web Interface**: Streamlit application with case management dashboard
- [ ] **Advanced Analytics**: Case outcome analysis and success prediction
- [ ] **Integration APIs**: Third-party legal database integration
- [ ] **Mobile Support**: Responsive web interface for mobile devices
- [ ] **Automated Workflows**: Scheduled case reviews and deadline tracking

### Phase 3: Professional Features (Planned)
- [ ] **Multi-tenant Support**: Professional solicitor and advisor portals
- [ ] **Advanced ML Models**: Custom fine-tuned models for UK housing law
- [ ] **API Integrations**: Court filing systems and legal database connections
- [ ] **Compliance Tools**: GDPR compliance and legal audit trails
- [ ] **Enterprise Security**: Enhanced security for professional use

### Phase 4: Ecosystem (Future)
- [ ] **Mobile App**: Native iOS/Android applications
- [ ] **Legal Network**: Integration with qualified legal professionals
- [ ] **Market Intelligence**: Advanced property market analysis and predictions
- [ ] **International Support**: Extension to other common law jurisdictions