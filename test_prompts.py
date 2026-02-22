#!/usr/bin/env python3
"""
Test script to validate the prompt system is working correctly.
"""

import sys
import os
from pathlib import Path

# Test the prompt loader directly without importing the entire package
def test_prompt_loader():
    """Test the prompt loader utility."""
    # Import just the PromptLoader class
    current_dir = Path(__file__).parent
    prompt_loader_path = current_dir / "src" / "lease_sherpa" / "utils" / "prompt_loader.py"
    
    # Execute the prompt_loader.py file to get the PromptLoader class
    import importlib.util
    spec = importlib.util.spec_from_file_location("prompt_loader", prompt_loader_path)
    prompt_loader_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prompt_loader_module)
    
    # Create instance
    prompt_loader = prompt_loader_module.PromptLoader(current_dir / "prompts")
    
    return prompt_loader

def main():
    """Test the prompt system."""
    print("🔍 Testing Lease Sherpa Prompt System")
    print("=" * 50)
    
    try:
        prompt_loader = test_prompt_loader()
        
        # Test 1: List all available prompts
        print("\n📁 Available prompts:")
        all_prompts = prompt_loader.list_prompts()
        for agent_name, prompts in all_prompts.items():
            print(f"  {agent_name}:")
            for prompt in prompts:
                print(f"    - {prompt}")
        
        # Test 2: Validate all prompts can be loaded
        print("\n✅ Validating prompts...")
        errors = prompt_loader.validate_prompts()
        if errors:
            print("❌ Validation errors found:")
            for agent_name, agent_errors in errors.items():
                print(f"  {agent_name}:")
                for error in agent_errors:
                    print(f"    - {error}")
            return False
        else:
            print("✅ All prompts validate successfully!")
        
        # Test 3: Load some sample prompts
        print("\n🧪 Testing prompt loading...")
        
        # Test system prompts
        advisory_system = prompt_loader.load("advisory", "system")
        print(f"✅ Advisory system prompt loaded ({len(advisory_system)} chars)")
        
        # Test template prompts with variables
        quick_advice = prompt_loader.load("advisory", "quick_advice", 
                                        question="Test question",
                                        lease_info="Test lease info")
        print(f"✅ Advisory quick advice template loaded and formatted ({len(quick_advice)} chars)")
        
        # Test legislation analysis prompt
        leg_analysis = prompt_loader.load("legislation_researcher", "analysis",
                                        query="Test query",
                                        context="Test context", 
                                        legislation_references="Test references")
        print(f"✅ Legislation analysis prompt loaded and formatted ({len(leg_analysis)} chars)")
        
        # Test 4: Show total prompt count
        total_prompts = sum(len(prompts) for prompts in all_prompts.values())
        print(f"\n📊 Total prompts: {total_prompts} across {len(all_prompts)} agents")
        
        print("\n🎉 All tests passed! Prompt system is working correctly.")
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)