# Prompts Directory

This directory contains all the prompt templates used by the Lease Sherpa agents. Moving prompts to external files makes them easier to manage, inspect, and modify without touching the code.

## Structure

```
prompts/
├── advisory/
│   ├── system.md                    # Advisory agent system prompt
│   ├── lease_analysis.md           # Lease information analysis
│   ├── personalized_advice.md      # Comprehensive advice generation
│   ├── quick_advice.md             # Quick advice for simple queries
│   ├── position_evaluation.md      # Position strength evaluation
│   └── cost_benefit_analysis.md    # Cost-benefit analysis
├── document_analyzer/
│   ├── system.md                   # Document analyzer system prompt
│   ├── summary.md                  # Document summary generation
│   └── comparison.md               # Document comparison
├── legislation_researcher/
│   ├── system.md                   # Legislation researcher system prompt
│   ├── analysis.md                 # Legislation analysis
│   ├── summary.md                  # Research summary
│   ├── updates.md                  # Recent updates summary
│   ├── comparison.md               # Lease vs statute comparison
│   └── emergency.md                # Emergency legislation info
├── letter_drafter/
│   ├── system.md                   # Letter drafter system prompt
│   ├── draft_letter.md             # Main letter drafting
│   ├── improve_letter.md           # Letter improvement (validation)
│   └── review_improve.md           # Review and improve with feedback
└── staircasing_advisor/
    ├── system.md                   # Staircasing advisor system prompt 
    ├── advice_generation.md        # Staircasing advice
    ├── scenario_analysis.md        # Individual scenario analysis
    ├── strategy_generation.md      # Multi-scenario strategy
    └── readiness_check.md          # Staircasing readiness assessment
```

## Usage

The prompts are loaded using the `PromptLoader` utility class. Agents can load and format prompts like this:

```python
from ..utils.prompt_loader import prompt_loader

# Load system prompt
system_prompt = prompt_loader.load("advisory", "system")

# Load and format a template prompt
advice_prompt = prompt_loader.load("advisory", "personalized_advice", 
                                 query=user_query.question,
                                 context=user_query.context,
                                 urgency=user_query.urgency,
                                 lease_analysis=lease_info,
                                 legislation_analysis=leg_analysis,
                                 user_rights=rights_list,
                                 practical_implications=implications)
```

## Template Variables

Prompts use Python string formatting with `{variable}` placeholders. Each prompt file documents the variables it expects. Common variables include:

- `{query}` - User's question or request
- `{context}` - Additional context information
- `{urgency}` - Query urgency level
- Variables specific to the prompt's purpose

## Adding New Prompts

1. Create a new `.md` file in the appropriate agent directory
2. Use descriptive names that indicate the prompt's purpose
3. Document required template variables in comments at the top
4. Use clear, structured instructions that specify the expected output format
5. Update the agent code to use `prompt_loader.load()` instead of inline strings

## Best Practices

- **Be Specific**: Provide clear, specific instructions about the expected output
- **Use Structure**: Break complex requests into numbered steps
- **Include Examples**: Where helpful, include example formats or outputs
- **Template Variables**: Use meaningful variable names and document requirements
- **Consistent Tone**: Maintain consistency with other prompts for the same agent
- **Test Thoroughly**: Always test prompts with various inputs to ensure they work correctly

## Validation

Run prompt validation to check all files are loadable:

```python
from src.lease_sherpa.utils.prompt_loader import prompt_loader

errors = prompt_loader.validate_prompts()
if errors:
    print("Prompt validation errors:", errors)
else:
    print("All prompts validate successfully")
```