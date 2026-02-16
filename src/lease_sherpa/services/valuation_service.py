"""
Valuation service for property valuations and staircasing calculations.
"""

from decimal import Decimal
from typing import Any, Dict, List, Optional

import httpx
from loguru import logger

from ..core.config import settings


class ValuationService:
    """Service for property valuations and market data."""
    
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=10.0)
        
        # API keys would be stored in environment variables
        # These are mock APIs for demonstration
        self.rightmove_api_key = None  # Would need actual API access
        self.zoopla_api_key = None     # Would need actual API access
        
        logger.info("ValuationService initialized")
    
    async def get_market_estimate(
        self,
        postcode: str,
        property_type: str,
        bedrooms: Optional[int] = None
    ) -> Dict[str, Any]:
        """Get market valuation estimate for property."""
        
        logger.info(f"Getting market estimate for {property_type} in {postcode}")
        
        # In a real implementation, this would call property APIs
        # For now, return mock data based on postcode area
        
        estimate = await self._estimate_by_postcode(postcode, property_type, bedrooms)
        
        return {
            'postcode': postcode,
            'property_type': property_type,
            'bedrooms': bedrooms,
            'estimated_value': estimate['value'],
            'confidence_level': estimate['confidence'],
            'market_trend': estimate['trend'],
            'comparable_sales': estimate['comparables'],
            'valuation_date': estimate['date'],
            'sources': ['Mock Property API']  # Would list actual data sources
        }
    
    async def _estimate_by_postcode(
        self,
        postcode: str,
        property_type: str,
        bedrooms: Optional[int]
    ) -> Dict[str, Any]:
        """Estimate property value based on postcode and property details."""
        
        # Mock valuation based on postcode area
        # In reality, would use actual property data APIs
        
        # Basic London vs non-London pricing
        base_prices = {
            'flat': {
                1: 200000,
                2: 350000,
                3: 500000,
                'default': 300000
            },
            'house': {
                2: 400000,
                3: 550000,
                4: 700000,
                'default': 500000
            },
            'maisonette': {
                2: 300000,
                3: 450000,
                'default': 400000
            }
        }
        
        # Regional multipliers (very simplified)
        regional_multipliers = {
            'SW': 2.5,  # Southwest London
            'SE': 2.0,  # Southeast London
            'NW': 2.2,  # Northwest London
            'N': 1.8,   # North London
            'E': 1.6,   # East London
            'W': 2.8,   # West London
            'EC': 3.0,  # City of London
            'WC': 2.7,  # West Central
            'default': 1.0  # Rest of UK
        }
        
        # Get base price
        property_prices = base_prices.get(property_type.lower(), base_prices['flat'])
        base_price = property_prices.get(bedrooms, property_prices.get('default', 300000))
        
        # Apply regional multiplier
        postcode_area = postcode[:2].upper() if len(postcode) >= 2 else 'default'
        multiplier = regional_multipliers.get(postcode_area, regional_multipliers['default'])
        
        estimated_value = int(base_price * multiplier)
        
        # Add some variance (+/- 10%)
        import random
        variance = random.uniform(0.9, 1.1)
        estimated_value = int(estimated_value * variance)
        
        # Calculate confidence based on data availability (mock)
        confidence = 'medium'
        if postcode_area in ['SW', 'SE', 'W', 'NW']:
            confidence = 'high'  # More data available for London
        elif postcode_area == 'default':
            confidence = 'low'   # Less data for unknown areas
        
        return {
            'value': estimated_value,
            'confidence': confidence,
            'trend': 'stable',  # Would analyze actual market trends
            'comparables': self._generate_mock_comparables(estimated_value),
            'date': '2024-01-15'  # Would be current date
        }
    
    def _generate_mock_comparables(self, estimated_value: int) -> List[Dict[str, Any]]:
        """Generate mock comparable sales data."""
        
        comparables = []
        base_value = estimated_value
        
        for i in range(3):
            # Generate comparable properties within +/- 15% of estimate
            import random
            comparable_value = int(base_value * random.uniform(0.85, 1.15))
            days_ago = random.randint(30, 180)
            
            comparable = {
                'address': f"Similar Property {i+1}",
                'sale_price': comparable_value,
                'sale_date': f"2023-{random.randint(6, 12):02d}-{random.randint(1, 28):02d}",
                'days_ago': days_ago,
                'similarity_score': random.uniform(0.7, 0.95)
            }
            
            comparables.append(comparable)
        
        return comparables
    
    async def calculate_staircasing_costs(
        self,
        current_share: Decimal,
        additional_share: Decimal,
        property_value: Decimal,
        include_fees: bool = True
    ) -> Dict[str, Any]:
        """Calculate comprehensive staircasing costs."""
        
        logger.info(f"Calculating staircasing costs: {additional_share}% of £{property_value}")
        
        # Basic calculations
        share_cost = (property_value * additional_share) / 100
        new_total_share = current_share + additional_share
        
        # Standard fees
        fees = {
            'valuation_fee': Decimal('150.00'),
            'admin_fee': Decimal('200.00'),
            'legal_fees_estimate': Decimal('500.00'),
            'mortgage_arrangement_fee': Decimal('999.00'),  # If mortgage needed
            'survey_fee': Decimal('300.00')  # Optional re-mortgage survey
        }
        
        if not include_fees:
            fees = {key: Decimal('0.00') for key in fees}
        
        total_fees = sum(fees.values())
        total_cost = share_cost + total_fees
        
        # Calculate rent changes
        rent_rate = Decimal('0.0275')  # Typical 2.75% of retained share value
        
        current_retained_share = 100 - current_share
        new_retained_share = 100 - new_total_share
        
        current_annual_rent = (property_value * current_retained_share / 100) * rent_rate
        new_annual_rent = (property_value * new_retained_share / 100) * rent_rate
        
        current_monthly_rent = current_annual_rent / 12
        new_monthly_rent = new_annual_rent / 12
        monthly_savings = current_monthly_rent - new_monthly_rent
        annual_savings = monthly_savings * 12
        
        # Calculate payback period
        payback_years = None
        if monthly_savings > 0:
            payback_years = float(total_cost / annual_savings)
        
        # Mortgage calculations
        mortgage_needed = max(total_cost - Decimal('10000'), Decimal('0'))  # Assume £10k savings
        
        return {
            'share_calculations': {
                'current_share': float(current_share),
                'additional_share': float(additional_share),
                'new_total_share': float(new_total_share),
                'property_value': float(property_value),
                'share_cost': float(share_cost)
            },
            'fees_breakdown': {key: float(value) for key, value in fees.items()},
            'cost_summary': {
                'total_fees': float(total_fees),
                'total_cost': float(total_cost),
                'mortgage_needed_estimate': float(mortgage_needed)
            },
            'rent_analysis': {
                'current_monthly_rent': float(current_monthly_rent),
                'new_monthly_rent': float(new_monthly_rent),
                'monthly_savings': float(monthly_savings),
                'annual_savings': float(annual_savings),
                'payback_years': payback_years
            },
            'financial_summary': {
                'break_even_point': f"{payback_years:.1f} years" if payback_years else "N/A",
                'monthly_cash_flow_improvement': float(monthly_savings),
                'total_investment': float(total_cost)
            }
        }
    
    async def compare_staircasing_scenarios(
        self,
        current_share: Decimal,
        property_value: Decimal,
        scenarios: List[Decimal]  # List of additional share percentages
    ) -> Dict[str, Any]:
        """Compare multiple staircasing scenarios."""
        
        scenario_results = []
        
        for additional_share in scenarios:
            if current_share + additional_share <= 100:
                calculation = await self.calculate_staircasing_costs(
                    current_share, additional_share, property_value
                )
                
                # Add scenario metadata
                calculation['scenario_name'] = f"{additional_share}% increase"
                calculation['feasibility_score'] = self._calculate_feasibility_score(calculation)
                
                scenario_results.append(calculation)
        
        # Find optimal scenario
        optimal_scenario = None
        if scenario_results:
            # Score scenarios by payback period and monthly savings
            for scenario in scenario_results:
                if scenario['rent_analysis']['payback_years']:
                    score = (
                        (1 / scenario['rent_analysis']['payback_years']) * 0.6 +
                        (scenario['rent_analysis']['monthly_savings'] / 500) * 0.4
                    )
                else:
                    score = 0
                scenario['optimization_score'] = score
            
            optimal_scenario = max(scenario_results, key=lambda x: x.get('optimization_score', 0))
        
        return {
            'scenarios': scenario_results,
            'optimal_scenario': optimal_scenario,
            'comparison_summary': self._generate_comparison_summary(scenario_results),
            'market_context': await self._get_market_context(property_value)
        }
    
    def _calculate_feasibility_score(self, calculation: Dict[str, Any]) -> float:
        """Calculate a feasibility score for a staircasing scenario."""
        
        score = 0.5  # Base score
        
        # Positive factors
        monthly_savings = calculation['rent_analysis']['monthly_savings']
        payback_years = calculation['rent_analysis'].get('payback_years')
        
        if monthly_savings > 100:
            score += 0.2
        if monthly_savings > 200:
            score += 0.2
        
        if payback_years and payback_years < 10:
            score += 0.3
        elif payback_years and payback_years < 15:
            score += 0.1
        
        # Negative factors
        total_cost = calculation['cost_summary']['total_cost']
        if total_cost > 100000:
            score -= 0.2
        if total_cost > 200000:
            score -= 0.3
        
        return min(max(score, 0.0), 1.0)
    
    def _generate_comparison_summary(self, scenarios: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate a summary comparing all scenarios."""
        
        if not scenarios:
            return {}
        
        best_monthly_savings = max(s['rent_analysis']['monthly_savings'] for s in scenarios)
        lowest_cost = min(s['cost_summary']['total_cost'] for s in scenarios)
        best_payback = None
        
        payback_periods = [s['rent_analysis']['payback_years'] for s in scenarios if s['rent_analysis']['payback_years']]
        if payback_periods:
            best_payback = min(payback_periods)
        
        return {
            'best_monthly_savings': best_monthly_savings,
            'lowest_total_cost': lowest_cost,
            'best_payback_years': best_payback,
            'total_scenarios_analyzed': len(scenarios),
            'recommendation': self._generate_scenario_recommendation(scenarios)
        }
    
    def _generate_scenario_recommendation(self, scenarios: List[Dict[str, Any]]) -> str:
        """Generate a recommendation based on scenario analysis."""
        
        if not scenarios:
            return "No viable scenarios analyzed"
        
        # Find scenario with best optimization score
        best_scenario = max(scenarios, key=lambda x: x.get('optimization_score', 0))
        
        if best_scenario['optimization_score'] > 0.7:
            return f"Recommended: {best_scenario['scenario_name']} - Strong financial benefits"
        elif best_scenario['optimization_score'] > 0.5:
            return f"Consider: {best_scenario['scenario_name']} - Moderate benefits"
        else:
            return "Caution: Financial benefits unclear, consider waiting or smaller increases"
    
    async def _get_market_context(self, property_value: Decimal) -> Dict[str, Any]:
        """Get market context for staircasing decisions."""
        
        # Mock market context - would use real market data
        return {
            'market_trend': 'stable',
            'price_forecast': 'modest_growth',
            'interest_rate_environment': 'rising',
            'recommendation': 'Consider impact of rising rates on mortgage costs',
            'timing_factors': [
                'Property values showing stability',
                'Interest rates trending upward',
                'Good time for long-term investment'
            ]
        }
    
    async def get_professional_valuation_quote(
        self,
        postcode: str,
        property_type: str,
        purpose: str = 'staircasing'
    ) -> Dict[str, Any]:
        """Get quotes for professional property valuations."""
        
        # Mock valuation quotes - would integrate with surveyor networks
        base_fee = Decimal('150.00')
        
        # Adjust fee based on location and property type  
        if postcode.startswith(('SW', 'W', 'NW')):
            base_fee *= Decimal('1.3')  # London premium
        
        if property_type.lower() == 'house':
            base_fee *= Decimal('1.2')  # Houses typically cost more
        
        return {
            'purpose': purpose,
            'estimated_fee': float(base_fee),
            'typical_timeframe': '7-14 days',
            'includes': [
                'RICS Red Book valuation',
                'Market analysis',
                'Comparable evidence',
                'Professional indemnity insurance'
            ],
            'next_steps': [
                'Contact RICS qualified surveyor',
                'Provide lease and property details',
                'Schedule valuation appointment',
                'Allow 7-14 days for received report'
            ]
        }
    
    async def close(self):
        """Close HTTP client connections."""
        await self.client.aclose()
        logger.info("ValuationService client closed")