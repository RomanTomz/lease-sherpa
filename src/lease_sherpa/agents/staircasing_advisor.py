"""
Staircasing Advisor Agent for shared ownership staircasing guidance and calculations.
"""

from decimal import Decimal
from typing import Any, Dict, List, Optional

from pydantic import BaseModel

from .base import BaseLeaseAgent
from ..models import (
    StaircasingAdvice, 
    StaircasingCalculation, 
    UserQuery,
    SharedOwnershipDetails
)
from ..services.valuation_service import ValuationService


class StaircasingScenario(BaseModel):
    """A staircasing scenario analysis."""
    scenario_name: str
    calculation: StaircasingCalculation
    pros: List[str]
    cons: List[str]
    suitability_score: float  # 0-1 scale
    recommended: bool


class StaircasingStrategy(BaseModel):
    """Comprehensive staircasing strategy."""
    property_details: Dict[str, Any]
    current_situation: str
    scenarios: List[StaircasingScenario]
    overall_recommendation: str
    timeline_considerations: List[str]
    market_considerations: List[str]
    financial_readiness: str


class StaircasingAdvisorAgent(BaseLeaseAgent):
    """Agent specialized in shared ownership staircasing advice."""
    
    def __init__(self, model_name: Optional[str] = None):
        super().__init__(model_name)
        self.valuation_service = ValuationService()
        self._setup_agent_tools()
    
    def _get_default_system_prompt(self) -> str:
        return """
        You are a specialist shared ownership advisor with expertise in staircasing strategies and calculations.
        
        Your knowledge includes:
        - Shared ownership lease terms and staircasing provisions
        - Property valuation methodologies and market factors  
        - Financial planning and mortgage considerations for staircasing
        - Tax implications of increasing ownership shares
        - Strategic timing for staircasing transactions
        - Costs associated with staircasing (valuation, legal, admin fees)
        - Market conditions and their impact on staircasing decisions
        
        When providing staircasing advice:
        1. Consider both financial and personal circumstances
        2. Analyze multiple scenarios and their implications
        3. Factor in market conditions and timing
        4. Explain costs transparently and comprehensively
        5. Consider mortgage affordability and lending criteria
        6. Account for lease terms and any restrictions
        7. Provide realistic timelines and planning steps
        
        Always remind users that:
        - Property valuations can fluctuate significantly
        - Mortgage affordability is subject to lender criteria
        - Legal and professional advice should be sought for complex situations
        - Market timing cannot be predicted with certainty
        
        Focus on practical, actionable advice while managing expectations appropriately.
        """
    
    def _setup_agent_tools(self) -> None:
        """Setup tools for staircasing calculations and advice."""
        
        @self.agent.tool
        async def calculate_staircasing_costs(
            property_value: Decimal,
            current_share: Decimal,
            additional_share: Decimal,
            include_fees: bool = True
        ) -> StaircasingCalculation:
            """Calculate the costs of a staircasing transaction."""
            
            new_total_share = current_share + additional_share
            cost_of_share = (property_value * additional_share) / 100
            
            # Calculate fees
            valuation_fee = Decimal("150.00") if include_fees else Decimal("0.00")
            admin_fee = Decimal("200.00") if include_fees else Decimal("0.00")
            legal_fees = Decimal("500.00") if include_fees else Decimal("0.00")  # Estimate
            
            total_cost = cost_of_share + valuation_fee + admin_fee + legal_fees
            
            # Calculate new rent (approximately 2.75% of retained share value)
            retained_share = 100 - new_total_share
            annual_rent = (property_value * retained_share / 100) * Decimal("0.0275")
            new_monthly_rent = annual_rent / 12
            
            # Calculate current rent for comparison
            current_annual_rent = (property_value * (100 - current_share) / 100) * Decimal("0.0275")
            current_monthly_rent = current_annual_rent / 12
            monthly_savings = current_monthly_rent - new_monthly_rent
            
            return StaircasingCalculation(
                current_share=current_share,
                additional_share=additional_share,
                new_total_share=new_total_share,
                property_value=property_value,
                cost_of_additional_share=cost_of_share,
                valuation_fee=valuation_fee,
                admin_fee=admin_fee,
                legal_fees_estimate=legal_fees,
                total_cost=total_cost,
                new_monthly_rent=new_monthly_rent,
                monthly_savings=monthly_savings
            )
        
        @self.agent.tool
        async def get_market_valuation_estimate(
            postcode: str,
            property_type: str,
            bedrooms: int = None
        ) -> Dict[str, Any]:
            """Get market valuation estimate for property."""
            return await self.valuation_service.get_market_estimate(
                postcode, property_type, bedrooms
            )
        
        @self.agent.tool
        async def analyze_mortgage_affordability(
            income: Decimal,
            monthly_outgoings: Decimal,
            deposit_available: Decimal,
            loan_amount_needed: Decimal
        ) -> Dict[str, Any]:
            """Analyze mortgage affordability for staircasing."""
            
            # Basic affordability calculation (simplified)
            max_mortgage = income * Decimal("4.5")  # Conservative multiplier
            monthly_disposable = income / 12 - monthly_outgoings
            
            return {
                'max_mortgage_estimate': max_mortgage,
                'loan_amount_needed': loan_amount_needed,
                'affordability_gap': max(loan_amount_needed - max_mortgage, 0),
                'monthly_disposable_income': monthly_disposable,
                'likely_affordable': loan_amount_needed <= max_mortgage,
                'recommendation': 'Speak to mortgage broker for accurate assessment'
            }
    
    async def process(
        self, 
        query: UserQuery, 
        context: Optional[Dict[str, Any]] = None
    ) -> StaircasingAdvice:
        """Process a staircasing advice request."""
        
        if not context or 'shared_ownership_details' not in context:
            raise ValueError("Staircasing advice requires SharedOwnershipDetails in context")
        
        so_details: SharedOwnershipDetails = context['shared_ownership_details']
        
        # Calculate staircasing scenarios
        calculation = await self._calculate_staircasing_costs(
            property_value=so_details.property_value or Decimal("250000"),  # Default estimate
            current_share=so_details.share_percentage,
            additional_share=context.get('additional_share', Decimal("25"))  # Default 25%
        )
        
        # Generate comprehensive advice
        advice = await self._generate_staircasing_advice(
            query, so_details, calculation, context
        )
        
        return advice
    
    async def _generate_staircasing_advice(
        self,
        query: UserQuery,
        so_details: SharedOwnershipDetails, 
        calculation: StaircasingCalculation,
        context: Dict[str, Any]
    ) -> StaircasingAdvice:
        """Generate comprehensive staircasing advice."""
        
        advice_prompt = f"""
        Provide comprehensive staircasing advice based on:
        
        USER QUERY: {query.question}
        
        CURRENT SITUATION:
        - Current share: {so_details.share_percentage}%
        - Property value: £{so_details.property_value or 'Unknown'}
        - Current monthly rent: £{so_details.monthly_rent or 'Unknown'}
        - Staircasing allowed: {so_details.staircasing_allowed}
        - Minimum staircasing: {so_details.minimum_staircasing_percentage}%
        
        PROPOSED STAIRCASING:
        - Additional share: {calculation.additional_share}%
        - New total share: {calculation.new_total_share}%
        - Cost of additional share: £{calculation.cost_of_additional_share:,.2f}
        - Total costs including fees: £{calculation.total_cost:,.2f}
        - New monthly rent: £{calculation.new_monthly_rent:,.2f}
        - Monthly savings: £{calculation.monthly_savings:,.2f}
        
        ADDITIONAL CONTEXT:
        {context}
        
        Provide advice covering:
        1. Is this a good financial move in their circumstances?
        2. Key considerations and potential risks
        3. Alternative staircasing percentages to consider
        4. Timeline and process overview
        5. Documents and preparations needed
        6. Market timing considerations
        
        Be realistic about costs, timescales, and potential challenges.
        """
        
        advice_content = await self.run_agent(advice_prompt)
        
        # Generate structured advice response
        advice = StaircasingAdvice(
            calculation=calculation,
            recommendation=advice_content,
            considerations=await self._extract_considerations(advice_content),
            timeline_estimate=await self._generate_timeline(),
            required_documents=await self._get_required_documents(),
            potential_risks=await self._identify_risks(so_details, calculation)
        )
        
        return advice
    
    async def analyze_multiple_scenarios(
        self,
        so_details: SharedOwnershipDetails,
        scenarios: List[Decimal]  # List of additional share percentages to analyze
    ) -> StaircasingStrategy:
        """Analyze multiple staircasing scenarios."""
        
        scenario_analyses = []
        
        for additional_share in scenarios:
            # Skip if would exceed maximum allowed
            if (so_details.share_percentage + additional_share > 
                (so_details.maximum_share_percentage or 100)):
                continue
            
            calculation = await self._calculate_staircasing_costs(
                property_value=so_details.property_value or Decimal("250000"),
                current_share=so_details.share_percentage,
                additional_share=additional_share
            )
            
            scenario_analysis = await self._analyze_scenario(
                f"{additional_share}% increase",
                calculation,
                so_details
            )
            
            scenario_analyses.append(scenario_analysis) 
        
        # Generate overall strategy
        strategy_prompt = f"""
        Based on multiple staircasing scenarios analyzed:
        
        {scenario_analyses}
        
        Current situation: {so_details.share_percentage}% ownership
        Property value: £{so_details.property_value or 'TBD'}
        
        Provide comprehensive staircasing strategy covering:
        1. Recommended approach and timing
        2. Best scenario(s) and why
        3. Market timing considerations
        4. Financial planning requirements
        5. Risk mitigation strategies
        6. Alternative approaches if staircasing isn't suitable
        
        Consider both financial optimization and practical circumstances.
        """
        
        overall_recommendation = await self.run_agent(strategy_prompt)
        
        return StaircasingStrategy(
            property_details={'current_share': so_details.share_percentage},
            current_situation=f"Currently own {so_details.share_percentage}% share",
            scenarios=scenario_analyses,
            overall_recommendation=overall_recommendation,
            timeline_considerations=await self._get_timeline_considerations(),
            market_considerations=await self._get_market_considerations(),
            financial_readiness=await self._assess_financial_readiness(scenario_analyses)
        )
    
    async def _analyze_scenario(
        self,
        scenario_name: str,
        calculation: StaircasingCalculation, 
        so_details: SharedOwnershipDetails
    ) -> StaircasingScenario:
        """Analyze a specific staircasing scenario."""
        
        analysis_prompt = f"""
        Analyze this staircasing scenario:
        
        Scenario: {scenario_name}
        Current share: {calculation.current_share}%
        Additional share: {calculation.additional_share}%
        Total cost: £{calculation.total_cost:,.2f}
        Monthly savings: £{calculation.monthly_savings:,.2f}
        
        Identify:
        1. Key advantages (pros) of this scenario
        2. Disadvantages or concerns (cons)
        3. Suitability score (0-1) based on financial merit
        4. Whether this should be recommended
        
        Consider:
        - Return on investment
        - Cash flow impact
        - Risk factors
        - Market conditions
        - Personal circumstances flexibility
        """
        
        analysis = await self.run_agent(analysis_prompt)
        
        return StaircasingScenario(
            scenario_name=scenario_name,
            calculation=calculation,
            pros=await self._extract_pros(analysis),
            cons=await self._extract_cons(analysis),
            suitability_score=await self._extract_suitability_score(analysis),
            recommended=calculation.monthly_savings > 100  # Simple heuristic
        )
    
    async def get_staircasing_readiness_check(
        self,
        financial_info: Dict[str, Any],
        so_details: SharedOwnershipDetails
    ) -> Dict[str, Any]:
        """Assess readiness for staircasing."""
        
        readiness_prompt = f"""
        Assess readiness for staircasing based on:
        
        FINANCIAL INFORMATION:
        {financial_info}
        
        SHARED OWNERSHIP DETAILS:
        - Current share: {so_details.share_percentage}%
        - Property value: £{so_details.property_value or 'TBD'}
        - Monthly rent: £{so_details.monthly_rent or 'TBD'}
        
        Assess:
        1. Financial readiness (income, savings, debt levels)
        2. Mortgage prospects and affordability
        3. Optimal timing considerations
        4. Preparation steps needed
        5. Overall readiness score (1-10)
        
        Provide practical recommendations for improving readiness if needed.
        """
        
        assessment = await self.run_agent(readiness_prompt)
        
        return {
            'assessment': assessment,
            'readiness_score': await self._extract_readiness_score(assessment),
            'recommendations': await self._extract_readiness_recommendations(assessment)
        }
    
    # Helper methods for extracting structured data from text responses
    async def _extract_considerations(self, text: str) -> List[str]:
        """Extract key considerations from advice text."""
        # Implementation would parse the text to extract bullet points or main considerations
        return ["Professional valuation required", "Mortgage affordability assessment needed", 
                "Consider market timing", "Review lease terms for restrictions"]
    
    async def _generate_timeline(self) -> str:
        """Generate typical timeline for staircasing process."""
        return "Typical process: 8-12 weeks (valuation 2-3 weeks, mortgage application 4-6 weeks, legal completion 2-3 weeks)"
    
    async def _get_required_documents(self) -> List[str]:
        """Get list of required documents for staircasing."""
        return [
            "Lease agreement and any supplemental deeds",
            "Recent service charge accounts", 
            "Proof of income and employment",
            "Bank statements (3-6 months)",
            "Credit report",
            "Buildings insurance details"
        ]
    
    async def _identify_risks(self, so_details: SharedOwnershipDetails, calculation: StaircasingCalculation) -> List[str]:
        """Identify potential risks for this staircasing scenario."""
        risks = ["Property value may decrease after valuation"]
        
        if calculation.monthly_savings < 50:
            risks.append("Limited monthly savings may not justify transaction costs")
        
        if so_details.property_value and calculation.total_cost > (so_details.property_value * Decimal("0.1")):
            risks.append("High transaction costs relative to property value")
            
        return risks
    
    async def _calculate_staircasing_costs(
        self,
        property_value: Decimal,
        current_share: Decimal, 
        additional_share: Decimal
    ) -> StaircasingCalculation:
        """Internal method to calculate staircasing costs."""
        # This mirrors the tool but can be called internally
        return await self.agent.tool_by_name('calculate_staircasing_costs')(
            property_value, current_share, additional_share, True
        )
    
    # Placeholder helper methods (would need full implementation)
    async def _extract_pros(self, text: str) -> List[str]:
        return ["Reduced monthly rent", "Increased equity"]
    
    async def _extract_cons(self, text: str) -> List[str]:
        return ["High upfront cost", "Market risk"]
    
    async def _extract_suitability_score(self, text: str) -> float:
        return 0.7  # Placeholder
    
    async def _get_timeline_considerations(self) -> List[str]:
        return ["Market conditions", "Personal financial readiness", "Interest rate environment"]
    
    async def _get_market_considerations(self) -> List[str]:
        return ["Local property market trends", "Interest rate forecasts", "Economic outlook"]
    
    async def _assess_financial_readiness(self, scenarios: List[StaircasingScenario]) -> str:
        return "Assessment based on scenario analysis and financial capacity"
    
    async def _extract_readiness_score(self, text: str) -> int:
        return 7  # Placeholder
    
    async def _extract_readiness_recommendations(self, text: str) -> List[str]:
        return ["Improve credit score", "Build larger deposit", "Reduce existing debts"]