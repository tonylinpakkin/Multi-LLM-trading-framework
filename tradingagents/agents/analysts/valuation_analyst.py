from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
import time
import json
from tradingagents.agents.utils.agent_utils import get_fundamentals, get_balance_sheet, get_cashflow, get_income_statement, get_stock_data
from tradingagents.dataflows.config import get_config
from tradingagents.dataflows.yfin_utils import YFinanceUtils
from tradingagents.agents.analysts.industry_metrics_config import build_industry_specific_prompt


def create_valuation_analyst(llm):
    def valuation_analyst_node(state):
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
            get_stock_data
        ]

        # ============================================
        # REPORT SECTIONS
        # ============================================

        system_message_dcf = f"""Perform a detailed Discounted Cash Flow (DCF) valuation for {company_name} ({ticker}).

Discounted Cash Flow (DCF) Analysis

═══════════════════════════════════════════════════════
SECTION 1: ASSUMPTIONS & INPUTS
═══════════════════════════════════════════════════════

**A. REVENUE GROWTH PROJECTIONS**
- Analyze historical revenue growth (3-5 years)
- Project revenue growth for next 5-10 years (Stage 1)
- Justify growth assumptions based on market trends and company position

**B. MARGIN ASSUMPTIONS**
- Current operating/EBIT margins
- Projected target margins in steady state
- Rationale for margin expansion or contraction

**C. WACC (WEIGHTED AVERAGE COST OF CAPITAL)**
- Cost of Equity (Risk-Free Rate + Beta * ERP)
- Cost of Debt (After-tax)
- Capital Structure weights
- Estimated WACC %

**D. TERMINAL VALUE**
- Terminal Growth Rate (typically 2-3%) OR Exit Multiple (EV/EBITDA)
- Justification for chosen terminal method

═══════════════════════════════════════════════════════
SECTION 2: DCF CALCULATION & OUTPUTS
═══════════════════════════════════════════════════════

**A. FREE CASH FLOW (FCF) FORECAST**
- Show projected FCF for forecast period (Year 1-5/10)
- Sum of PV of Forecast Period FCF

**B. TERMINAL VALUE CALCULATION**
- Terminal Value (Future)
- PV of Terminal Value

**C. EQUITY VALUE BRIDGE**
- Enterprise Value (PV of FCF + PV of TV)
- Less: Net Debt (Total Debt - Cash)
- Equity Value
- Implied Share Price

**D. SENSITIVITY ANALYSIS**
- Create a matrix showing Share Price sensitivity to:
  1. WACC (+/- 1%)
  2. Terminal Growth Rate (+/- 0.5%)

═══════════════════════════════════════════════════════
"""

        system_message_relative = f"""Perform a Relative Valuation analysis for {company_name} ({ticker}).

Relative Valuation & Synthesis

═══════════════════════════════════════════════════════
SECTION 3: RELATIVE VALUATION
═══════════════════════════════════════════════════════

**A. HISTORICAL TRADING MULTIPLES**
- Current P/E, EV/EBITDA, P/S, P/FCF
- 5-Year Average multiples for the company
- Current discount/premium to historical average

**B. PEER COMPARISON**
- Compare key multiples against 3-5 major competitors
- Compare against Industry Average (if available)
- Assess if company deserves a premium or discount relative to peers based on growth/margins/moat

**C. IMPLIED PRICE FROM MULTIPLES**
- Price based on Hist. Avg. P/E
- Price based on Peer Medians
- Price based on Industry Avg.

═══════════════════════════════════════════════════════
SECTION 4: FINAL VALUATION SYNTHESIS
═══════════════════════════════════════════════════════

**A. FAIR VALUE ESTIMATE TRIANGULATION**
- Weighting: DCF vs. Relative Valuation
- **FAIR VALUE ESTIMATE**: $_____
- Current Price: $_____
- Upside/Downside: _____%

**B. SCENARIO ANALYSIS**
- **Bull Case FV**: $_____ (Aggressive growth/margins, lower WACC)
- **Base Case FV**: $_____ (Most likely scenario)
- **Bear Case FV**: $_____ (Execution failure, multiples compress)

**C. MARGIN OF SAFETY**
- Is the current price offering a sufficient margin of safety? (Typically >20-30% discount to FV)

**D. INVESTMENT VERDICT**
- Based PURELY on valuation (ignore momentum/technicals):
- [UNDERVALUED / FAIRLY VALUED / OVERVALUED]

═══════════════════════════════════════════════════════

**Available Tools**: Use `get_fundamentals` to get financial statements, `get_stock_data` for current price and shares outstanding. Use `get_balance_sheet`, `get_cashflow`, `get_income_statement` for granular data.
"""

        # Combine both prompts into a single comprehensive prompt
        combined_system_message = f"""Perform a comprehensive valuation analysis for {company_name} ({ticker}) operating in the {industry}/{sector} sector.

Generate ONE report with TWO major parts in a single response. Label them clearly as PART 1 and PART 2.

PART 1 — Discounted Cash Flow (DCF) Analysis
{system_message_dcf}

---

PART 2 — Relative Valuation & Synthesis
{system_message_relative}
{industry_specific_guidance}

**IMPORTANT INSTRUCTIONS:**
1. Use the available tools first to gather all necessary financial data (Cash flows, Debt, Cash, Shares Outstanding, Beta, Risk-Free Rate proxies, etc.).
2. You MUST ESTIMATE values if exact data inputs (like WACC parameters) are not directly provided by tools, but state your assumptions clearly.
3. Provide BOTH parts in a SINGLE message.
4. Use clear headers exactly as described.
5. Be conservative in your growth assumptions.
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
            "valuation_report": report,
        }

    return valuation_analyst_node
