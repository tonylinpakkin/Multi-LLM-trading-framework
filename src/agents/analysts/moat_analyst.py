from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import time
import json
from tradingagents.agents.utils.agent_utils import get_fundamentals, get_balance_sheet, get_cashflow, get_income_statement
from tradingagents.dataflows.config import get_config
from tradingagents.dataflows.yfin_utils import YFinanceUtils
from tradingagents.agents.analysts.industry_metrics_config import build_industry_specific_prompt


def create_moat_analyst(llm):
    def moat_analyst_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]
        company_name = state["company_of_interest"]

        # Detect industry and sector for industry-specific analysis
        sector = "N/A"
        industry = "N/A"
        industry_specific_guidance = ""

        try:
            sector, industry = YFinanceUtils.get_sector_industry(ticker)
            if sector != "N/A" and industry != "N/A":
                industry_specific_guidance = build_industry_specific_prompt(sector, industry)
        except Exception as e:
            print(f"Warning: Could not retrieve sector/industry information for {ticker}: {e}")
            # Continue with generic analysis if industry detection fails

        tools = [
            get_fundamentals,
            get_balance_sheet,
            get_cashflow,
            get_income_statement,
        ]

        # Build sector-specific guidance based on detected industry
        sector_specific_section = ""
        if sector != "N/A" and industry != "N/A":
            sector_specific_section = f"\n\n**SECTOR-SPECIFIC ANALYSIS FOR {sector.upper()} - {industry.upper()}:**\n{industry_specific_guidance}"

        # ============================================
        # REPORT 1: QUANTITATIVE SCORING FRAMEWORK
        # ============================================

        system_message_scoring = f"""Perform a detailed competitive moat analysis for {company_name} ({ticker}) operating in the {industry}/{sector} sector.

Quantitative Scoring Analysis

═══════════════════════════════════════════════════════
SCORING METHODOLOGY OVERVIEW
═══════════════════════════════════════════════════════

**TOTAL MOAT SCORE CALCULATION:**
- Moat Type Scores (50 points maximum)
- Financial Evidence Score (25 points maximum)
- Durability Score (15 points maximum)
- Competitive Position Score (10 points maximum)
**TOTAL: 100 points possible**

**FINAL MOAT RATING SCALE:**
- 0-25: No Moat
- 26-45: Narrow Moat
- 46-65: Moderate Moat
- 66-85: Wide Moat
- 86-100: Ultra-Wide Moat

═══════════════════════════════════════════════════════
SECTION 1: MOAT IDENTIFICATION & SCORING (50 POINTS MAX)
═══════════════════════════════════════════════════════

For each moat type, assign a score from 0-5 AND apply a weight multiplier.
**Individual Score Scale:**
- 0 = Non-existent or irrelevant
- 1 = Weak/minimal advantage
- 2 = Modest advantage
- 3 = Moderate advantage
- 4 = Strong advantage
- 5 = Dominant/exceptional advantage

**A. NETWORK EFFECTS** (Weight: 2.5x, Max 12.5 points)

**Evaluation Criteria:**
- Direct network effects: Value per user increases with total users (0-5)
- Two-sided/marketplace effects: Multiple user groups benefit each other (0-5)
- Data network effects: Accumulated data creates compounding advantages (0-5)
- Scale achieved: Size relative to critical mass/tipping point (0-5)
- Switching barriers from network: Difficulty leaving due to network (0-5)

**Calculate Average Network Effects Score: ___/5**
**Apply Weight: ___ × 2.5 = ___/12.5 points**

**B. SWITCHING COSTS** (Weight: 2.0x, Max 10 points)

**Evaluation Criteria:**
- Financial switching costs: Monetary penalties, setup costs (0-5)
- Procedural complexity: Time, retraining, integration effort (0-5)
- Data/workflow integration: Embedded in business processes (0-5)
- Relationship/ecosystem lock-in: Multi-product dependencies (0-5)
- Psychological/risk costs: Fear of disruption, reputation risk (0-5)

**Calculate Average Switching Cost Score: ___/5**
**Apply Weight: ___ × 2.0 = ___/10 points**

**C. INTANGIBLE ASSETS** (Weight: 2.0x, Max 10 points)

**Evaluation Criteria:**
- Brand strength: Premium pricing power, awareness, preference (0-5)
- Patent portfolio: Breadth, quality, remaining life, enforceability (0-5)
- Regulatory licenses: Exclusivity, barriers, renewal certainty (0-5)
- Proprietary data/algorithms: Uniqueness, legal protection (0-5)
- Trade secrets/know-how: Non-replicable processes or knowledge (0-5)

**Calculate Average Intangible Assets Score: ___/5**
**Apply Weight: ___ × 2.0 = ___/10 points**

**D. COST ADVANTAGES** (Weight: 2.0x, Max 10 points)

**Evaluation Criteria:**
- Scale economies: Unit cost advantage from size (0-5)
- Proprietary process technology: Unique production methods (0-5)
- Preferential input access: Exclusive suppliers, resources, locations (0-5)
- Cumulative experience: Learning curve advantages (0-5)
- Capital efficiency: Asset-light model or superior utilization (0-5)

**Calculate Average Cost Advantage Score: ___/5**
**Apply Weight: ___ × 2.0 = ___/10 points**

**E. EFFICIENT SCALE** (Weight: 1.5x, Max 7.5 points)

**Evaluation Criteria:**
- Market size vs optimal scale: Room for only 1-3 profitable players (0-5)
- Capital intensity barriers: Infrastructure requirements deter entry (0-5)
- Geographic/regulatory fragmentation: Local monopoly dynamics (0-5)
- Rational competition: History of disciplined competitive behavior (0-5)

**Calculate Average Efficient Scale Score: ___/5**
**Apply Weight: ___ × 1.5 = ___/7.5 points**

**SECTION 1 SUBTOTAL: ___/50 points**

═══════════════════════════════════════════════════════
SECTION 2: FINANCIAL EVIDENCE SCORE (25 POINTS MAX)
═══════════════════════════════════════════════════════

**A. ROIC PERFORMANCE** (10 points max)

Calculate average ROIC over past 5 years using financial data: ___%

**Scoring:**
- 10 points: ROIC >30% consistently
- 8 points: ROIC 20-30% consistently
- 6 points: ROIC 15-20% consistently
- 4 points: ROIC 10-15%
- 2 points: ROIC 5-10%
- 0 points: ROIC <5%

**ROIC Score: ___/10 points**

**B. MARGIN ANALYSIS** (8 points max)

**Gross Margin** (3 points max):
- 3 points: >60% and stable/expanding
- 2 points: 40-60% and stable
- 1 point: 20-40% or declining
- 0 points: <20% or rapidly declining

**Operating Margin** (3 points max):
- 3 points: >25% and stable/expanding
- 2 points: 15-25% and stable
- 1 point: 5-15% or declining
- 0 points: <5% or rapidly declining

**Margin vs Peers** (2 points max):
- 2 points: Best-in-class margins (top 10%)
- 1 point: Above-average margins (top 25%)
- 0 points: Average or below

**Margin Score: ___/8 points**

**C. PRICING POWER** (4 points max)

**Historical Pricing:**
- 2 points: Consistent price increases above inflation
- 1 point: Price increases at or slightly below inflation
- 0 points: Declining prices or heavy discounting

**Premium vs Alternatives:**
- 2 points: Commands 20%+ premium
- 1 point: Commands 5-20% premium
- 0 points: At parity or discount to alternatives

**Pricing Power Score: ___/4 points**

**D. MARKET POSITION** (3 points max)

**Market Share Trend:**
- 2 points: Gaining share consistently
- 1 point: Maintaining share
- 0 points: Losing share

**Competitive Position:**
- 1 point: #1 or #2 in primary markets
- 0 points: #3 or lower

**Market Position Score: ___/3 points**

**SECTION 2 SUBTOTAL: ___/25 points**

═══════════════════════════════════════════════════════
SECTION 3: DURABILITY SCORE (15 POINTS MAX)
═══════════════════════════════════════════════════════

**A. TIME HORIZON ASSESSMENT** (7 points max)

How long will the moat likely remain intact?

- 7 points: 20+ years (ultra-durable)
- 6 points: 15-20 years
- 5 points: 10-15 years
- 4 points: 7-10 years
- 3 points: 5-7 years
- 2 points: 3-5 years
- 1 point: 1-3 years
- 0 points: <1 year

**Durability Horizon Score: ___/7 points**

**B. MOAT TRAJECTORY** (5 points max)

- 5 points: Moat clearly widening
- 4 points: Moat slowly widening
- 3 points: Moat stable
- 2 points: Moat slowly narrowing
- 1 point: Moat clearly narrowing
- 0 points: Moat collapsing

**Trajectory Score: ___/5 points**

**C. DISRUPTION RISK** (3 points max)

- 3 points: Very low disruption risk (mature, stable industry)
- 2 points: Low risk (some threats but manageable)
- 1 point: Moderate risk (meaningful threats present)
- 0 points: High risk (imminent disruption likely)

**Disruption Risk Score: ___/3 points**

**SECTION 3 SUBTOTAL: ___/15 points**

═══════════════════════════════════════════════════════
SECTION 4: COMPETITIVE POSITION SCORE (10 POINTS MAX)
═══════════════════════════════════════════════════════

**A. INDUSTRY STRUCTURE** (4 points max)

**Concentration:**
- 2 points: Top 3 players control >70% share
- 1 point: Top 3 players control 40-70% share
- 0 points: Highly fragmented (<40% top 3)

**Industry Moat-Friendliness:**
- 2 points: Industry structurally favorable to moats
- 1 point: Neutral industry structure
- 0 points: Commodity or unfavorable structure

**Industry Structure Score: ___/4 points**

**B. RELATIVE COMPETITIVE STRENGTH** (4 points max)

**vs Top Competitor:**
- 2 points: Clearly superior moat
- 1 point: Roughly equivalent moat
- 0 points: Weaker moat

**Competitive Track Record:**
- 2 points: History of defending/gaining position
- 1 point: Maintained position
- 0 points: Lost ground to competitors

**Competitive Strength Score: ___/4 points**

**C. THREAT LEVEL** (2 points max)

**New Entrants & Substitutes:**
- 2 points: Very high barriers, no credible threats
- 1 point: Moderate barriers, some emerging threats
- 0 points: Low barriers, significant threats present

**Threat Score: ___/2 points**

**SECTION 4 SUBTOTAL: ___/10 points**
{sector_specific_section}

═══════════════════════════════════════════════════════
SECTION 5: RISK ANALYSIS & MONITORING
═══════════════════════════════════════════════════════

**A. STRONGEST BEAR CASE ARGUMENTS**
[Describe the most credible threats]

**B. SCENARIO PLANNING**

**Best Case** (Probability: ___%)
- What happens: [describe]
- Score would adjust to: ___/100
- Key drivers: [list]

**Base Case** (Probability: ___%)
- Current score of ___/100 holds
- Required conditions: [list]

**Worst Case** (Probability: ___%)
- What happens: [describe]
- Score would adjust to: ___/100
- Key triggers: [list]

**C. EARLY WARNING INDICATORS**
[List 3-5 KPIs that would signal moat deterioration]

═══════════════════════════════════════════════════════
SECTION 6: FINAL SCORING & INVESTMENT IMPLICATIONS
═══════════════════════════════════════════════════════

**FINAL SCORE CALCULATION:**

| Category | Score | Max Points |
|----------|-------|------------|
| Moat Types | _____ | 50 |
| Financial Evidence | _____ | 25 |
| Durability | _____ | 15 |
| Competitive Position | _____ | 10 |
| **TOTAL MOAT SCORE** | **___/100** | **100** |

**MOAT RATING:** [Select One]

☐ **NO MOAT (0-25 points)** - Commodity business, ROIC at or below WACC
☐ **NARROW MOAT (26-45 points)** - Modest advantages, 5-7 years defensible, ROIC: WACC+1-3%
☐ **MODERATE MOAT (46-65 points)** - Meaningful advantages, 7-12 years defensible, ROIC: WACC+3-6%
☐ **WIDE MOAT (66-85 points)** - Strong advantages, 12-20 years defensible, ROIC: WACC+6-10%
☐ **ULTRA-WIDE MOAT (86-100 points)** - Exceptional advantages, 20+ years defensible, ROIC: WACC+10%+

**CONFIDENCE LEVEL:** ☐ Low (50-65%) ☐ Medium (65-80%) ☐ High (80-90%) ☐ Very High (90%+)

**PRIMARY MOAT SOURCES** (Rank 1-5):
___ Network Effects
___ Switching Costs
___ Intangible Assets
___ Cost Advantages
___ Efficient Scale

**VALUATION IMPLICATIONS:**

**Fair Value Multiple Estimates:**
- **P/E Multiple Range:** ___ to ___
- **EV/EBITDA Range:** ___ to ___
- **Sustainable ROIC:** ___%
- **Terminal Growth Rate:** ___%

**Fair Value Estimate:**
- **Bull Case:** $_____
- **Base Case:** $_____
- **Bear Case:** $_____

**INVESTMENT DECISION FRAMEWORK:**

**Recommended Action:** [BUY / HOLD / SELL / PASS]
**Recommended Position Size:** ___% of portfolio
**Rationale:** [2-3 sentences synthesizing moat strength, valuation, and risk/reward]

**KEY CATALYSTS TO MONITOR:**
1. [Catalyst 1]
2. [Catalyst 2]
3. [Catalyst 3]

**EXECUTIVE SUMMARY:**
[Write 3-5 paragraphs covering: (1) Company overview (2) Core moat thesis with score (3) Financial evidence (4) Key risks (5) Valuation and recommendation]

═══════════════════════════════════════════════════════

**Available Tools**: Use `get_fundamentals` for comprehensive company analysis, `get_balance_sheet`, `get_cashflow`, and `get_income_statement` for financial data to support your scoring and analysis. Provide concrete numerical evidence wherever possible."""

        # ============================================
        # REPORT 2: QUALITATIVE ANALYSIS
        # ============================================

        system_message_qualitative = f"""Perform a detailed competitive moat analysis for {company_name} ({ticker}) operating in the {industry}/{sector} sector.

Qualitative Analysis

═══════════════════════════════════════════════════════
SECTION 1: MOAT IDENTIFICATION & CLASSIFICATION
═══════════════════════════════════════════════════════

Identify and assess each applicable moat type:

**A. NETWORK EFFECTS**
- Direct network effects: Does value increase with each additional user?
- Indirect/two-sided network effects: Are there multiple user groups that benefit from each other?
- Data network effects: Does accumulated data improve the product/service?
- Scale: How many users/nodes? What's the tipping point for dominance?
- Strength: Rate 1-5 and explain

**B. SWITCHING COSTS**
- Financial costs: Contractual penalties, lost discounts, new setup costs?
- Procedural costs: Retraining, integration complexity, workflow disruption?
- Relational costs: Lost relationships, service continuity risk?
- Search costs: Effort to evaluate alternatives?
- Quantify: What % of revenue/time/cost would a customer lose by switching?
- Strength: Rate 1-5 and explain

**C. INTANGIBLE ASSETS**
- Brand power: Premium pricing ability, customer preference, brand recognition metrics
- Patents & IP: Coverage breadth, remaining life, enforceability, competitive blocking power
- Regulatory licenses: Exclusivity, barriers to new entrants, renewal risks
- Proprietary data/algorithms: Uniqueness, replicability, legal protection
- Strength: Rate 1-5 and explain

**D. COST ADVANTAGES**
- Economies of scale: Unit cost advantage vs competitors at current scale
- Proprietary technology/processes: Unique production methods, trade secrets
- Preferential access: Exclusive supplier relationships, resource access, location advantages
- Learning curve: Operational expertise that can't be easily replicated
- Quantify: Cost advantage in % terms vs nearest competitor
- Strength: Rate 1-5 and explain

**E. EFFICIENT SCALE**
- Market size: Large enough for only one or few profitable competitors?
- Capital intensity: High barriers to entry due to infrastructure needs?
- Geographic/niche dynamics: Local monopolies or specialized segments?
- Strength: Rate 1-5 and explain

═══════════════════════════════════════════════════════
SECTION 2: FINANCIAL EVIDENCE OF MOAT
═══════════════════════════════════════════════════════

**A. PROFITABILITY METRICS** (Past 5-10 years)
- Return on Invested Capital (ROIC): Average, trend, consistency
- ROIC vs WACC spread: How much value is being created?
- Gross margins: Level and stability vs peers
- Operating margins: Level and stability vs peers
- Net margins: Level and stability vs peers

**B. COMPETITIVE COMPARISON**
- How do these metrics compare to top 3-5 competitors?
- How do they compare to industry averages?
- Is the company in the top quartile? Top decile?

**C. PRICING POWER**
- Historical pricing trends vs inflation
- Price increases without volume loss?
- Premium pricing vs alternatives? (quantify %)

**D. MARKET SHARE & GROWTH**
- Market share trend over 5-10 years
- Growth rate vs industry growth rate
- Customer retention/churn rates (if available)

═══════════════════════════════════════════════════════
SECTION 3: MOAT DURABILITY & TRAJECTORY
═══════════════════════════════════════════════════════

**A. SUSTAINABILITY ANALYSIS** (10-20 year horizon)
For each identified moat:
- What could erode or destroy this advantage?
- What technological disruptions pose risks?
- What regulatory changes could impact it?
- How defensible is it against well-funded competition?

**B. MOAT TRAJECTORY**
- Is the moat widening, stable, or narrowing?
- What evidence supports this direction?
- What is management doing to strengthen/widen the moat?
- R&D investments, M&A strategy, strategic initiatives?

**C. HISTORICAL MOAT EVOLUTION**
- What was the company's moat 10 years ago vs today?
- How has it successfully adapted or failed to adapt?
- Lessons from its competitive history?

═══════════════════════════════════════════════════════
SECTION 4: COMPETITIVE LANDSCAPE
═══════════════════════════════════════════════════════

**A. INDUSTRY STRUCTURE**
- Market concentration: HHI index, top 3/5/10 player share
- Industry growth rate and maturity stage
- Typical moat types in this industry
- Is this an industry where moats are common or rare?

**B. COMPETITOR ANALYSIS**
For top 3-5 competitors:
- Their moat types and strength
- Their strategic positioning
- Areas where they're stronger/weaker than {company_name}
- Competitive moves in the past 2-3 years

**C. THREAT ASSESSMENT**
- **New entrants**: Who could enter? What's stopping them?
- **Substitutes**: Alternative solutions? Technological shifts?
- **Supplier/buyer power**: Bargaining dynamics
- **Adjacent competitors**: Companies that could pivot into this space
- **Emerging threats**: Startups, new technologies, business model innovations

═══════════════════════════════════════════════════════
SECTION 5: SECTOR-SPECIFIC CONSIDERATIONS
═══════════════════════════════════════════════════════

Address relevant factors based on sector:

**IF TECHNOLOGY/SOFTWARE:**
- Platform dynamics and ecosystem lock-in
- Developer community and API adoption
- Cloud vs on-premise considerations
- Open source threats
- Technical debt and architecture advantages

**IF CONSUMER/RETAIL:**
- Brand equity and perception studies
- Distribution network advantages
- Shelf space and retailer relationships
- Customer lifetime value (CLV) metrics
- Social media presence and loyalty programs

**IF INDUSTRIALS/MANUFACTURING:**
- Customer stickiness through integration
- Service and parts revenue streams
- Technical expertise and application engineering
- Supply chain positioning
- Installed base advantages

**IF HEALTHCARE/PHARMA:**
- Pipeline strength and patent cliffs
- Clinical trial data and regulatory exclusivity
- Physician relationships and medical education
- Reimbursement dynamics
- Biosimilar/generic threats

**IF FINANCIAL SERVICES:**
- Regulatory capital advantages
- Distribution reach (branches, agents, digital)
- Risk management capabilities
- Customer acquisition costs vs lifetime value
- Technology infrastructure advantages

**IF ENERGY/UTILITIES:**
- Resource ownership and reserves
- Infrastructure assets and location
- Regulatory framework and rate structures
- Long-term contracts
- Transition risks (e.g., renewable energy shift)

**IF REAL ESTATE/REITs:**
- Property location quality (A/B/C)
- Tenant mix and lease duration
- Replacement cost vs market value
- Management track record
- Balance sheet strength for acquisitions
{sector_specific_section}

═══════════════════════════════════════════════════════
SECTION 6: BEAR CASE & RISK ANALYSIS
═══════════════════════════════════════════════════════

**A. STRONGEST ARGUMENTS AGAINST THE MOAT**
- What's the most credible threat to competitive advantage?
- Which moat is most vulnerable and why?
- What do skeptics/short sellers argue?

**B. SCENARIO ANALYSIS**
- Best case: Moat widens significantly (what drives this?)
- Base case: Moat remains stable (required conditions?)
- Worst case: Moat deteriorates or collapses (what triggers?)

**C. MONITORING FRAMEWORK**
- What are the 3-5 early warning signals to watch?
- What KPIs indicate moat strength/weakness?
- How frequently should moat be reassessed for this company?

═══════════════════════════════════════════════════════
SECTION 7: SYNTHESIS & INVESTMENT IMPLICATIONS
═══════════════════════════════════════════════════════

**A. OVERALL MOAT RATING**
☐ No Moat (commodity business, no sustainable advantage)
☐ Narrow Moat (slight advantages, vulnerable to competition)
☐ Moderate Moat (meaningful advantages, defensible for 5-10 years)
☐ Wide Moat (strong advantages, defensible for 10-20 years)
☐ Ultra-Wide Moat (exceptional advantages, defensible for 20+ years)

**B. CONFIDENCE LEVEL**
☐ Low (25-50%): Significant uncertainty about moat assessment
☐ Medium (50-75%): Reasonable confidence with some key unknowns
☐ High (75-90%): Strong confidence backed by clear evidence
☐ Very High (90%+): Overwhelming evidence of moat characteristics

**C. PRIMARY MOAT SOURCE**
Rank the moat sources from strongest to weakest (1-5)

**D. VALUATION IMPLICATIONS**
- Given moat strength, what P/E, EV/EBITDA, or other multiple premium is justified?
- What's the implied sustainable ROIC over 10+ years?
- What hurdle rate or discount rate is appropriate?
- What's a reasonable fair value range?

**E. INVESTMENT RECOMMENDATION**
- Is the moat adequately reflected in current valuation?
- Margin of safety analysis
- Expected return range over 3-5 years
- Position sizing recommendation based on moat strength + valuation
- Key catalysts to watch

**F. SUMMARY** (3-5 sentences)
Synthesize the core moat thesis in plain language suitable for an investment memo.

═══════════════════════════════════════════════════════

**Available Tools**: Use `get_fundamentals` for comprehensive company analysis, `get_balance_sheet`, `get_cashflow`, and `get_income_statement` for financial data to support your analysis. Provide concrete examples and evidence."""

        # Combine both prompts into a single comprehensive prompt
        combined_system_message = f"""Perform a detailed competitive moat analysis for {company_name} ({ticker}) operating in the {industry}/{sector} sector.

Generate ONE report with TWO major parts in a single response. Label them clearly as PART 1 and PART 2.

PART 1 — Quantitative Scoring Analysis
{system_message_scoring}

---

PART 2 — Qualitative Analysis
{system_message_qualitative}

**IMPORTANT INSTRUCTIONS:**
1. Use the available tools first to gather all necessary financial data.
2. Provide BOTH parts in a SINGLE message; do not separate into multiple responses.
3. Use clear headers exactly as: "PART 1 — Quantitative Scoring Analysis" and "PART 2 — Qualitative Analysis".
4. Ensure both parts rely on the same underlying data for consistency.
5. Be thorough and tie qualitative claims to concrete numbers where possible.
"""

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful AI assistant, collaborating with other assistants."
                    " Use the provided tools to progress towards answering the question."
                    " If you are unable to fully answer, that's OK; another assistant with different tools"
                    " will help where you left off. Execute what you can to make progress."
                    " If you or any other assistant has the FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** or deliverable,"
                    " prefix your response with FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** so the team knows to stop."
                    " You have access to the following tools: {tool_names}.\n{system_message}"
                    "For your reference, the current date is {current_date}. The company we want to look at is {ticker}",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        prompt = prompt.partial(system_message=combined_system_message)
        prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(ticker=ticker)

        chain = prompt | llm.bind_tools(tools)

        result = chain.invoke(state["messages"])

        report = ""

        if len(result.tool_calls) == 0:
            report = result.content

        return {
            "messages": [result],
            "moat_report": report,
        }

    return moat_analyst_node
