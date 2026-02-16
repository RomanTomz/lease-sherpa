# Lease Sherpa Architecture

This document describes the technical architecture of Lease Sherpa, an agentic AI system for UK housing advisory services.

## System Overview

Lease Sherpa uses a multi-agent architecture built on Pydantic AI, where specialized agents collaborate to provide comprehensive housing advice.

```mermaid
graph TB
    User[User Interface<br/>CLI / Web / API] --> Orchestrator[LeaseAdvisorOrchestrator]
    
    Orchestrator --> DocAgent[DocumentAnalyzerAgent]
    Orchestrator --> LegAgent[LegislationResearcherAgent] 
    Orchestrator --> AdvAgent[AdvisoryAgent]
    Orchestrator --> LetterAgent[LetterDrafterAgent]
    Orchestrator --> StairAgent[StaircasingAdvisorAgent]
    
    DocAgent --> RAG[RAGService<br/>ChromaDB]
    DocAgent --> DocProc[DocumentProcessor<br/>PDF/DOCX/TXT]
    
    LegAgent --> LegService[LegislationService<br/>Gov.uk APIs]
    
    LetterAgent --> Templates[TemplateService<br/>Jinja2 Templates]
    
    StairAgent --> Valuation[ValuationService<br/>Property APIs]
    
    AdvAgent --> RAG
    AdvAgent --> LegService
    
    RAG --> VectorDB[(Vector Database<br/>Document Embeddings)]
    
    subgraph "External APIs"
        GovUK[legislation.gov.uk]
        PropAPIs[Property APIs<br/>Rightmove/Zoopla]
    end
    
    LegService --> GovUK
    Valuation --> PropAPIs
    
    subgraph "Data Storage"
        VectorDB
        Templates
        SampleDocs[Sample Documents]
    end
```

## Agent Architecture

### Core Agents

Each agent inherits from `BaseLeaseAgent` and specializes in specific domains:

#### 1. DocumentAnalyzerAgent
- **Purpose**: Process lease documents and extract structured information
- **Capabilities**:
  - Multi-format document parsing (PDF, DOCX, TXT)
  - Property details extraction
  - Shared ownership terms identification
  - Key clause analysis
  - RAG system integration

#### 2. LegislationResearcherAgent
- **Purpose**: Research current UK housing legislation
- **Capabilities**:
  - Legislative database queries
  - Recent changes tracking
  - Tribunal case research
  - Guidance document retrieval
  - Relevance scoring

#### 3. AdvisoryAgent
- **Purpose**: Combine document analysis with legislation research for personalized advice
- **Capabilities**:
  - Contextual advice generation
  - Position strength evaluation
  - Cost-benefit analysis
  - Risk assessment
  - Action recommendations

#### 4. LetterDrafterAgent
- **Purpose**: Generate formal correspondence
- **Capabilities**:
  - Template-based letter generation
  - Legal reference formatting
  - Tone adaptation (formal/assertive/diplomatic)
  - Content validation
  - Multiple letter types (complaints, requests, notices)

#### 5. StaircasingAdvisorAgent
- **Purpose**: Specialized shared ownership and staircasing guidance
- **Capabilities**:
  - Financial calculations
  - Scenario comparison
  - Market timing advice
  - Strategy recommendations
  - Readiness assessment

## Service Layer

### Core Services

#### RAGService (Retrieval-Augmented Generation)
```python
# Vector-based document search and retrieval
- ChromaDB for embeddings storage
- OpenAI embeddings for semantic search
- Chunk-based document processing
- Metadata filtering and ranking
```

#### DocumentProcessor
```python
# Multi-format document processing
- pypdf for PDF extraction
- python-docx for Word documents
- Text cleaning and normalization
- Structured data extraction
```

#### LegislationService
```python
# Legal research and data retrieval
- legislation.gov.uk API integration
- Government guidance scraping
- Tribunal case databases
- Recent changes monitoring
```

#### TemplateService
```python
# Letter template management
- Jinja2 template engine
- Template validation
- Legal reference formatting
- Multi-format output (text/HTML/PDF)
```

#### ValuationService
```python
# Property valuation and financial calculations
- Market data APIs
- Staircasing cost calculations
- Scenario modeling
- Risk assessment
```

## Data Models

### Core Models (Pydantic)

```python
# Property and lease information
PropertyDetails
SharedOwnershipDetails
LeaseDocument

# User interactions
UserQuery
AdvisoryResponse
LegislationReference

# Letter generation
LetterRequest
GeneratedLetter

# Financial calculations
StaircasingCalculation
StaircasingAdvice
```

## Integration Points

### Input Sources
- **Documents**: PDF, DOCX, TXT lease agreements
- **User Queries**: Natural language questions and requests
- **External APIs**: Government and property data sources

### Output Formats
- **Advice**: Structured responses with references and actions
- **Letters**: Formatted correspondence ready for sending
- **Calculations**: Financial analysis and projections
- **Research**: Legislative summaries and recent changes

## Technology Stack

### AI Framework
- **Pydantic AI**: Agent orchestration and tool management
- **OpenAI GPT-4**: Language model for reasoning and generation
- **LangChain**: Additional text processing utilities

### Vector Database
- **ChromaDB**: Persistent vector storage
- **OpenAI Embeddings**: Text vectorization

### Document Processing
- **pypdf**: PDF text extraction
- **python-docx**: Word document processing
- **BeautifulSoup**: HTML parsing for web scraping

### Web Integration
- **httpx**: Async HTTP client
- **FastAPI**: API endpoints (future)
- **Streamlit**: Web interface (planned)

### Development Tools
- **uv**: Package management
- **pytest**: Testing framework
- **ruff**: Code linting
- **mypy**: Type checking

## Configuration Management

```python
# Environment-based configuration
class Settings(BaseModel):
    # API keys and external service configuration
    openai_api_key: str
    model_name: str = "gpt-4-1106-preview"
    
    # Processing parameters
    chunk_size: int = 1000
    chunk_overlap: int = 200
    
    # Storage paths
    vector_db_path: str = "./data/vector_db"
    templates_path: str = "./data/templates"
```

## Security Considerations

### Data Privacy
- No personal data stored in vectors without explicit consent
- Address anonymization in examples
- Secure API key management

### API Safety
- Rate limiting on external APIs
- Input validation and sanitization
- Error handling and graceful degradation

## Scalability Design

### Horizontal Scaling
- Stateless agent design
- Pluggable service architecture
- Database-agnostic storage layer

### Performance Optimization
- Async/await throughout
- Caching for frequent queries
- Batch processing for document analysis

## Extension Points

### Adding New Agents
1. Inherit from `BaseLeaseAgent`
2. Implement required methods
3. Register with orchestrator
4. Add CLI commands

### Custom Services
1. Create service class
2. Add to dependency injection
3. Configure in settings
4. Add tests and documentation

### External Integrations
1. Create adapter service
2. Add configuration options
3. Handle authentication
4. Implement error handling

## Monitoring and Observability

### Logging
- Structured logging with loguru
- Request/response tracing
- Error tracking and alerting

### Metrics
- Agent performance monitoring
- API usage tracking
- User interaction analytics

## Deployment Options

### Local Development
```bash
uv run lease-sherpa interactive
```

### API Service
```bash
uvicorn lease_sherpa.api:app --reload
```

### Docker Container
```dockerfile
FROM python:3.11-slim
# Container configuration for production deployment
```

This architecture provides a solid foundation for an intelligent housing advisory system while maintaining flexibility for future enhancements.