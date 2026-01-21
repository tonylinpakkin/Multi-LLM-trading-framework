# Multi-LLM Trading Platform
- A multi-agent LLM trading framework with MCP server support and multi-provider LLM integration.
- This project models an institutional investment research and decision workflow (analysis →      debate → risk review → trade plan). 
- Simulates a simplified fund‑house investment pipeline; it does not cover compliance, execution, or portfolio ops.

## Features

- **Multi-Agent Architecture**: Specialized agents for analysis

       - market_report with Market Analyst (price, volume, technicals)
       - sentiment_report with Social Media Analyst (Reddit, social trends)
       - news_report with News Analyst (articles, insider activity)
       - fundamentals_report withFundamentals Analyst (balance sheet, cash flow)
       - moat_report with Moat Analyst (competitive advantages)
       
- **MCP Servers**: Model Context Protocol integration for tool access
- **Multi-Provider LLMs**: OpenAI, Anthropic, Google, DeepSeek support
- **RAG Memory**: ChromaDB-based experience retrieval
- **Orchestration Stack**: LangGraph + LangChain
- **Data Processing**: Pandas + Stockstats
- **Data Sources**: Alpha Vantage, Yahoo Finance, Google News, Reddit

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     MULTI-LLM TRADING FRAMEWORK                             │
└─────────────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────────────┐
│                         LLM PROVIDER LAYER                                 │
├─────────────┬──────────┬──────────┬──────────┬─────────┬───────────────────┤
│   OpenAI    │Anthropic │  Google  │ DeepSeek │ Ollama  │   OpenRouter      │
│ (GPT-4, etc)│ (Claude) │ (Gemini) │          │ (Local) │  (Multi-model)    │
└──────┬──────┴────┬─────┴─────┬────┴─────┬────┴────┬────┴────┬──────────────┘
       │           │           │          │         │         │
       └───────────┴───────────┴──────────┴─────────┴─────────┘
                              │
                    ┌─────────▼─────────┐
                    │  LLM Configuration│
                    │  - Deep Thinking  │
                    │  - Quick Thinking │
                    └─────────┬─────────┘
                              │
┌─────────────────────────────▼─────────────────────────────────────────────┐
│                        TRADING AGENTS GRAPH                               │
│                        (LangGraph Orchestration)                          │
└───────────────────────────────────────────────────────────────────────────┘
                              │
       ┌──────────────────────┼────────────────────┐
       │                     │                     │
┌──────▼───────┐      ┌──────▼──────┐      ┌───────▼────────┐
│  GraphSetup  │      │ Conditional │      │  Propagator    │
│              │      │   Logic     │      │                │
└──────────────┘      └─────────────┘      └────────────────┘
       │                      │                     │
       │              ┌───────▼────────┐            │
       │              │   Reflector    │            │
       │              │(Post-Decision) │            │
       │              └────────────────┘            │
       │                      │                     │
       │              ┌───────▼────────┐            │
       │              │SignalProcessor │            │
       │              └────────────────┘            │
       │                                            │
┌──────▼─────────────────────────────────────────────────────────────────────┐
│                        AGENT WORKFLOW LAYERS                               │
└────────────────────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────────────────┐
│  LAYER 1: MARKET ANALYSTS (Parallel Data Collection)                      │
├──────────────┬──────────────┬──────────────┬──────────────┬───────────────┤
│   Market     │   Social     │    News      │ Fundamentals │     Moat      │
│  Analyst     │    Media     │   Analyst    │   Analyst    │   Analyst     │
│              │   Analyst    │              │              │               │
│ - Price data │ - Sentiment  │ - Articles   │ - Balance    │ - Competitive │
│ - Volume     │ - Reddit     │ - Insider    │   Sheet      │   Advantages  │
│ - Technical  │ - Social     │   trades     │ - Cash Flow  │ - Barriers to │
│   indicators │   trends     │ - Global     │ - Income     │   Entry       │
│              │              │   events     │   Statement  │ - Durability  │
└──────┬───────┴──────┬───────┴──────┬───────┴──────┬───────┴───────┬───────┘
       │              │              │              │               │
       │         ┌────▼──────────────▼──────────────▼───────────────▼────┐
       │         │            TOOL NODES (MCP Integration)               │
       │         │  - get_stock_data    - get_fundamentals               │
       │         │  - get_indicators    - get_balance_sheet              │
       │         │  - get_news          - get_cashflow                   │
       │         │  - get_insider_*     - get_income_statement           │
       │         └───────────────────────────────────────────────────────┘
       │                                  │
┌──────▼──────────────────────────────────▼──────────────────────────────────┐
│  LAYER 2: INVESTMENT RESEARCH (Debate & Analysis)                          │
├──────────────────────────────┬─────────────────────────────────────────────┤
│      Bull Researcher         │         Bear Researcher                     │
│  - Bullish arguments         │     - Bearish arguments                     │
│  - Growth potential          │     - Risk factors                          │
│  - Positive catalysts        │     - Downside scenarios                    │
│  - RAG Memory (ChromaDB)     │     - RAG Memory (ChromaDB)                 │
└──────────────┬───────────────┴───────────────┬─────────────────────────────┘
               │                               │
               │   ┌───────────────────────┐   │
               └───►  Investment Debate    ◄───┘
                   │  (Multi-round loop)   │
                   │  Max 5 iterations     │
                   └───────────┬───────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────────────────┐
│                       Research Manager (Judge)                              │
│  - Evaluates bull vs bear arguments                                         │
│  - Makes investment recommendation                                          │
│  - Uses deep thinking LLM                                                   │
│  - RAG Memory (ChromaDB)                                                    │
└─────────────────────────────┬───────────────────────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────────────────────┐
│  LAYER 3: TRADE PLANNING                                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                            Trader Agent                                     │
│  - Converts research into actionable trade plan                             │
│  - Position sizing                                                          │
│  - Entry/exit strategies                                                    │
│  - RAG Memory (ChromaDB)                                                    │
└─────────────────────────────┬───────────────────────────────────────────────┘
                              │
┌─────────────────────────────▼───────────────────────────────────────────────┐
│  LAYER 4: RISK ANALYSIS (Multi-perspective Debate)                          │
├──────────────────┬──────────────────┬───────────────────────────────────────┤
│ Risky Debator    │ Neutral Debator  │    Safe Debator                       │
│ (Aggressive)     │ (Balanced)       │    (Conservative)                     │
│ - High returns   │ - Moderate risk  │    - Capital preservation             │
│ - Growth focus   │ - Balanced view  │    - Risk mitigation                  │
└────────┬─────────┴───────┬──────────┴──────────┬────────────────────────────┘
         │                 │                     │
         │   ┌─────────────▼────────────────┐    │
         └───►   Risk Analysis Debate       ◄────┘
             │   (Multi-round loop)         │
             │   Max 3 iterations           │
             └──────────────┬───────────────┘
                            │
┌───────────────────────────▼─────────────────────────────────────────────────┐
│                       Risk Manager (Final Judge)                            │
│  - Evaluates risk perspectives                                              │
│  - Final trade decision: BUY/SELL/HOLD                                      │
│  - Position sizing adjustments                                              │
│  - Uses deep thinking LLM                                                   │
│  - RAG Memory (ChromaDB)                                                    │
└─────────────────────────────┬───────────────────────────────────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ Final Decision   │
                    │ & Signal Output  │
                    └──────────────────┘

┌────────────────────────────────────────────────────────────────────────────┐
│                        DATA SOURCES LAYER                                  │
├──────────────┬──────────────┬──────────────┬──────────────┬────────────────┤
│ Alpha Vantage│ Yahoo Finance│ Google News  │   Reddit     │   Local Cache  │
│ - Stock data │ - Real-time  │ - Articles   │ - Sentiment  │ - Data cache   │
│ - Indicators │   prices     │ - Global     │ - Community  │ - Results      │
│ - Financials │ - Historical │   events     │   discussions│   storage      │
│ - News       │   data       │              │              │                │
└──────────────┴──────────────┴──────────────┴──────────────┴────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                      MEMORY & RAG SYSTEM                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│                          ChromaDB                                           │
│  ┌──────────────┬──────────────┬──────────────┬──────────────────────────┐  │
│  │ Bull Memory  │ Bear Memory  │Trader Memory │ Risk Manager Memory      │  │
│  │              │              │              │ Investment Judge Memory  │  │
│  └──────────────┴──────────────┴──────────────┴──────────────────────────┘  │
│                                                                             │
│  Embedding Models:                                                          │
│  - OpenAI: text-embedding-3-small                                           │
│  - Ollama: nomic-embed-text                                                 │
│  - Google: text-embedding-004                                               │
└─────────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────────┐
│                         OUTPUT & LOGGING                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  - State logging (JSON format)                                              │
│  - Agent reports (market, sentiment, news, fundamentals, moat)              │
│  - Investment debate history                                                │
│  - Risk debate history                                                      │
│  - Final trade decisions                                                    │
│  - Reflection & learning feedback                                           │
└─────────────────────────────────────────────────────────────────────────────┘

KEY FEATURES:
═══════════════
• Multi-Agent Architecture: Specialized agents for different analysis aspects
• Multi-LLM Support: OpenAI, Anthropic, Google, DeepSeek, Ollama, OpenRouter
• RAG Memory: ChromaDB-based experience retrieval for continuous learning
• MCP Integration: Model Context Protocol for tool access
• Debate Mechanisms: Bull/Bear research debate, Risk analysis debate
• Reflection System: Post-decision learning and memory updates
• Data Abstraction: Pluggable data sources (Alpha Vantage, Yahoo, etc.)
```

## Attribution

This project builds upon
[TradingAgents](https://github.com/TauricResearch/TradingAgents)
by Tauric Research, licensed under Apache 2.0.

### My Contributions

This fork extends the original TradingAgents framework with the following enhancements:

#### 1. Multi-LLM Provider Support
- **Extended LLM Integration**: Added support for 6 LLM providers beyond the original OpenAI-only implementation
  - Anthropic (Claude models)
  - Google (Gemini models)
  - DeepSeek
  - Ollama (local models)
  - OpenRouter (multi-model gateway)
- **Dual-Model Architecture**: Configurable "deep thinking" and "quick thinking" models for optimized performance and cost
- **Provider-Specific Configuration**: Backend URL customization for each provider

#### 2. New Agent Roles
- **Moat Analyst**: Analyzes a company's competitive advantages (e.g., network effects, switching costs, intangibles, cost advantage, efficient scale), backs them with financial evidence, and produces a moat rating/report that feeds downstream research and trading decisions
- **Valuation Analyst**: Uses tools to pull company fundamentals and financial statements (plus insider activity where available) and produces a detailed fundamentals report with key metrics to inform trading decisions
- **Industry-Specific Guidance**: Added sector/industry lookup plus industry-specific fundamentals guidance

#### 3. Model Context Protocol (MCP) Integration
- **EDGAR MCP**: EDGAR (SEC filings) server implementation
- **Tool Node Architecture**: MCP-compatible tool nodes for each analyst category
- **Standardized Interfaces**: Abstract tool methods that work across all data vendors
- **Extensible Design**: Easy addition of new data sources and tools
