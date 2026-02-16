"""
Test core functionality and orchestrator.
"""

import pytest
from unittest.mock import AsyncMock, patch

from lease_sherpa.core.config import Settings
from lease_sherpa.models import UserQuery, QueryType


class TestSettings:
    """Test application settings."""
    
    def test_default_settings(self):
        """Test that default settings are reasonable."""
        
        # This will use environment variables or defaults
        settings = Settings(
            openai_api_key="test_key_12345"  # Required field
        )
        
        assert settings.app_name == "Lease Sherpa"
        assert settings.version == "0.1.0"
        assert settings.chunk_size == 1000
        assert settings.chunk_overlap == 200
        assert settings.vector_db_collection == "lease_documents"
    
    def test_custom_settings(self):
        """Test custom settings override defaults."""
        
        settings = Settings(
            openai_api_key="test_key", 
            chunk_size=1500,
            debug=True,
            log_level="DEBUG"
        )
        
        assert settings.chunk_size == 1500
        assert settings.debug is True
        assert settings.log_level == "DEBUG"


class TestLeaseAdvisorOrchestrator:
    """Test the main orchestrator functionality."""
    
    @pytest.fixture
    def mock_orchestrator(self):
        """Create orchestrator with mocked dependencies."""
        with patch('lease_sherpa.core.orchestrator.DocumentAnalyzerAgent'), \
             patch('lease_sherpa.core.orchestrator.LegislationResearcherAgent'), \
             patch('lease_sherpa.core.orchestrator.AdvisoryAgent'), \
             patch('lease_sherpa.core.orchestrator.LetterDrafterAgent'), \
             patch('lease_sherpa.core.orchestrator.StaircasingAdvisorAgent'):
            
            from lease_sherpa.core.orchestrator import LeaseAdvisorOrchestrator
            return LeaseAdvisorOrchestrator()
    
    @pytest.mark.asyncio
    async def test_health_check(self, mock_orchestrator):
        """Test system health check."""
        
        health_status = await mock_orchestrator.health_check()
        
        assert 'orchestrator' in health_status
        assert 'agents' in health_status
        assert 'configuration' in health_status
        
        assert health_status['orchestrator'] == 'healthy'
        assert 'document_analyzer' in health_status['agents']
        assert 'model' in health_status['configuration']
    
    @pytest.mark.asyncio
    async def test_system_stats(self, mock_orchestrator):
        """Test system statistics."""
        
        stats = await mock_orchestrator.get_system_stats()
        
        assert 'agents_initialized' in stats
        assert 'configuration' in stats
        assert 'version' in stats
        
        assert stats['agents_initialized'] == 5  # Should have 5 agents
        assert stats['version'] == "0.1.0"
    
    @pytest.mark.asyncio
    async def test_quick_answer(self, mock_orchestrator):
        """Test quick answer functionality."""
        
        # Mock the advisory agent
        mock_orchestrator.advisory_agent.get_quick_advice = AsyncMock(
            return_value="This is a quick answer about service charges."
        )
        
        answer = await mock_orchestrator.get_quick_answer(
            "What are service charges?"
        )
        
        assert "service charges" in answer.lower()
        mock_orchestrator.advisory_agent.get_quick_advice.assert_called_once()


class TestUtilityFunctions:
    """Test utility functions."""
    
    def test_postcode_extraction(self):
        """Test UK postcode extraction."""
        
        from lease_sherpa.utils import extract_uk_postcode
        
        # Test valid postcodes
        assert extract_uk_postcode("123 Main Street, London SW1A 1AA") == "SW1A1AA"
        assert extract_uk_postcode("Property at M1 1AA Manchester") == "M11AA"
        assert extract_uk_postcode("Address: B42 1LG Birmingham") == "B421LG"
        
        # Test invalid text
        assert extract_uk_postcode("No postcode here") is None
        assert extract_uk_postcode("Invalid: 123456") is None
    
    def test_currency_formatting(self):
        """Test currency formatting."""
        
        from lease_sherpa.utils import format_currency
        
        assert format_currency(1234.56) == "£1,234.56"
        assert format_currency(1000.00, include_pence=False) == "£1,000"
        assert format_currency(999.99) == "£999.99"
        assert format_currency(1000000.00) == "£1,000,000.00"
    
    def test_percentage_extraction(self):
        """Test percentage extraction from text."""
        
        from lease_sherpa.utils import extract_percentage
        
        assert extract_percentage("I own 45% of the property") == 45.0
        assert extract_percentage("25 per cent share") == 25.0
        assert extract_percentage("50.5 percent ownership") == 50.5
        assert extract_percentage("No percentage here") is None
    
    def test_currency_extraction(self):
        """Test currency amount extraction."""
        
        from lease_sherpa.utils import extract_currency_amount
        
        assert extract_currency_amount("Service charge is £1,200.00") == 1200.00
        assert extract_currency_amount("Ground rent of £250 per year") == 250.0
        assert extract_currency_amount("Cost 500 pounds") == 500.0
        assert extract_currency_amount("No money mentioned") is None
    
    def test_text_chunking(self):
        """Test text chunking functionality."""
        
        from lease_sherpa.utils import chunk_text
        
        # Short text should return single chunk
        short_text = "This is a short piece of text."
        chunks = chunk_text(short_text, chunk_size=100)
        assert len(chunks) == 1
        assert chunks[0] == short_text
        
        # Long text should be chunked
        long_text = "This is a sentence. " * 100  # 2000 characters
        chunks = chunk_text(long_text, chunk_size=500, overlap=50)
        assert len(chunks) > 1
        
        # Check overlap works
        if len(chunks) > 1:
            # Should have some overlap between chunks
            assert chunks[1][:20] in chunks[0]
    
    def test_lease_remaining_calculation(self):
        """Test lease remaining years calculation."""
        
        from lease_sherpa.utils import calculate_lease_remaining
        from datetime import date
        
        # Test future lease
        start_date = date(2000, 1, 1) 
        lease_length = 99
        
        result = calculate_lease_remaining(start_date, lease_length)
        
        assert not result['expired']
        assert result['total_years'] == 99
        assert result['years_remaining'] > 0
        assert 'end_date' in result
        assert 'marriageable' in result
        assert 'needs_extension' in result


# Integration test fixtures
@pytest.fixture
def sample_lease_text():
    """Sample lease text for testing document processing."""
    return """
    LEASE AGREEMENT
    
    Property: Flat 5, Victory House, 123 Innovation Street, London SW1P 3HX
    
    This lease is granted for a term of 125 years from 1st January 2020.
    
    The annual ground rent shall be £250.00 payable by equal quarterly instalments.
    
    The lessee shall pay a proportionate part of the service charges incurred by the lessor
    in maintaining the common parts of the building.
    
    The lessee shall not without the prior written consent of the lessor:
    (a) assign or underlet the demised premises
    (b) make any structural alterations
    (c) use the premises other than as a private dwelling
    """


@pytest.fixture  
def sample_shared_ownership_lease():
    """Sample shared ownership lease text."""
    return """
    SHARED OWNERSHIP LEASE
    
    Property: 2 Bedroom House, 45 Shared Gardens, Cambridge CB2 1AB
    
    Initial Share: 40% (forty percent)
    
    The monthly rent shall be £677.50 being 2.75% per annum of 60% of the market value.
    
    Market Value: £295,000 (as at lease commencement)
    
    Staircasing: The lessee may acquire additional shares in increments of not less than 10%
    subject to obtaining a market valuation and paying the housing association's
    administration fee of £200.
    
    The lessee may acquire up to 100% ownership of the property.
    """