"""
Basic tests for Lease Sherpa models and core functionality.
"""

import pytest
from decimal import Decimal
from datetime import date, datetime

from lease_sherpa.models import (
    PropertyDetails, 
    PropertyType, 
    TenureType,
    SharedOwnershipDetails,
    UserQuery,
    QueryType,
    StaircasingCalculation
)


class TestPropertyDetails:
    """Test PropertyDetails model."""
    
    def test_property_details_creation(self):
        """Test creating PropertyDetails with valid data."""
        
        property_details = PropertyDetails(
            address="123 Test Street, London SW1A 1AA",
            property_type=PropertyType.FLAT,
            tenure_type=TenureType.LEASEHOLD,
            lease_start_date=date(2000, 1, 1),
            lease_end_date=date(2099, 12, 31),
            ground_rent=Decimal("100.00"),
            service_charge=Decimal("1200.00")
        )
        
        assert property_details.address == "123 Test Street, London SW1A 1AA"
        assert property_details.property_type == PropertyType.FLAT
        assert property_details.tenure_type == TenureType.LEASEHOLD
        assert property_details.lease_length_years == 100
    
    def test_lease_length_calculation(self):
        """Test automatic lease length calculation."""
        
        property_details = PropertyDetails(
            address="Test Property",
            property_type=PropertyType.HOUSE,
            tenure_type=TenureType.LEASEHOLD,
            lease_start_date=date(2020, 1, 1),
            lease_end_date=date(2145, 12, 31)
        )
        
        assert property_details.lease_length_years == 126


class TestSharedOwnershipDetails:
    """Test SharedOwnershipDetails model."""
    
    def test_shared_ownership_creation(self):
        """Test creating SharedOwnershipDetails with valid data."""
        
        so_details = SharedOwnershipDetails(
            share_percentage=Decimal("50"),
            property_value=Decimal("300000"),
            monthly_rent=Decimal("412.50"),
            staircasing_allowed=True,
            minimum_staircasing_percentage=Decimal("10")
        )
        
        assert so_details.share_percentage == Decimal("50")
        assert so_details.property_value == Decimal("300000")
        assert so_details.staircasing_allowed is True
    
    def test_share_percentage_validation(self):
        """Test validation of share percentage bounds."""
        
        # Valid percentage
        so_details = SharedOwnershipDetails(share_percentage=Decimal("75"))
        assert so_details.share_percentage == Decimal("75")
        
        # Test boundary values
        so_details_min = SharedOwnershipDetails(share_percentage=Decimal("0"))
        assert so_details_min.share_percentage == Decimal("0")
        
        so_details_max = SharedOwnershipDetails(share_percentage=Decimal("100"))
        assert so_details_max.share_percentage == Decimal("100")


class TestUserQuery:
    """Test UserQuery model."""
    
    def test_user_query_creation(self):
        """Test creating UserQuery with different types."""
        
        query = UserQuery(
            query_type=QueryType.GENERAL_ADVICE,
            question="What are my rights regarding service charges?",
            context="I have received a large service charge bill",
            urgency="normal"
        )
        
        assert query.query_type == QueryType.GENERAL_ADVICE
        assert query.question == "What are my rights regarding service charges?"
        assert query.context == "I have received a large service charge bill"
        assert query.urgency == "normal"
    
    def test_query_type_enum(self):
        """Test all query type enum values."""
        
        query_types = [
            QueryType.GENERAL_ADVICE,
            QueryType.LEGISLATION_LOOKUP,
            QueryType.LETTER_DRAFT,
            QueryType.STAIRCASING_ADVICE,
            QueryType.DISPUTE_RESOLUTION
        ]
        
        for query_type in query_types:
            query = UserQuery(
                query_type=query_type,
                question="Test question"
            )
            assert query.query_type == query_type


class TestStaircasingCalculation:
    """Test StaircasingCalculation model."""
    
    def test_staircasing_calculation(self):
        """Test staircasing calculation with validation."""
        
        calculation = StaircasingCalculation(
            current_share=Decimal("50"),
            additional_share=Decimal("25"),
            new_total_share=Decimal("75"),
            property_value=Decimal("400000"),
            cost_of_additional_share=Decimal("100000"),
            valuation_fee=Decimal("150"),
            admin_fee=Decimal("200"),
            legal_fees_estimate=Decimal("500"),
            total_cost=Decimal("100850"),
            new_monthly_rent=Decimal("229.17"),
            monthly_savings=Decimal("229.16")
        )
        
        assert calculation.current_share == Decimal("50")
        assert calculation.additional_share == Decimal("25") 
        assert calculation.new_total_share == Decimal("75")
        assert calculation.cost_of_additional_share == Decimal("100000")
    
    def test_share_validation(self):
        """Test that share calculations are validated."""
        
        # This should work - shares add up correctly
        calculation = StaircasingCalculation(
            current_share=Decimal("40"),
            additional_share=Decimal("30"),
            new_total_share=Decimal("70"),
            property_value=Decimal("300000"),
            cost_of_additional_share=Decimal("90000"),
            total_cost=Decimal("90850"),
            new_monthly_rent=Decimal("206.25"),
            monthly_savings=Decimal("206.25")
        )
        
        assert calculation.new_total_share == Decimal("70")


# Fixtures for testing
@pytest.fixture
def sample_property_details():
    """Sample property details for testing."""
    return PropertyDetails(
        address="Flat 1, 123 Test Gardens, London SW1A 1AA",
        property_type=PropertyType.FLAT,
        tenure_type=TenureType.LEASEHOLD,
        lease_start_date=date(1999, 3, 25),
        lease_end_date=date(2124, 3, 24),
        ground_rent=Decimal("250.00"),
        service_charge=Decimal("2400.00")
    )


@pytest.fixture
def sample_shared_ownership():
    """Sample shared ownership details for testing."""
    return SharedOwnershipDetails(
        share_percentage=Decimal("40"),
        property_value=Decimal("350000"),
        monthly_rent=Decimal("577.50"),
        rent_percentage=Decimal("2.75"),
        staircasing_allowed=True,
        minimum_staircasing_percentage=Decimal("10"),
        maximum_share_percentage=Decimal("100")
    )


@pytest.fixture
def sample_user_query():
    """Sample user query for testing."""
    return UserQuery(
        query_type=QueryType.STAIRCASING_ADVICE,
        question="Should I staircase my shared ownership property?",
        context="I currently own 40% and want to understand if increasing to 65% makes financial sense.",
        urgency="normal"
    )