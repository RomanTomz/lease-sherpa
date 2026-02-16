# Lease Sherpa Quick Start Guide 🚀

Welcome to Lease Sherpa! This guide will help you get up and running in minutes.

## Prerequisites

- Python 3.11 or higher
- [uv](https://docs.astral.sh/uv/) package manager
- OpenAI API key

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

3. **Configure your API key**:
   Edit `.env` and add your OpenAI API key:
   ```env
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

## First Steps

### 1. Check System Status
```bash
uv run lease-sherpa status
```
This verifies everything is working correctly.

### 2. Try Interactive Mode
```bash
uv run lease-sherpa interactive
```
Start chatting with the AI about housing questions:
- "What are my rights regarding service charges?"
- "How does shared ownership staircasing work?"
- "Can I challenge ground rent increases?"

### 3. Analyze a Sample Document
```bash
uv run lease-sherpa analyze data/sample_leases/sample_lease_agreement.txt --type lease_agreement
```

### 4. Ask Quick Questions
```bash
uv run lease-sherpa ask "What is the difference between leasehold and freehold?"
```

### 5. Research Legislation  
```bash
uv run lease-sherpa legislation "ground rent reform"
```

## Common Use Cases

### Document Analysis
1. Place your lease document in `data/sample_leases/`
2. Run: `uv run lease-sherpa analyze path/to/your/lease.pdf --type lease_agreement`
3. The system will extract key information and flag potential issues

### Getting Advice
1. Use interactive mode: `uv run lease-sherpa interactive`
2. Ask specific questions about your situation
3. Get references to relevant legislation and recommended actions

### Letter Drafting
Currently via interactive mode - ask:
- "Help me draft a complaint letter about excessive service charges"
- "I need to write to my housing association about staircasing"

## Project Structure Overview

```
lease-sherpa/
├── src/lease_sherpa/          # Main application code
│   ├── agents/                # AI agents (document analysis, advice, etc.)
│   ├── core/                  # Configuration and orchestration  
│   ├── models/                # Data models
│   ├── services/              # Supporting services (RAG, templates, etc.)
│   └── cli.py                 # Command line interface
├── data/                      # Data and templates
│   ├── sample_leases/         # Example documents
│   ├── templates/             # Letter templates
│   └── vector_db/            # Document embeddings (created automatically)
├── tests/                     # Test suite
└── scripts/                   # Utility scripts
```

## Configuration Options

Edit `.env` to customize:

```env
# AI Configuration
MODEL_NAME=gpt-4-1106-preview    # Or gpt-3.5-turbo for lower cost
DEBUG=false                      # Set to true for detailed logs

# Document Processing  
CHUNK_SIZE=1000                  # Text chunk size for RAG
MAX_FILE_SIZE_MB=50             # Maximum document size

# Paths
OUTPUT_PATH=./output            # Where generated letters are saved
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

## Tips & Tricks

### Effective Questions
- **Be specific**: "My service charge increased 50% this year without proper consultation"
- **Provide context**: "I own 40% of a shared ownership property and want to staircase"
- **Ask for actions**: "What steps should I take to challenge this?"

### Document Types
Specify the correct document type for analysis:
- `lease_agreement` - Main lease document
- `shared_ownership_lease` - Shared ownership lease
- `service_charge_bill` - Service charge demands

### Getting Better Advice
Upload your actual lease document first, then ask questions. The system will provide more accurate advice based on your specific lease terms.

## Troubleshooting

### "OpenAI API Key not found"
- Check your `.env` file has `OPENAI_API_KEY=sk-...`
- Ensure no spaces around the `=`
- Restart the application after editing `.env`

### Document Analysis Fails
- Check file format (PDF, DOCX, TXT supported)
- Ensure file size is under the limit (default 50MB)
- Try with sample documents first

### Import Errors
- Run `uv sync` to ensure all dependencies are installed
- Check Python version is 3.11+

### "No module named 'lease_sherpa'"
- Make sure you're running commands with `uv run`
- Check you're in the correct directory (should contain `pyproject.toml`)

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

## Example Workflow

Here's a complete example of getting advice on a service charge issue:

```bash
# 1. Analyze your lease document
uv run lease-sherpa analyze my_lease.pdf --type lease_agreement

# 2. Start interactive session
uv run lease-sherpa interactive

# 3. Ask specific question
"I received a £500 service charge bill for 'major works' but wasn't consulted. What are my options?"

# 4. Follow up with specifics
"Can you help draft a complaint letter challenging this charge?"

# 5. Research relevant law
exit interactive mode, then:
uv run lease-sherpa legislation "section 20 consultation requirements"
```

The system will provide personalized advice based on your lease terms and current legislation.

Happy housing! 🏡✨