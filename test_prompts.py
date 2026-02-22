#!/usr/bin/env python3
"""
Test script to validate the prompt system is working correctly.
"""

import sys
import os
from pathlib import Path

# Add the src directory to Python path
current_dir = Path(__file__).parent
src_dir = current_dir / "src"
sys.path.insert(0, str(src_dir))

from lease_sherpa.utils.prompt_loader import prompt_loader

def main():
    """Test the prompt system."""
    print("🔍 Testing Lease Sherpa Prompt System")
    print("=" * 50)
    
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
    
    try:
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
        
    except Exception as e:
        print(f"❌ Error loading prompts: {e}")
        return False
    
    # Test 4: Show total prompt count
    total_prompts = sum(len(prompts) for prompts in all_prompts.values())
    print(f"\n📊 Total prompts: {total_prompts} across {len(all_prompts)} agents")
    
    print("\n🎉 All tests passed! Prompt system is working correctly.")
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)