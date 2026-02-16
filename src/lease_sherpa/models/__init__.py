"""
Pydantic models for Lease Sherpa application.
"""

from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class PropertyType(str, Enum):
    """Types of properties."""
    FLAT = "flat"
    HOUSE = "house"
    MAISONETTE = "maisonette"
    BUNGALOW = "bungalow"


class TenureType(str, Enum):
    """Types of tenure."""
    LEASEHOLD = "leasehold"
    SHARED_OWNERSHIP = "shared_ownership"
    COMMONHOLD = "commonhold"
    FREEHOLD = "freehold"


class DocumentType(str, Enum):
    """Types of documents."""
    LEASE_AGREEMENT = "lease_agreement"
    SHARED_OWNERSHIP_LEASE = "shared_ownership_lease"
    SERVICE_CHARGE_BILL = "service_charge_bill"
    GROUND_RENT_DEMAND = "ground_rent_demand"
    CORRESPONDENCE = "correspondence"


class QueryType(str, Enum):
    """Types of user queries."""
    GENERAL_ADVICE = "general_advice"
    LEGISLATION_LOOKUP = "legislation_lookup"
    LETTER_DRAFT = "letter_draft"
    STAIRCASING_ADVICE = "staircasing_advice"
    DISPUTE_RESOLUTION = "dispute_resolution"


# Core Data Models

class PropertyDetails(BaseModel):
    """Property information extracted from lease."""
    address: str
    property_type: PropertyType
    tenure_type: TenureType
    lease_start_date: Optional[date] = None
    lease_end_date: Optional[date] = None
    lease_length_years: Optional[int] = None
    ground_rent: Optional[Decimal] = None
    service_charge: Optional[Decimal] = None
    
    @model_validator(mode='before')
    @classmethod
    def calculate_lease_length(cls, values):
        if isinstance(values, dict):
            if values.get('lease_length_years') is None:
                start = values.get('lease_start_date')
                end = values.get('lease_end_date')
                if start and end:
                    values['lease_length_years'] = (end - start).days // 365
        return values


class SharedOwnershipDetails(BaseModel):
    """Shared ownership specific details."""
    share_percentage: Decimal = Field(..., ge=0, le=100)
    property_value: Optional[Decimal] = None
    monthly_rent: Optional[Decimal] = None
    rent_percentage: Optional[Decimal] = None
    staircasing_allowed: bool = True
    minimum_staircasing_percentage: Optional[Decimal] = Field(default=10, ge=1, le=100)
    maximum_share_percentage: Optional[Decimal] = Field(default=100, ge=0, le=100)


class LeaseDocument(BaseModel):
    """Processed lease document."""
    id: str
    document_type: DocumentType
    filename: str
    upload_date: datetime
    processed_date: Optional[datetime] = None
    property_details: Optional[PropertyDetails] = None
    shared_ownership_details: Optional[SharedOwnershipDetails] = None
    key_clauses: List[Dict[str, Any]] = Field(default_factory=list)
    summary: Optional[str] = None
    chunk_ids: List[str] = Field(default_factory=list)


# Query and Response Models

class UserQuery(BaseModel):
    """User query input."""
    query_type: QueryType
    question: str
    context: Optional[str] = None
    document_ids: List[str] = Field(default_factory=list)
    urgency: Optional[str] = Field(default="normal", pattern="^(low|normal|high|urgent)$")


class LegislationReference(BaseModel):
    """Reference to relevant legislation."""
    title: str
    section: Optional[str] = None
    url: Optional[str] = None
    summary: str
    relevance_score: float = Field(ge=0, le=1)


class AdvisoryResponse(BaseModel):
    """Response from advisory agents."""
    query: UserQuery
    response: str
    confidence_score: float = Field(ge=0, le=1)
    relevant_lease_clauses: List[Dict[str, Any]] = Field(default_factory=list)
    legislation_references: List[LegislationReference] = Field(default_factory=list)
    recommended_actions: List[str] = Field(default_factory=list)
    next_steps: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)


# Letter Generation Models

class LetterType(str, Enum):
    """Types of letters."""
    COMPLAINT = "complaint"
    FORMAL_REQUEST = "formal_request"
    DISPUTE_NOTICE = "dispute_notice"
    STAIRCASING_REQUEST = "staircasing_request"
    SERVICE_CHARGE_QUERY = "service_charge_query"
    GROUND_RENT_QUERY = "ground_rent_query"


class LetterRequest(BaseModel):
    """Request for letter generation."""
    letter_type: LetterType
    recipient_name: str
    recipient_address: str
    subject: str
    key_points: List[str]
    supporting_documents: List[str] = Field(default_factory=list)
    tone: str = Field(default="formal", pattern="^(formal|assertive|diplomatic)$")
    deadline_requested: Optional[date] = None


class GeneratedLetter(BaseModel):
    """Generated letter output."""
    request: LetterRequest
    content: str
    template_used: str
    generated_at: datetime = Field(default_factory=datetime.now)
    review_required: bool = True


# Staircasing Models

class StaircasingCalculation(BaseModel):
    """Staircasing calculation details."""
    current_share: Decimal = Field(ge=0, le=100)
    additional_share: Decimal = Field(ge=0, le=100)
    new_total_share: Decimal = Field(ge=0, le=100)
    property_value: Decimal = Field(gt=0)
    cost_of_additional_share: Decimal
    valuation_fee: Decimal = Field(default=Decimal("600.00"))
    admin_fee: Decimal = Field(default=Decimal("200.00"))
    legal_fees_estimate: Decimal = Field(default=Decimal("500.00"))
    total_cost: Decimal
    new_monthly_rent: Decimal
    monthly_savings: Decimal
    
    @model_validator(mode='after')
    def validate_new_share(self):
        if self.current_share is not None and self.additional_share is not None:
            calculated = self.current_share + self.additional_share
            if abs(calculated - self.new_total_share) > Decimal('0.01'):
                raise ValueError("New total share must equal current + additional share")
        return self
    
    @model_validator(mode='after')
    def calculate_total_cost(self):
        calculated_total = (
            self.cost_of_additional_share + 
            self.valuation_fee + 
            self.admin_fee + 
            self.legal_fees_estimate
        )
        if abs(calculated_total - self.total_cost) > Decimal('0.01'):
            self.total_cost = calculated_total
        return self


class StaircasingAdvice(BaseModel):
    """Staircasing advice output."""
    calculation: StaircasingCalculation
    recommendation: str
    considerations: List[str] = Field(default_factory=list)
    timeline_estimate: str
    required_documents: List[str] = Field(default_factory=list)
    potential_risks: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)