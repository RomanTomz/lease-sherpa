#!/usr/bin/env python3
"""Test script to verify the models file syntax is correct."""

import sys
import importlib.util

def test_models():
    # Load the models/__init__.py file directly as a module
    spec = importlib.util.spec_from_file_location('models', 'src/lease_sherpa/models/__init__.py')
    models = importlib.util.module_from_spec(spec)
    
    # Execute the module
    spec.loader.exec_module(models)
    
    # Test that we can access the classes
    Case = models.Case
    CaseIssueType = models.CaseIssueType
    LegalCitation = models.LegalCitation
    
    print('✅ Models loaded directly from file')
    
    # Test creating instances with all required fields
    case = Case(
        title='Test Repairs Issue',
        issue_type=CaseIssueType.REPAIRS_MAINTENANCE,
        property_address='123 Test Street, Test City',
        issue_description='Heating system not working',
        outcome_sought='Repair of heating system'
    )
    
    citation = LegalCitation(
        source_type='legislation',
        title='Test Legislation Act 2024',
        url='https://www.legislation.gov.uk/test'
    )
    
    print('✅ Model instances created successfully')
    print(f'Case ID: {case.case_id}')
    print(f'Case title: {case.title}')  
    print(f'Citation title: {citation.title}')
    
    # Test some other models
    response = models.CitedAdvisoryResponse(
        advice="This is a test response",
        citations=[citation]
    )
    print('✅ CitedAdvisoryResponse created successfully')
    
    return True

if __name__ == "__main__":
    try:
        test_models()
        print('\n🎉 All model syntax tests passed!')
    except Exception as e:
        print(f'\n❌ Test failed: {e}')
        sys.exit(1)