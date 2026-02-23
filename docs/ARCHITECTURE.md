# Lease Sherpa Enhanced Architecture

This document describes the enhanced technical architecture of Lease Sherpa, an advanced agentic AI system for UK housing advisory services with comprehensive case management, citation tracking, and trust validation.

## Implementation Status (Current Repository)

The architecture below includes both implemented components and planned extensions.
In the current codebase:
- Implemented: `DocumentAnalyzerAgent`, `LegislationResearcherAgent`, `AdvisoryAgent`, `LetterDrafterAgent`, `StaircasingAdvisorAgent`, `RAGService`, `DocumentProcessor`, `LegislationService`, `TemplateService`, `ValuationService`, and in-memory case tracking in the orchestrator.
- Planned/not yet implemented as standalone services: dedicated `CaseService`, `CitationService`, and `CaseManagerAgent`.

For production trustworthiness, keep `ALLOW_MOCK_LEGISLATION_DATA=false` so only live-retrieved legal sources are used.

## Enhanced System Overview

Lease Sherpa uses a multi-agent architecture built on Pydantic AI with dependency injection, where specialized agents collaborate through a shared services layer to provide comprehensive housing advice with proper legal citations and complete case lifecycle management.

```mermaid
graph TB
    User[User Interface<br/>CLI / Web / API] --> Orchestrator[Enhanced LeaseAdvisorOrchestrator<br/>Dependency Injection]
    
    Orchestrator --> SharedServices[Shared Services Layer]
    
    SharedServices --> DocAgent[DocumentAnalyzerAgent<br/>Citation Extraction]
    SharedServices --> LegAgent[LegislationResearcherAgent<br/>Source Tracking] 
    SharedServices --> AdvAgent[AdvisoryAgent<br/>Trust Validation]
    SharedServices --> LetterAgent[LetterDrafterAgent<br/>Legal Precedents]
    SharedServices --> StairAgent[StaircasingAdvisorAgent<br/>Financial Modeling]
    SharedServices --> CaseAgent[CaseManagerAgent<br/>Lifecycle Management]
    
    SharedServices --> RAG[Enhanced RAGService<br/>ChromaDB + OpenAI]
    SharedServices --> DocProc[DocumentProcessor<br/>Multi-format + Metadata]
    SharedServices --> CitationSvc[CitationService<br/>Legal Source Validation]
    SharedServices --> CaseSvc[CaseService<br/>Workflow Orchestration]
    
    DocAgent --> RAG
    DocAgent --> DocProc
    DocAgent --> CitationSvc
    
    LegAgent --> LegService[Enhanced LegislationService<br/>Gov.uk APIs + Citations]
    LegAgent --> CitationSvc
    
    LetterAgent --> Templates[Enhanced TemplateService<br/>Legal Precedents + Citations]
    LetterAgent --> CitationSvc
    
    StairAgent --> Valuation[Enhanced ValuationService<br/>Market Data + Scenarios]
    
    AdvAgent --> RAG
    AdvAgent --> LegService
    AdvAgent --> CitationSvc
    AdvAgent --> TrustValidation[Trust Validation System]
    
    CaseAgent --> CaseSvc
    CaseAgent --> EvidenceStorage[Evidence Management]
    
    RAG --> VectorDB[(Enhanced Vector Database<br/>ChromaDB + OpenAI Embeddings)]
    CitationSvc --> CitationDB[(Citation Database<br/>Legal Sources + Validation)]
    CaseSvc --> CaseDB[(Case Management Database<br/>Lifecycle + Evidence)]
    
    subgraph "External APIs with Enhanced Integration"
        GovUK[legislation.gov.uk<br/>Citation Tracking]
        TribunalDB[Property Tribunal DB<br/>Precedent Analysis]
        PropAPIs[Property APIs<br/>Market Data + Valuations]
    end
    
    LegService --> GovUK
    LegService --> TribunalDB
    Valuation --> PropAPIs
    
    subgraph "Enhanced Data Storage"
        VectorDB
        CitationDB
        CaseDB
        Templates
        EvidenceStorage
        SampleDocs[Annotated Sample Documents]
    end
```

## Enhanced Agent Architecture

### Core Principles
- **Dependency Injection**: All agents receive shared services through constructor injection
- **Trust Validation**: Domain-specific validation ensures advice reliability
- **Citation Tracking**: Proper legal source attribution throughout the system
- **Case Awareness**: All agents can access and update case context
- **Confidence Scoring**: Quantified trust levels for all outputs

### Enhanced Core Agents

All agents inherit from `BaseLeaseAgent` with enhanced capabilities:

#### 1. DocumentAnalyzerAgent (Enhanced)
- **Purpose**: Advanced document processing with structured data extraction and citation discovery
- **Enhanced Capabilities**:
  - Multi-format parsing with metadata enrichment
  - Automatic legal citation extraction and validation
  - Structured property and lease term extraction
  - Case association and evidence management
  - Confidence scoring for extracted information
  - Integration with citation validation service

#### 2. LegislationResearcherAgent (Enhanced)
- **Purpose**: Comprehensive UK housing law research with proper source tracking
- **Enhanced Capabilities**:
  - Government database queries with citation metadata
  - Recent legislative change monitoring and alerts
  - Tribunal case research with precedent analysis
  - Source validation and URL verification
  - Relevance scoring and confidence assessment
  - Citation cross-referencing and validation

#### 3. AdvisoryAgent (Enhanced)
- **Purpose**: Context-aware legal advice with trust validation and confidence scoring
- **Enhanced Capabilities**:
  - Case-aware personalized advice generation
  - Confidence scoring and trust validation
  - Risk assessment and position strength evaluation
  - Multi-source evidence synthesis
  - Legal precedent integration
  - Disclaimer and limitation management

#### 4. LetterDrafterAgent (Enhanced)
- **Purpose**: Professional correspondence with legal precedent integration
- **Enhanced Capabilities**:
  - Template-driven generation with legal citations
  - Precedent integration and case law references
  - Tone adaptation with professional formatting
  - Content validation against legal standards
  - Multiple letter types with specialized templates
  - Citation formatting and source attribution

#### 5. StaircasingAdvisorAgent (Enhanced)
- **Purpose**: Advanced shared ownership guidance with financial modeling
- **Enhanced Capabilities**:
  - Multi-scenario financial calculations and modeling
  - Market timing analysis with confidence intervals
  - Strategic recommendation with risk assessment
  - Readiness assessment with personalized timelines
  - Stress testing and sensitivity analysis
  - Integration with property valuation services

#### 6. CaseManagerAgent (New)
- **Purpose**: Complete case lifecycle management and workflow orchestration
- **Core Capabilities**:
  - Case creation, tracking, and status management
  - Evidence collection and organization
  - Timeline management and deadline tracking
  - Outcome prediction and success assessment
  - Integration with all other agents for case-aware operations
  - Automated workflow progression and notifications

## Enhanced Service Layer

### Dependency Injection Architecture
All services are initialized once in the orchestrator and shared across agents, ensuring:
- **Resource Efficiency**: Single database connections and API clients
- **Consistency**: Shared configuration and state management
- **Reliability**: Centralized error handling and retry logic
- **Observability**: Unified logging and monitoring

### Enhanced Core Services

#### RAGService (Advanced Vector Operations)
```python
# Enhanced ChromaDB integration with explicit OpenAI embeddings
class RAGService:
    def __init__(self, embedding_model="text-embedding-3-small"):
        # Explicit OpenAI embedding function configuration
        self.embedding_function = OpenAIEmbeddingFunction(
            model_name=embedding_model,
            api_key=settings.openai_api_key
        )
        # Advanced features:
        - Metadata filtering and hybrid search
        - Citation-aware document storage
        - Case-based document organization
        - Confidence scoring for retrievals
        - Multi-modal document handling
```

#### CitationService (New) - Legal Source Management
```python
# Comprehensive legal citation management
class CitationService:
    capabilities = [
        "Source validation and URL verification",
        "Citation formatting and standardization", 
        "Relevance scoring and ranking",
        "Cross-referencing and duplicate detection",
        "Change monitoring and update tracking",
        "Precedent analysis and case law integration"
    ]
```

#### CaseService (New) - Workflow Orchestration
```python
# Complete case lifecycle management
class CaseService:
    features = [
        "Case creation and metadata management",
        "Evidence collection and organization",
        "Status tracking and workflow progression",
        "Timeline management and deadline alerts",
        "Outcome prediction and success assessment",
        "Integration with all system components"
    ]
```

#### DocumentProcessor (Enhanced)
```python
# Advanced multi-format processing with metadata enrichment
features = [
    "PDF text extraction with layout preservation",
    "Word document processing with style retention", 
    "Text cleaning and normalization with legal formatting",
    "Structured data extraction with confidence scoring",
    "Automatic citation discovery and validation",
    "Metadata enrichment and case association"
]
```

#### LegislationService (Enhanced)
```python
# Comprehensive legal research with source tracking
features = [
    "legislation.gov.uk API integration with rate limiting",
    "Government guidance scraping with change detection",
    "Tribunal case database queries with precedent analysis",
    "Recent changes monitoring with notification system",
    "Citation metadata extraction and validation",
    "Cross-jurisdictional research capabilities"
]
```

#### TemplateService (Enhanced)
```python
# Advanced template management with legal precedent integration
features = [
    "Jinja2 template engine with legal formatting",
    "Template validation against legal standards",
    "Legal reference formatting and citation integration",
    "Multi-format output (text/HTML/PDF) generation",
    "Precedent integration with case law references",
    "Dynamic content adaptation based on case context"
]
```

#### ValuationService (Enhanced)
```python
# Advanced property valuation with scenario modeling
features = [
    "Market data APIs with real-time integration",
    "Staircasing cost calculations with sensitivity analysis",
    "Multi-scenario modeling with confidence intervals",
    "Risk assessment and stress testing",
    "Market timing analysis with predictive modeling",
    "Integration with financial planning tools"
]
```

## Enhanced Data Models

### Enhanced Core Models (Pydantic v2)

```python
# Enhanced property and lease information with validation
class PropertyDetails(BaseModel):
    # Standard fields with enhanced validation
    property_type: PropertyType
    tenure_type: TenureType  
    address: str = Field(..., min_length=10)
    
    # Enhanced metadata fields
    metadata_confidence: float = Field(ge=0.0, le=1.0)
    extraction_source: Optional[str] = None
    last_validated: datetime = Field(default_factory=datetime.now)

class EnhancedLeaseDocument(BaseModel):
    # Core document information
    document_id: str
    file_path: str
    document_type: DocumentType
    
    # Enhanced extraction results
    extracted_clauses: List[LeaseClause] = Field(default_factory=list)
    discovered_citations: List[LegalCitation] = Field(default_factory=list)
    confidence_scores: Dict[str, float] = Field(default_factory=dict)
    
    # Case association
    case_id: Optional[str] = None
    evidence_category: Optional[str] = None

# Enhanced user interactions with trust validation
class EnhancedUserQuery(BaseModel):
    query_type: QueryType
    question: str = Field(..., min_length=5)
    
    # Case management integration
    case_id: Optional[str] = None
    
    # Trust and citation requirements
    require_citations: bool = False
    min_confidence: float = Field(default=0.6, ge=0.0, le=1.0)
    
    # Context enhancement
    urgency: str = "normal"
    background_context: Optional[str] = None

class CitedAdvisoryResponse(BaseModel):
    # Core advice with enhanced validation
    advice: str = Field(..., min_length=50)
    
    # Citation and trust information
    citations: List[LegalCitation] = Field(default_factory=list)
    confidence_level: Literal["high", "medium", "low"] = "medium"
    
    # Enhanced guidance
    limitations: List[str] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)
    
    # Case management integration
    case_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
```

### Case Management Models (New)

```python
class CaseIssueType(str, Enum):
    SERVICE_CHARGE = "service_charge"
    REPAIRS_MAINTENANCE = "repairs_maintenance"  
    NOISE_NUISANCE = "noise_nuisance"
    MAJOR_WORKS = "major_works"
    GROUND_RENT = "ground_rent"
    STAIRCASING = "staircasing"
    LEASE_EXTENSION = "lease_extension"
    RIGHT_TO_MANAGE = "right_to_manage"
    DISPUTE_RESOLUTION = "dispute_resolution"
    OTHER = "other"

class Case(BaseModel):
    """Complete case management model with lifecycle tracking."""
    case_id: str = Field(default_factory=lambda: f"case_{datetime.now().timestamp()}")
    title: str
    issue_type: CaseIssueType
    status: CaseStatus = CaseStatus.INITIAL_ASSESSMENT
    
    # Property and parties
    property_address: str
    landlord_name: Optional[str] = None
    managing_agent: Optional[str] = None
    
    # Issue details with validation
    issue_description: str = Field(..., min_length=20)
    outcome_sought: str = Field(..., min_length=10)
    estimated_value: Optional[Decimal] = None
    
    # Case progression with evidence tracking
    evidence_list: List[CaseEvidence] = Field(default_factory=list)
    actions_taken: List[CaseAction] = Field(default_factory=list)
    
    # Timeline and outcome tracking
    created_at: datetime = Field(default_factory=datetime.now)
    last_updated: datetime = Field(default_factory=datetime.now)
    target_resolution_date: Optional[date] = None
    actual_resolution_date: Optional[date] = None

class LegalCitation(BaseModel):
    """Enhanced legal citation with comprehensive source tracking."""
    source_type: Literal["legislation", "case_law", "guidance", "regulation"]
    title: str = Field(..., min_length=5)
    section: Optional[str] = None
    url: str = Field(..., regex=r'^https?://')
    
    # Enhanced metadata
    date_accessed: datetime = Field(default_factory=datetime.now)
    relevance_score: Optional[float] = Field(default=None, ge=0.0, le=1.0)
    quoted_text: Optional[str] = None
    
    # Validation and verification
    url_verified: bool = False
    last_validated: Optional[datetime] = None
    validation_status: Optional[str] = None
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

## Enhanced Technology Stack

### AI Framework (Enhanced)
- **Pydantic AI 1.59.0+**: Advanced agent orchestration with dependency injection
- **OpenAI GPT-4o**: Latest model with enhanced reasoning capabilities (default)
- **OpenAI Embeddings**: text-embedding-3-small for semantic search
- **LangChain Community**: Additional text processing and integration utilities

### Vector Database (Enhanced)
- **ChromaDB 1.5.0+**: Persistent vector storage with explicit embedding configuration
- **OpenAI Integration**: Direct embedding function integration for consistency
- **Metadata Support**: Enhanced filtering and case association
- **Hybrid Search**: Combining semantic and keyword-based retrieval

### Document Processing (Enhanced)
- **pypdf 6.7.0+**: Advanced PDF text extraction with layout preservation
- **python-docx 1.2.0+**: Word document processing with style retention
- **BeautifulSoup4 4.14.3+**: HTML parsing for web scraping with enhanced cleaning
- **tiktoken 0.12.0+**: Token counting and text chunking optimization

### Web Integration (Enhanced)
- **httpx 0.28.1+**: Async HTTP client with connection pooling and retry logic
- **FastAPI 0.121.0+**: High-performance API endpoints for integration
- **Streamlit 1.54.0+**: Enhanced web interface with case management dashboard
- **Rich 14.0.0+**: Advanced terminal UI with progress bars and formatting

### Development Tools (Enhanced)
- **uv**: Ultra-fast package management and dependency resolution
- **pytest 9.0.2+**: Comprehensive testing framework with fixtures and mocks
- **ruff**: Lightning-fast Python linter with enhanced rule sets
- **mypy**: Static type checking with strict mode configuration
- **black**: Code formatting with consistent style enforcement

### Database & Storage (Enhanced)
- **ChromaDB**: Vector embeddings with OpenAI integration
- **SQLite**: Case management and citation database (embedded)
- **File System**: Evidence storage with metadata and organization
- **JSON**: Configuration and structured data interchange

## Enhanced Configuration Management

```python
# Enhanced environment-based configuration with fail-fast validation
class EnhancedSettings(BaseModel):
    # API keys and external service configuration with validation
    openai_api_key: str = Field(..., min_length=20, regex=r'^sk-')
    model_name: str = Field(default="gpt-4o")  # Updated default to latest model
    temperature: float = Field(default=0.1, ge=0.0, le=2.0)
    
    # Trust and validation settings
    min_confidence_threshold: float = Field(default=0.6, ge=0.0, le=1.0)
    citation_required: bool = Field(default=True)
    validation_enabled: bool = Field(default=True)
    
    # Enhanced processing parameters
    chunk_size: int = Field(default=1000, ge=100, le=4000)
    chunk_overlap: int = Field(default=200, ge=0, le=500)
    extract_citations: bool = Field(default=True)
    
    # Vector database configuration (ChromaDB)
    vector_db_path: str = Field(default="./data/vector_db")
    embedding_model: str = Field(default="text-embedding-3-small")
    
    # Case management configuration
    case_storage_path: str = Field(default="./data/cases")
    evidence_path: str = Field(default="./data/evidence")
    auto_case_id: bool = Field(default=True)
    
    # Enhanced storage paths
    templates_path: str = Field(default="./data/templates")
    citation_db_path: str = Field(default="./data/citations")
    output_path: str = Field(default="./output")
    backup_enabled: bool = Field(default=True)
    
    @field_validator('openai_api_key')
    @classmethod
    def validate_api_key(cls, v: str) -> str:
        """Fail-fast validation for OpenAI API key format."""
        if not v.startswith('sk-') or len(v) < 20:
            raise ValueError('Invalid OpenAI API key format')
        return v
    
    def validate_for_ai_operations(self) -> None:
        """Comprehensive validation for AI operations readiness."""
        # Test API connectivity, database access, and required directories
        pass
```

## Enhanced Security Considerations

### Data Privacy & Protection
- **Local Processing**: All case data and evidence stored locally by default
- **Anonymization**: Automatic address and personal identifier anonymization in examples
- **Secure API Management**: Environment-based API key storage with validation
- **Evidence Encryption**: Optional encryption for sensitive case evidence
- **Access Controls**: File-system based permissions for case and evidence data

### AI Safety & Reliability
- **Confidence Scoring**: All advice includes reliability indicators
- **Citation Validation**: Automatic verification of legal sources and URLs
- **Trust Testing**: Domain-specific validation tests for advice quality
- **Fallback Mechanisms**: Graceful degradation when external services unavailable
- **Rate Limiting**: Built-in rate limiting for external API calls
- **Input Validation**: Comprehensive sanitization and validation of user inputs

### Legal & Compliance
- **Disclaimer Management**: Automatic legal disclaimers on all advice
- **Audit Trails**: Complete logging of case actions and decisions
- **Data Retention**: Configurable retention policies for case and evidence data
- **Professional Standards**: Advice validated against legal professional standards
- **Jurisdiction Awareness**: UK-specific legal framework validation

## Enhanced Scalability Design

### Horizontal Scaling Architecture
- **Stateless Agent Design**: Agents can be distributed across multiple processes
- **Shared Services Layer**: Centralized services with connection pooling
- **Database-Agnostic Storage**: Pluggable storage backends for different scales
- **API-First Design**: RESTful APIs for integration and scaling
- **Container Support**: Docker-ready configuration for deployment scaling

### Performance Optimization
- **Async/Await Throughout**: Non-blocking operations for all I/O
- **Intelligent Caching**: Multi-level caching for frequent queries and citations
- **Batch Processing**: Efficient batch document analysis and processing
- **Connection Pooling**: Optimized database and API connection management
- **Lazy Loading**: On-demand loading of large datasets and models

## Enhanced Extension Points

### Adding New Enhanced Agents
1. **Inherit from BaseLeaseAgent** with trust validation support
2. **Implement required methods** with confidence scoring
3. **Register with orchestrator** using dependency injection
4. **Add CLI commands** with case management integration
5. **Include trust tests** for domain-specific validation
6. **Update documentation** with usage examples and capabilities

### Custom Enhanced Services
1. **Create service class** with proper interface adherence
2. **Add to dependency injection** in orchestrator configuration
3. **Configure in enhanced settings** with validation
4. **Handle authentication** and error scenarios gracefully
5. **Add comprehensive tests** including integration and trust validation
6. **Document API** and usage patterns extensively

### External Integration Enhancement
1. **Create adapter service** with retry logic and error handling
2. **Add configuration options** with validation and defaults
3. **Handle authentication** securely with credential management
4. **Implement circuit breakers** for reliability
5. **Add monitoring** and observability hooks
6. **Validate integration** with comprehensive test coverage

## Enhanced Monitoring and Observability

### Comprehensive Logging
- **Structured Logging**: JSON-formatted logs with loguru integration
- **Request/Response Tracing**: Complete audit trail for all operations
- **Error Tracking**: Detailed error context and stack traces
- **Performance Monitoring**: Request timing and resource usage tracking
- **Case Activity Logging**: Complete case lifecycle event tracking

### Advanced Metrics
- **Agent Performance**: Response times, accuracy, and confidence distributions
- **API Usage Tracking**: Rate limiting, quota usage, and cost monitoring
- **User Interaction Analytics**: Usage patterns and feature adoption
- **Trust Metrics**: Confidence score distributions and validation results
- **System Health**: Database performance, storage usage, and availability

### Alerting & Notifications
- **Configuration Validation**: Alerts for configuration issues and API problems
- **Trust Threshold Breaches**: Notifications when confidence falls below thresholds
- **Case Deadline Tracking**: Automated reminders for case milestones
- **System Health Monitoring**: Alerts for performance degradation or failures

## Enhanced Deployment Options

### Local Development (Enhanced)
```bash
# Interactive mode with enhanced features
uv run lease-sherpa interactive --case-id CASE-123

# Case management workflow
uv run lease-sherpa case create "My Issue" --issue-type service_charge

# Trust validation and configuration checking
uv run lease-sherpa trust-test --verbose
uv run lease-sherpa validate-config
```

### API Service (Enhanced)
```bash
# Enhanced FastAPI service with case management endpoints
uvicorn lease_sherpa.api:app --reload --port 8000

# Endpoints include:
# - /cases/* - Complete case management API
# - /citations/* - Legal citation validation and search
# - /trust/* - Trust validation and confidence scoring
# - /analysis/* - Document analysis with citation extraction
```

### Container Deployment (Enhanced)
```dockerfile
FROM python:3.11-slim

# Enhanced container with all dependencies and security hardening
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Security and optimization configurations
USER nonroot
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s \
  CMD curl -f http://localhost:8000/health || exit 1

CMD ["uvicorn", "lease_sherpa.api:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Cloud Deployment (Planned)
- **Kubernetes**: Scalable deployment with auto-scaling based on case load
- **AWS/Azure/GCP**: Cloud-native deployment with managed databases
- **Serverless**: Function-based deployment for specific agent operations
- **CDN Integration**: Fast static asset delivery and caching

## Future Architecture Enhancements

### Phase 1: Advanced AI Integration
- **Custom Fine-Tuned Models**: UK housing law specialized language models
- **Multi-Modal Processing**: Image and document layout understanding
- **Advanced RAG**: Hybrid search with graph-based knowledge representation
- **Predictive Analytics**: Case outcome prediction and success probability

### Phase 2: Professional Integration
- **Legal Database Integration**: Direct access to professional legal databases
- **Court Filing Systems**: Integration with tribunal and court e-filing
- **Professional Networks**: Referral systems and expert consultation
- **Compliance Frameworks**: GDPR, professional regulation compliance

### Phase 3: Ecosystem Development
- **Plugin Architecture**: Third-party extension and integration support
- **Market Intelligence**: Real-time property market analysis and prediction
- **International Support**: Extension to other common law jurisdictions
- **Mobile Applications**: Native iOS/Android with offline capabilities

This enhanced architecture provides a robust, scalable, and professionally-oriented foundation for comprehensive housing advisory services with proper legal citation management, case lifecycle tracking, and trust validation throughout the system.