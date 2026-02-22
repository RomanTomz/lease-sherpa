# Lease Sherpa Enhanced Quick Start Guide 🚀

Welcome to Lease Sherpa! This guide will help you get up and running with our enhanced AI-powered housing advisory system in minutes, including case management, citation tracking, and trust validation.

## Prerequisites

- Python 3.11 or higher
- [uv](https://docs.astral.sh/uv/) package manager
- OpenAI API key
- Basic understanding of UK housing law (helpful but not required)

## Installation

1. **Clone and setup** (if starting from scratch):
   ```bash
   cd lease-sherpa
   uv sync
   ```

2. **Run the setup script**:
   ```bash
   python scripts/setup.py
   ```
   This creates directories and a basic `.env` file.

3. **Configure your enhanced .env file**:
   Edit `.env` and add your OpenAI API key plus enhanced settings:
   ```env
   # Required - AI Operations
   OPENAI_API_KEY=sk-your-actual-api-key-here
   
   # Enhanced AI Configuration
   MODEL_NAME=gpt-4o                    # Latest GPT-4 model (default)
   TEMPERATURE=0.1                      # Low temperature for consistent legal advice
   
   # Trust & Validation
   MIN_CONFIDENCE_THRESHOLD=0.6         # Minimum confidence for advice
   CITATION_REQUIRED=true              # Require citations for legal advice
   VALIDATION_ENABLED=true             # Enable domain-specific validation
   
   # Vector Database (ChromaDB with OpenAI)
   EMBEDDING_MODEL=text-embedding-3-small  # OpenAI embedding model
   
   # Case Management
   CASE_STORAGE_PATH=./data/cases      # Case data storage
   EVIDENCE_PATH=./data/evidence       # Evidence file storage
   ```

## First Steps

### 1. Validate System Configuration
```bash
uv run lease-sherpa validate-config
```
This verifies API keys, database connections, and configuration settings.

### 2. Check Enhanced System Status
```bash
uv run lease-sherpa status
```
Provides detailed system health including:
- API connectivity
- Vector database status
- Model availability
- Case management system
- Citation database integrity

### 3. Run Trust Validation Tests
```bash
uv run lease-sherpa trust-test
```
Executes domain-specific validation tests to ensure reliable legal advice.

### 4. Try Enhanced Interactive Mode
```bash
uv run lease-sherpa interactive
```
Start chatting with the enhanced AI system:
- "What are my rights regarding service charges?" (with citations)
- "How does shared ownership staircasing work?" (with confidence levels)
- "Can I challenge ground rent increases?" (with case management)
- "Help me create a case for excessive service charges"

### 5. Create Your First Case
```bash
uv run lease-sherpa case create "My Service Charge Issue" --issue-type service_charge
```
This creates a tracked case with:
- Unique case ID for reference
- Issue categorization
- Status tracking
- Evidence collection capability

### 6. Analyze a Document with Citations
```bash
uv run lease-sherpa analyze data/sample_leases/sample_lease_agreement.txt --type lease_agreement --extract-citations --case-id CASE-ID
```
Enhanced analysis includes:
- Structured data extraction
- Legal citation discovery
- Confidence scoring
- Case association

## Enhanced Common Use Cases

### Complete Case Workflow
1. **Create a case**: `uv run lease-sherpa case create "Service Charge Dispute" --issue-type service_charge`
2. **Upload evidence**: `uv run lease-sherpa case add-evidence CASE-ID path/to/document.pdf`
3. **Get advice**: `uv run lease-sherpa ask "How to challenge service charges?" --case-id CASE-ID --require-citations`
4. **Track progress**: `uv run lease-sherpa case update CASE-ID --status formal_complaint`
5. **Generate letters**: `uv run lease-sherpa draft-letter complaint --case-id CASE-ID --include-citations`

### Document Analysis with Citations
1. **Analyze with case tracking**: `uv run lease-sherpa analyze path/to/lease.pdf --type lease_agreement --case-id CASE-ID --extract-citations`
2. **Review extracted data**: The system will extract structured information, discover legal citations, and associate with your case
3. **Validate findings**: Use confidence scores to assess reliability of extracted information
4. **Export results**: Generate comprehensive analysis reports with proper legal citations

### Enhanced Advisory Services
1. **Interactive mode with trust scoring**: `uv run lease-sherpa interactive`
2. **Ask with confidence requirements**: Specify minimum confidence levels for reliable advice
3. **Get cited responses**: All advice includes proper legal citations and sources
4. **Case-aware advice**: System considers your case history and evidence for personalized guidance
5. **Trust validation**: Domain-specific tests ensure advice reliability

### Professional Letter Drafting
**Via CLI commands**:
- `uv run lease-sherpa draft-letter complaint --case-id CASE-ID --include-citations`
- `uv run lease-sherpa draft-letter staircasing-request --property-value 350000 --current-share 40`
- `uv run lease-sherpa draft-letter lease-extension-notice --remaining-years 75`

**Via Interactive Mode**:
- "Draft a Section 20 consultation challenge letter with legal citations"
- "Help me write a staircasing request with financial justification"
- "Generate a formal lease extension notice under the 1993 Act"

### Research with Source Validation
- **Legislation research**: `uv run lease-sherpa legislation "ground rent reform" --include-sources --recent-changes`
- **Citation validation**: System verifies sources, URLs, and provides relevance scores
- **Change monitoring**: Track recent legislative changes affecting your case
- **Precedent research**: Access relevant tribunal decisions and case law

## Enhanced Project Structure Overview

```
lease-sherpa/
├── src/lease_sherpa/          # Enhanced application code
│   ├── agents/                # AI agents with dependency injection
│   │   ├── base.py             # Base agent with trust validation
│   │   ├── document_analyzer.py # Document analysis with citation extraction
│   │   ├── advisory.py         # Advisory with confidence scoring
│   │   ├── case_manager.py     # Case lifecycle management
│   │   └── ... (other agents)
│   ├── core/                  # Enhanced configuration and orchestration
│   │   ├── config.py           # Fail-fast validation configuration
│   │   └── orchestrator.py     # Dependency injection orchestrator
│   ├── models/                # Enhanced data models
│   │   └── __init__.py         # Case management & citation models
│   ├── services/              # Enhanced supporting services
│   │   ├── rag_service.py      # ChromaDB with OpenAI embeddings
│   │   ├── citation_service.py # Legal citation management
│   │   ├── case_service.py     # Case workflow orchestration
│   │   └── ... (other services)
│   └── cli.py                 # Extended CLI with case management
├── data/                      # Enhanced data storage
│   ├── sample_leases/         # Example documents with annotations
│   ├── templates/             # Letter templates with legal precedents
│   ├── vector_db/            # ChromaDB with OpenAI embeddings
│   ├── cases/                # Case management data storage
│   ├── evidence/             # Case evidence and document storage
│   └── citations/            # Legal citation database
├── tests/                     # Comprehensive test suite
│   ├── unit/                 # Unit tests for all components
│   ├── integration/          # Integration tests
│   ├── trust/                # Domain-specific trust tests
│   └── fixtures/             # Test data and mocks
└── scripts/                   # Enhanced utility scripts
    ├── setup.py              # Environment initialization
    ├── trust_validation.py   # Trust testing scripts
    └── citation_import.py     # Citation database population
```

## Enhanced Configuration Options

Edit `.env` to customize:

```env
# Enhanced AI Configuration  
MODEL_NAME=gpt-4o                   # Latest GPT-4 model (recommended)
TEMPERATURE=0.1                     # Low temperature for consistent legal advice
MAX_TOKENS=4000                     # Sufficient for detailed responses

# Trust & Validation
MIN_CONFIDENCE_THRESHOLD=0.6         # Minimum confidence for advice
CITATION_REQUIRED=true              # Require citations for legal advice
VALIDATION_ENABLED=true             # Enable domain-specific validation
DEBUG=false                         # Set to true for detailed logs

# Enhanced Document Processing
CHUNK_SIZE=1000                     # Text chunk size for RAG
CHUNK_OVERLAP=200                   # Overlap for context preservation
MAX_FILE_SIZE_MB=50                 # Maximum document size
EXTRACT_CITATIONS=true              # Automatic citation discovery

# Vector Database (ChromaDB)
EMBEDDING_MODEL=text-embedding-3-small  # OpenAI embedding model
VECTOR_DB_PATH=./data/vector_db     # ChromaDB storage location

# Case Management
CASE_STORAGE_PATH=./data/cases      # Case data storage
EVIDENCE_PATH=./data/evidence       # Evidence file storage
AUTO_CASE_ID=true                   # Generate automatic case IDs

# Output & Storage
OUTPUT_PATH=./output                # Generated letters and reports
BACKUP_ENABLED=true                 # Automatic data backup
```

## Development

### Running Tests
```bash
uv run pytest
uv run pytest --cov=lease_sherpa  # With coverage
```

### Code Quality
```bash
uv run black src/               # Format code
uv run ruff check src/          # Lint code  
uv run mypy src/                # Type checking
```

### Adding Your Own Documents
1. Place lease documents in `data/sample_leases/`
2. Analyze them: `uv run lease-sherpa analyze path/to/document.pdf --type lease_agreement`
3. Documents are automatically indexed for search and retrieval

## Enhanced Tips & Best Practices

### Effective Question Strategies
- **Be specific with context**: "My service charge increased 50% without Section 20 consultation, and I have evidence"
- **Specify confidence requirements**: Use `--min-confidence 0.8` for high-stakes decisions
- **Request citations**: Always use `--require-citations` for legal advice
- **Reference your case**: Include `--case-id CASE-ID` to get case-aware advice
- **Provide evidence**: Upload relevant documents before asking questions

### Case Management Best Practices
- **Create cases early**: Start tracking from initial concern or issue identification
- **Document everything**: Add all relevant documents as evidence with descriptions
- **Update status regularly**: Keep case status current for accurate tracking
- **Use appropriate issue types**: Helps system provide specialized advice
- **Review confidence levels**: Validate advice reliability before taking action

### Document Analysis Optimization
- **Use correct document types**: Specify `--type` accurately for better analysis
- **Enable citation extraction**: Use `--extract-citations` for legal documents
- **Associate with cases**: Link documents to cases for comprehensive tracking
- **Review extracted metadata**: Validate system findings and confidence scores
- **Combine with research**: Use document analysis results to guide legislation research

### Trust and Validation
- **Check confidence levels**: Review system confidence for all advice
- **Validate citations**: Verify legal sources and URLs before relying on them
- **Run trust tests**: Use `uv run lease-sherpa trust-test` to validate system reliability
- **Cross-reference advice**: Compare system advice with multiple sources
- **Seek professional help**: For low-confidence advice or high-stakes decisions

## Enhanced Troubleshooting

### Configuration Issues
**"OpenAI API Key not found"**
- Check your `.env` file has `OPENAI_API_KEY=sk-...`
- Ensure no spaces around the `=`
- Run `uv run lease-sherpa validate-config` to check configuration
- Restart the application after editing `.env`

**"Configuration validation failed"**
- Run `uv run lease-sherpa validate-config` for detailed error information
- Check all required environment variables are set
- Verify API key format and permissions
- Ensure ChromaDB can be initialized

### System Performance Issues
**"Vector database initialization failed"**
- Check disk space in `VECTOR_DB_PATH` directory
- Verify write permissions for database directory
- Ensure ChromaDB dependencies are installed correctly
- Try deleting and recreating vector database

**"Trust validation tests failing"**
- Run `uv run lease-sherpa trust-test --verbose` for detailed output
- Check internet connectivity for API calls
- Verify model availability and API limits
- Review confidence thresholds in configuration

### Document Processing Issues
**Document Analysis Fails**
- Check file format (PDF, DOCX, TXT supported)
- Ensure file size is under limit (default 50MB)
- Verify file is not password-protected or corrupted
- Try with sample documents first to isolate issues
- Check `--extract-citations` works with simpler documents

**Citation extraction not working**
- Ensure document contains legal text or references
- Check confidence thresholds aren't too high
- Verify internet connectivity for citation validation
- Try with documents known to contain legal citations

### Case Management Issues
**"Case not found"**
- Verify case ID syntax and existence with `uv run lease-sherpa case list`
- Check case storage path permissions and disk space
- Ensure case was created successfully
- Use tab completion or copy-paste for case IDs

### Installation and Import Issues
**Import Errors**
- Run `uv sync` to ensure all dependencies are installed
- Check Python version is 3.11+
- Verify virtual environment activation
- Try `pip install -e .` if uv installation fails

**"No module named 'lease_sherpa'"**
- Make sure you're running commands with `uv run`
- Check you're in the correct directory (should contain `pyproject.toml`)
- Verify package installation with `uv run python -c "import lease_sherpa"`
- Re-install package if necessary

## Getting Help

1. **Documentation**: Check `README.md` for detailed information
2. **Examples**: Look at sample documents in `data/sample_leases/`
3. **Tests**: See `tests/` directory for usage examples
4. **Issues**: Report problems via GitHub issues

## Next Steps

Once you're comfortable with the basics:

1. **Upload your lease**: Analyze your actual lease documents
2. **Explore agents**: Try different query types (legislation, staircasing, letters)
3. **Custom templates**: Create your own letter templates in `data/templates/`
4. **Integration**: Use the Python API to integrate with your own applications

## Enhanced Example Workflow

Here's a complete example of managing a service charge dispute with case tracking and citations:

```bash
# 1. Create a case for tracking
uv run lease-sherpa case create "Excessive Service Charges" --issue-type service_charge
# Note the returned CASE-ID for subsequent commands

# 2. Analyze your lease document with case association
uv run lease-sherpa analyze my_lease.pdf --type lease_agreement --case-id CASE-123 --extract-citations

# 3. Analyze the service charge demand
uv run lease-sherpa analyze service_charge_2024.pdf --type service_charge_bill --case-id CASE-123

# 4. Research relevant legislation with sources
uv run lease-sherpa legislation "section 20 consultation requirements" --include-sources --recent-changes

# 5. Get comprehensive advice with citations
uv run lease-sherpa ask "I received a £500 service charge bill for major works without consultation. What are my options?" --case-id CASE-123 --require-citations --min-confidence 0.8

# 6. Update case status as you gather evidence
uv run lease-sherpa case update CASE-123 --status gathering_evidence

# 7. Add evidence documents to case
uv run lease-sherpa case add-evidence CASE-123 service_charge_demand.pdf --description "Service charge demand without Section 20 consultation"
uv run lease-sherpa case add-evidence CASE-123 lease_agreement.pdf --description "Original lease agreement"

# 8. Generate a formal complaint letter with citations
uv run lease-sherpa draft-letter complaint --case-id CASE-123 --include-citations --recipient "Management Company"

# 9. Update case status after formal action
uv run lease-sherpa case update CASE-123 --status formal_complaint

# 10. Get case summary and next steps
uv run lease-sherpa case summary CASE-123
```

**Alternative Interactive Workflow:**
```bash
# Start interactive mode with case context
uv run lease-sherpa interactive --case-id CASE-123

# Then ask contextual questions:
"Based on my case evidence, what's the strength of my position?"
"Draft a follow-up letter escalating this complaint"
"What are the likely outcomes if this goes to tribunal?"
"Calculate potential compensation for improper consultation"
```

The enhanced system will provide:
- **Personalized advice** based on your case history and evidence
- **Proper legal citations** with source verification and URLs
- **Confidence scoring** to help you assess advice reliability
- **Case tracking** for comprehensive dispute management
- **Trust validation** through domain-specific testing

Happy housing with enhanced legal support! 🏡✨⚖️