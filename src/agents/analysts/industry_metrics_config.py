"""
Industry and Sector-Specific Metrics Configuration

This module defines key metrics and analysis frameworks for different industries and sectors.
The fundamentals analyst uses these configurations to provide tailored analysis based on
each company's unique business model.
"""

# Industry-specific metric definitions
INDUSTRY_METRICS = {
    # Technology - Gaming & Interactive Platforms
    "gaming": {
        "key_metrics": [
            "Daily Active Users (DAUs) and Monthly Active Users (MAUs)",
            "User engagement metrics (time spent, session frequency)",
            "Average Revenue Per User (ARPU)",
            "User retention and churn rates",
            "Monetization rate (paying users / total users)",
            "Content creator ecosystem health",
            "Platform ecosystem growth and developer adoption"
        ],
        "competitive_factors": [
            "Network effects and platform lock-in",
            "Content creation tools and creator incentives",
            "Cross-platform accessibility",
            "Age demographics and market penetration",
            "Competition from established gaming platforms"
        ],
        "financial_focus": [
            "Revenue per user trends",
            "Cost of revenue (hosting, infrastructure)",
            "User acquisition costs",
            "R&D investment in platform features"
        ]
    },

    # Software as a Service (SaaS)
    "saas": {
        "key_metrics": [
            "Annual Recurring Revenue (ARR) / Monthly Recurring Revenue (MRR)",
            "Net Revenue Retention (NRR) rate",
            "Customer Acquisition Cost (CAC) and Lifetime Value (LTV)",
            "CAC payback period",
            "Gross margin and operating margin trends",
            "Churn rate (logo churn and revenue churn)",
            "Number of customers and expansion revenue"
        ],
        "competitive_factors": [
            "Switching costs and integration depth",
            "Product differentiation and feature roadmap",
            "Enterprise vs. SMB customer mix",
            "Multi-product strategy and cross-selling",
            "API ecosystem and platform effects"
        ],
        "financial_focus": [
            "Rule of 40 (growth rate + profit margin)",
            "Sales and marketing efficiency",
            "Free cash flow generation",
            "Deferred revenue growth"
        ]
    },

    # E-commerce & Marketplaces
    "ecommerce": {
        "key_metrics": [
            "Gross Merchandise Value (GMV)",
            "Take rate (revenue / GMV)",
            "Active buyers and sellers",
            "Order frequency and repeat purchase rate",
            "Average Order Value (AOV)",
            "Customer lifetime value",
            "Fulfillment and delivery metrics"
        ],
        "competitive_factors": [
            "Network effects (buyer-seller liquidity)",
            "Logistics and fulfillment capabilities",
            "Selection breadth and inventory depth",
            "Price competitiveness",
            "Customer experience and retention"
        ],
        "financial_focus": [
            "Unit economics per transaction",
            "Fulfillment costs as % of revenue",
            "Marketing spend and customer acquisition",
            "Working capital efficiency"
        ]
    },

    # Financial Services
    "financial_services": {
        "key_metrics": [
            "Assets Under Management (AUM)",
            "Net Interest Margin (NIM)",
            "Return on Assets (ROA) and Return on Equity (ROE)",
            "Loan-to-Deposit ratio",
            "Non-Performing Loan (NPL) ratio",
            "Capital adequacy ratios (Tier 1, CET1)",
            "Fee income and non-interest revenue"
        ],
        "competitive_factors": [
            "Regulatory compliance and capital requirements",
            "Digital banking capabilities",
            "Credit quality and risk management",
            "Branch network vs. digital presence",
            "Product diversification"
        ],
        "financial_focus": [
            "Net interest income trends",
            "Provision for credit losses",
            "Efficiency ratio (costs / revenue)",
            "Capital deployment and dividend sustainability"
        ]
    },

    # Healthcare & Biotechnology
    "biotech": {
        "key_metrics": [
            "Clinical trial pipeline and stage distribution",
            "FDA approval milestones and timelines",
            "Patient enrollment rates",
            "Addressable market size per indication",
            "Patent expiration schedules",
            "R&D productivity (drugs/candidates per dollar)",
            "Partnership and licensing agreements"
        ],
        "competitive_factors": [
            "Intellectual property strength",
            "Clinical trial success rates",
            "Manufacturing capabilities",
            "Regulatory pathway complexity",
            "Competition in therapeutic areas"
        ],
        "financial_focus": [
            "Cash runway and funding requirements",
            "R&D expense as % of revenue",
            "Royalty and milestone revenue",
            "Commercialization readiness"
        ]
    },

    # Retail
    "retail": {
        "key_metrics": [
            "Same-store sales growth",
            "Store count and expansion rate",
            "Sales per square foot",
            "Inventory turnover ratio",
            "E-commerce penetration",
            "Customer traffic and conversion rate",
            "Private label penetration"
        ],
        "competitive_factors": [
            "Store locations and market presence",
            "Omnichannel capabilities",
            "Supply chain efficiency",
            "Brand strength and customer loyalty",
            "Price positioning"
        ],
        "financial_focus": [
            "Gross margin trends",
            "Operating leverage",
            "Working capital management",
            "Capital expenditure on stores/digital"
        ]
    },

    # Manufacturing & Industrial
    "manufacturing": {
        "key_metrics": [
            "Capacity utilization rate",
            "Order backlog and booking trends",
            "Inventory turnover",
            "Production efficiency metrics",
            "Supply chain disruption impacts",
            "Product mix and margin analysis",
            "Geographic revenue diversification"
        ],
        "competitive_factors": [
            "Economies of scale",
            "Technology and automation adoption",
            "Supply chain resilience",
            "Customer concentration risk",
            "Regulatory and environmental compliance"
        ],
        "financial_focus": [
            "Gross margin and operating margin",
            "Return on Invested Capital (ROIC)",
            "Free cash flow generation",
            "Capex requirements and maintenance"
        ]
    },

    # Media & Entertainment
    "media": {
        "key_metrics": [
            "Subscriber count and growth rate",
            "Churn rate and retention",
            "Average Revenue Per User (ARPU)",
            "Content spending and amortization",
            "Engagement metrics (viewing hours, streams)",
            "Ad-supported vs. subscription revenue mix",
            "International expansion progress"
        ],
        "competitive_factors": [
            "Content library quality and exclusivity",
            "Original content production",
            "Platform user experience",
            "Distribution channels",
            "Competition for content rights"
        ],
        "financial_focus": [
            "Content costs as % of revenue",
            "Subscriber acquisition cost",
            "Contribution margin per subscriber",
            "Free cash flow inflection"
        ]
    }
}

# Sector mapping to industry categories
SECTOR_TO_INDUSTRY_MAP = {
    "Technology": {
        "Electronic Gaming & Multimedia": "gaming",
        "Internet Content & Information": "gaming",
        "Software—Application": "saas",
        "Software—Infrastructure": "saas",
    },
    "Consumer Cyclical": {
        "Internet Retail": "ecommerce",
        "Specialty Retail": "retail",
        "Department Stores": "retail",
        "Apparel Retail": "retail",
    },
    "Financial Services": {
        "Banks—Regional": "financial_services",
        "Banks—Diversified": "financial_services",
        "Asset Management": "financial_services",
        "Insurance—Life": "financial_services",
    },
    "Healthcare": {
        "Biotechnology": "biotech",
        "Drug Manufacturers—General": "biotech",
        "Drug Manufacturers—Specialty & Generic": "biotech",
    },
    "Communication Services": {
        "Entertainment": "media",
        "Broadcasting": "media",
        "Internet Content & Information": "media",
    },
    "Industrials": {
        "Aerospace & Defense": "manufacturing",
        "Industrial Distribution": "manufacturing",
        "Specialty Industrial Machinery": "manufacturing",
    }
}


def get_industry_template(sector: str, industry: str) -> dict:
    """
    Get the appropriate industry metrics template based on sector and industry.

    Args:
        sector: Company sector (e.g., "Technology", "Healthcare")
        industry: Company industry (e.g., "Electronic Gaming & Multimedia")

    Returns:
        Dictionary containing industry-specific metrics and analysis guidance,
        or None if no specific template is found
    """
    # Try direct industry lookup first
    if industry and industry.lower() in INDUSTRY_METRICS:
        return INDUSTRY_METRICS[industry.lower()]

    # Try sector-based mapping
    if sector in SECTOR_TO_INDUSTRY_MAP:
        if industry in SECTOR_TO_INDUSTRY_MAP[sector]:
            template_key = SECTOR_TO_INDUSTRY_MAP[sector][industry]
            return INDUSTRY_METRICS.get(template_key)

    # Keyword-based matching as fallback
    industry_lower = industry.lower() if industry else ""
    sector_lower = sector.lower() if sector else ""

    if any(keyword in industry_lower for keyword in ["gaming", "game", "interactive", "roblox"]):
        return INDUSTRY_METRICS["gaming"]
    elif any(keyword in industry_lower for keyword in ["software", "saas", "cloud"]):
        return INDUSTRY_METRICS["saas"]
    elif any(keyword in industry_lower for keyword in ["ecommerce", "e-commerce", "marketplace", "retail"]):
        return INDUSTRY_METRICS["ecommerce"]
    elif any(keyword in sector_lower for keyword in ["financial", "bank", "insurance"]):
        return INDUSTRY_METRICS["financial_services"]
    elif any(keyword in industry_lower for keyword in ["biotech", "pharma", "drug"]):
        return INDUSTRY_METRICS["biotech"]
    elif any(keyword in industry_lower for keyword in ["media", "entertainment", "streaming"]):
        return INDUSTRY_METRICS["media"]
    elif any(keyword in industry_lower for keyword in ["manufacturing", "industrial"]):
        return INDUSTRY_METRICS["manufacturing"]

    return None


def build_industry_specific_prompt(sector: str, industry: str) -> str:
    """
    Build industry-specific analysis guidance for the fundamentals analyst.

    Args:
        sector: Company sector
        industry: Company industry

    Returns:
        String containing industry-specific analysis guidance to append to the system prompt
    """
    template = get_industry_template(sector, industry)

    if not template:
        return ""

    prompt = f"\n\n**Industry-Specific Analysis** ({sector} - {industry}):"
    prompt += "\nIn addition to standard fundamental analysis, focus on the following industry-specific metrics and factors:"

    if template.get("key_metrics"):
        prompt += "\n\n**Key Metrics to Monitor:**"
        for metric in template["key_metrics"]:
            prompt += f"\n- {metric}"

    if template.get("competitive_factors"):
        prompt += "\n\n**Competitive Factors & Moat Considerations:**"
        for factor in template["competitive_factors"]:
            prompt += f"\n- {factor}"

    if template.get("financial_focus"):
        prompt += "\n\n**Financial Analysis Focus:**"
        for focus in template["financial_focus"]:
            prompt += f"\n- {focus}"

    prompt += "\n\nEnsure your analysis addresses these industry-specific considerations alongside traditional fundamental metrics."

    return prompt
