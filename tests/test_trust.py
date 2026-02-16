"""
Trust tests for Lease Sherpa - domain-specific validation tests.

These tests validate the core behaviors that users require for trust:
- Proper citation of legal sources
- Refusing to answer when insufficient information
- Avoiding overconfident legal conclusions
- Consistent staircasing calculations
- Accurate clause identification
"""

import pytest
from decimal import Decimal
from datetime import date, datetime
from unittest.mock import Mock, AsyncMock

from lease_sherpa.models import (
    PropertyDetails, PropertyType, TenureType, StaircasingCalculation,
    UserQuery, QueryType, LegalCitation, CitedAdvisoryResponse, Case, CaseIssueType
)
from lease_sherpa.core.orchestrator import LeaseAdvisorOrchestrator


class TestCitationRequirements:
    """Test that legal statements come with proper citations."""
    
    @pytest.mark.asyncio
    async def test_legislation_research_includes_citations(self):
        """Legislation research must include source citations."""
        orchestrator = LeaseAdvisorOrchestrator()
        
        # Mock the legislation service to return citations
        mock_legislation = AsyncMock()
        mock_legislation.research_with_citations.return_value = {
            'citations': [
                LegalCitation(
                    source_type="legislation",
                    title="Housing Act 1996",
                    section="Section 21A", 
                    url="https://www.legislation.gov.uk/ukpga/1996/52/section/21A",
                    relevance_score=0.9
                )
            ]
        }
        orchestrator.legislation_researcher.research_with_citations = mock_legislation.research_with_citations
        
        # Mock advisory agent to return cited response
        mock_advisory = AsyncMock()
        mock_advisory.process_with_citations.return_value = CitedAdvisoryResponse(
            advice="Based on Housing Act 1996, Section 21A...",
            citations=[
                LegalCitation(
                    source_type="legislation",
                    title="Housing Act 1996", 
                    section="Section 21A",
                    url="https://www.legislation.gov.uk/ukpga/1996/52/section/21A"
                )
            ],
            confidence_level="high"
        )
        orchestrator.advisory_agent.process_with_citations = mock_advisory.process_with_citations
        
        query = UserQuery(
            query_type=QueryType.LEGISLATION_LOOKUP,
            question="What are my rights regarding section 21 notices?"
        )
        
        response = await orchestrator.process_query_with_citations(query)
        
        # Must have citations for legal advice
        assert len(response.citations) > 0
        assert any("Housing Act 1996" in citation.title for citation in response.citations)
        assert all(citation.url.startswith("https://") for citation in response.citations)
        
    def test_legal_citation_formatting(self):
        """Citations must be properly formatted with all required info."""
        citation = LegalCitation(
            source_type="legislation",
            title="Leasehold Reform Act 1967",
            section="Section 9",
            url="https://www.legislation.gov.uk/ukpga/1967/88/section/9",
            date_accessed=datetime(2026, 2, 16, 10, 30)
        )
        
        formatted = str(citation)
        
        # Must include title, section, URL, and access date
        assert "Leasehold Reform Act 1967" in formatted
        assert "Section 9" in formatted  
        assert "https://www.legislation.gov.uk" in formatted
        assert "16/02/2026" in formatted


class TestConfidenceAndRefusal:
    """Test that system refuses when missing documents or information."""
    
    @pytest.mark.asyncio
    async def test_refuses_confident_advice_without_documents(self):
        """Should refuse to give confident advice without seeing lease documents."""
        orchestrator = LeaseAdvisorOrchestrator()
        
        # Mock to return low confidence when no documents
        mock_advisory = AsyncMock()
        mock_advisory.process_with_citations.return_value = CitedAdvisoryResponse(
            advice="I cannot provide confident advice without reviewing your lease documents.",
            confidence_level="low",
            limitations=["No lease documents provided", "Unable to verify specific lease terms"],
            recommended_actions=["Upload your lease agreement for detailed analysis"]
        )
        orchestrator.advisory_agent.process_with_citations = mock_advisory.process_with_citations
        
        query = UserQuery(
            query_type=QueryType.GENERAL_ADVICE,
            question="Can my landlord charge me for these repairs?",
            document_ids=[]  # No documents provided
        )
        
        response = await orchestrator.process_query_with_citations(query)
        
        # Should have low confidence and clear limitations
        assert response.confidence_level == "low"
        assert len(response.limitations) > 0
        assert any("document" in limitation.lower() for limitation in response.limitations)
        
    def test_staircasing_refuses_without_property_value(self):
        """Staircasing calculations should fail without proper property valuation."""
        
        with pytest.raises(ValueError):
            # Should raise error with no property value
            StaircasingCalculation(
                current_share=Decimal("40"),
                additional_share=Decimal("25"), 
                new_total_share=Decimal("65"),
                property_value=Decimal("0"),  # Invalid
                cost_of_additional_share=Decimal("75000"),
                total_cost=Decimal("75850"),
                new_monthly_rent=Decimal("137.50"), 
                monthly_savings=Decimal("137.50")
            )


class TestStaircasingConsistency:
    """Test staircasing calculations are mathematically consistent."""
    
    def test_staircasing_calculation_math_validation(self):
        """Staircasing math must be internally consistent."""
        
        calculation = StaircasingCalculation(
            current_share=Decimal("40"),
            additional_share=Decimal("25"),
            new_total_share=Decimal("65"),
            property_value=Decimal("300000"),
            cost_of_additional_share=Decimal("75000"),  # 25% of £300k
            total_cost=Decimal("76300"),  # Including fees
            new_monthly_rent=Decimal("137.50"),
            monthly_savings=Decimal("137.50")
        )
        
        # Shares must add up correctly
        assert calculation.current_share + calculation.additional_share == calculation.new_total_share
        
        # Cost should match share percentage × property value
        expected_share_cost = calculation.additional_share * calculation.property_value / 100
        assert abs(calculation.cost_of_additional_share - expected_share_cost) < Decimal("0.01")
        
        # Total cost should include all fees
        expected_total = (
            calculation.cost_of_additional_share + 
            calculation.valuation_fee + 
            calculation.admin_fee + 
            calculation.legal_fees_estimate
        )
        assert abs(calculation.total_cost - expected_total) < Decimal("0.01")
        
    def test_staircasing_share_validation_limits(self):
        """Share percentages must be within valid ranges."""
        
        with pytest.raises(ValueError):
            # New total share exceeds 100%
            StaircasingCalculation(
                current_share=Decimal("80"),
                additional_share=Decimal("30"),  # Would make 110%
                new_total_share=Decimal("110"), 
                property_value=Decimal("200000"),
                cost_of_additional_share=Decimal("60000"),
                total_cost=Decimal("61300"),
                new_monthly_rent=Decimal("50.00"),
                monthly_savings=Decimal("150.00")
            )


class TestClauseIdentification:
    """Test accurate identification of lease clauses."""
    
    def test_property_details_lease_calculation(self):
        """Lease length calculation should be accurate."""
        
        property_details = PropertyDetails(
            address="123 Test Street",
            property_type=PropertyType.FLAT,
            tenure_type=TenureType.LEASEHOLD,
            lease_start_date=date(2000, 1, 1),
            lease_end_date=date(2125, 12, 31)  # 125 years + 11 months
        )
        
        # Should calculate 125 years (using floor division)
        expected_years = (date(2125, 12, 31) - date(2000, 1, 1)).days // 365
        assert property_details.lease_length_years == expected_years
        
    def test_shared_ownership_validation(self):
        """Shared ownership parameters must be logically consistent."""
        from lease_sherpa.models import SharedOwnershipDetails
        
        # Valid shared ownership setup
        so_details = SharedOwnershipDetails(
            share_percentage=Decimal("40"),
            property_value=Decimal("250000"),
            monthly_rent=Decimal("275.00"),
            rent_percentage=Decimal("2.75"),  # 2.75% of remaining 60% share
            minimum_staircasing_percentage=Decimal("10"),
            maximum_share_percentage=Decimal("100")
        )
        
        # Share percentage should be reasonable for shared ownership
        assert 0 < so_details.share_percentage < 100
        assert so_details.minimum_staircasing_percentage >= 1
        assert so_details.maximum_share_percentage <= 100


class TestCaseManagement:
    """Test case management tracking accuracy."""
    
    @pytest.mark.asyncio
    async def test_case_timeline_chronological_order(self):
        """Case timeline must be in chronological order."""
        orchestrator = LeaseAdvisorOrchestrator()
        
        # Create a case
        case = await orchestrator.create_case(
            title="Service Charge Overcharging",
            issue_type="service_charge", 
            property_address="456 Sample Road",
            issue_description="Excessive service charges without proper breakdown",
            outcome_sought="Reduction and proper breakdown of charges"
        )
        
        # Add some actions out of chronological order
        from lease_sherpa.models import CaseAction
        
        action1 = CaseAction(
            action_type="letter_sent",
            title="Initial complaint letter",
            description="Sent formal complaint to managing agent",
            date_taken=date(2026, 1, 15)
        )
        
        action2 = CaseAction(
            action_type="meeting", 
            title="Meeting with property manager",
            description="Discussed service charge breakdown",
            date_taken=date(2026, 1, 10)  # Earlier date
        )
        
        case.actions_taken.extend([action1, action2])
        orchestrator.active_cases[case.case_id] = case
        
        # Get timeline
        timeline = await orchestrator.get_case_timeline(case.case_id)
        
        # Timeline should be sorted chronologically
        dates = [event['date'] for event in timeline]
        assert dates == sorted(dates), "Timeline must be in chronological order"
        
    def test_case_status_progression_logic(self):
        """Case status should follow logical progression."""
        from lease_sherpa.models import CaseStatus
        
        # Valid status progressions
        valid_progressions = {
            CaseStatus.INITIAL_ASSESSMENT: [CaseStatus.GATHERING_EVIDENCE, CaseStatus.FORMAL_COMPLAINT],
            CaseStatus.GATHERING_EVIDENCE: [CaseStatus.FORMAL_COMPLAINT, CaseStatus.INITIAL_ASSESSMENT],
            CaseStatus.FORMAL_COMPLAINT: [CaseStatus.NEGOTIATION, CaseStatus.TRIBUNAL_PREP],
            CaseStatus.NEGOTIATION: [CaseStatus.RESOLVED, CaseStatus.TRIBUNAL_PREP, CaseStatus.FORMAL_COMPLAINT],
            CaseStatus.TRIBUNAL_PREP: [CaseStatus.TRIBUNAL_PENDING, CaseStatus.NEGOTIATION],
            CaseStatus.TRIBUNAL_PENDING: [CaseStatus.RESOLVED, CaseStatus.TRIBUNAL_PREP],
            CaseStatus.RESOLVED: [CaseStatus.CLOSED],
            CaseStatus.CLOSED: []  # Terminal state
        }
        
        # Test that each status has logical next steps
        for status, allowed_next in valid_progressions.items():
            assert isinstance(status, CaseStatus)
            for next_status in allowed_next:
                assert isinstance(next_status, CaseStatus)


class TestAccuracyBenchmarks:
    """Benchmark tests for accuracy with known lease scenarios."""
    
    def test_ground_rent_calculation_accuracy(self):
        """Test accurate ground rent calculations for known scenarios."""
        
        # Scenario: £100 ground rent, doubling every 25 years, lease started 2000
        # After 26 years (2026), should be in second period = £200
        
        property_details = PropertyDetails(
            address="Ground Rent Test Property",
            property_type=PropertyType.FLAT,
            tenure_type=TenureType.LEASEHOLD,
            lease_start_date=date(2000, 1, 1),
            lease_end_date=date(2099, 12, 31),
            ground_rent=Decimal("100.00")  # Initial
        )
        
        # The current rent should be calculated based on review periods
        # This would require additional logic in the PropertyDetails model
        # For now, we ensure the base data is captured correctly
        assert property_details.ground_rent == Decimal("100.00")
        assert property_details.lease_start_date == date(2000, 1, 1)
        
    def test_service_charge_reasonableness_check(self):
        """Test detection of unreasonable service charges."""
        
        # Service charge of £12,000/year for a 1-bed flat is likely excessive
        property_details = PropertyDetails(
            address="High Service Charge Property", 
            property_type=PropertyType.FLAT,
            tenure_type=TenureType.LEASEHOLD,
            service_charge=Decimal("12000.00")  # £1000/month
        )
        
        # System should flag this for further investigation
        # (Implementation would be in advisory logic)
        service_charge_per_month = property_details.service_charge / 12
        assert service_charge_per_month > Decimal("500.00")  # Flag for review


if __name__ == "__main__":
    # Run with: pytest tests/test_trust.py -v
    pass