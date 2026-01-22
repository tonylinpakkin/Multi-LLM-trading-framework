# EDGAR MCP Integration Design

**Date:** 2026-01-22
**Status:** Draft
**Author:** Brainstorming session

## Overview

Integrate SEC EDGAR filings into the Multi-LLM Trading Framework via MCP (Model Context Protocol), using the existing `sec-edgar-mcp` server. This adds a new EDGAR Analyst agent that pre-processes SEC data for downstream Fundamentals and Moat analysts.

### Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Architecture | Hybrid (LangChain + MCP) | Keep existing tools, use MCP for new capabilities |
| MCP Scope | New data sources only (EDGAR) | Lowest risk, existing tools work well |
| MCP Server | Use `sec-edgar-mcp` as-is | Production-ready, built on EdgarTools |
| Integration Pattern | Dedicated EDGAR Analyst agent | Isolates MCP complexity to one agent |
| Workflow Position | Pre-processor for Fundamentals/Moat | SEC filings are primary source documents |
| Data Extraction | Comprehensive | Financials, risks, business, insider, institutional |
| Failure Handling | Cached fallback with staleness indicator | Reliability for trading decisions |

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     EXISTING WORKFLOW                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌──────────────┐    ┌─────────────────────────────────────┐   │
│  │ EDGAR Analyst│───▶│  Parallel Analysts                  │   │
│  │   (NEW)      │    │  ┌─────────┐ ┌─────────┐ ┌───────┐  │   │
│  │              │    │  │Fundmntls│ │  Moat   │ │Market │  │   │
│  │ MCP Client   │    │  │ +edgar  │ │ +edgar  │ │       │  │   │
│  └──────┬───────┘    │  └─────────┘ └─────────┘ └───────┘  │   │
│         │            │  ┌─────────┐ ┌─────────┐            │   │
│         │            │  │ Social  │ │  News   │            │   │
│         │            │  └─────────┘ └─────────┘            │   │
│         │            └─────────────────────────────────────┘   │
│         │                           │                          │
│         │                           ▼                          │
│         │            ┌─────────────────────────────────────┐   │
│         │            │  Research Debate → Trader → Risk    │   │
│         │            └─────────────────────────────────────┘   │
└─────────┼───────────────────────────────────────────────────────┘
          │
          ▼
┌─────────────────────┐     ┌─────────────────────┐
│  sec-edgar-mcp      │     │  Local SEC Cache    │
│  (External Server)  │◀───▶│  (SQLite/JSON)      │
│  - 10-K, 10-Q, 8-K  │     │  - Fallback data    │
│  - Form 4, 13F      │     │  - Staleness track  │
│  - XBRL financials  │     │                     │
└─────────────────────┘     └─────────────────────┘
```

### Graph Flow

```
                    START
                      │
         ┌────────────┼────────────┬────────────┐
         │            │            │            │
         ▼            ▼            ▼            ▼
     [EDGAR]      [Market]    [Social]      [News]
         │
    ┌────┴────┐
    ▼         ▼
[Fundmntls] [Moat]
    │         │
    └────┬────┘
         │
         ▼
   (join all analysts)
         │
         ▼
   [Research Debate]
         │
         ▼
      [Trader]
         │
         ▼
    [Risk Debate]
```

## EDGAR Analyst Agent

**Location:** `src/agents/analysts/edgar_analyst.py`

**Role:** Pre-processor that extracts comprehensive SEC filing data and provides it to downstream analysts.

### Output Schema

```python
edgar_report = {
    "company_info": {
        "cik": str,
        "sic_code": str,
        "fiscal_year_end": str
    },
    "financials": {
        # From 10-K/10-Q XBRL
        "revenue": Decimal,
        "net_income": Decimal,
        "total_assets": Decimal,
        "total_debt": Decimal,
        "operating_cash_flow": Decimal,
        "filing_date": str,
        "period": str  # "FY2024" or "Q3-2024"
    },
    "risk_factors": [str],           # Top 5-10 material risks
    "business_description": str,      # Company overview from 10-K
    "competitive_landscape": str,     # Competition section summary
    "insider_transactions": [         # From Form 4
        {"name": str, "title": str, "transaction": str, "shares": int, "date": str}
    ],
    "institutional_holdings": [       # From 13F
        {"institution": str, "shares": int, "value": Decimal, "change_pct": float}
    ],
    "metadata": {
        "source": "mcp" | "cache",
        "staleness_days": int,        # 0 if fresh from MCP
        "retrieved_at": datetime
    }
}
```

### Downstream Integration

The `edgar_report` is injected into Fundamentals and Moat analyst prompts:

```python
# In fundamentals_analyst.py - prompt modification
"""
You have access to verified SEC filing data:
{edgar_report}

Use this as your PRIMARY source for financial metrics.
Cross-reference with real-time data from your tools.
"""
```

## MCP Client & Caching Layer

### MCP Client

**Location:** `src/mcp/edgar_client.py`

```python
class EdgarMCPClient:
    def __init__(self, server_url: str, cache: EdgarCache):
        self.server_url = server_url
        self.cache = cache
        self.timeout = 30  # seconds
        self.max_retries = 2

    async def get_company_filings(
        self,
        ticker: str,
        filing_types: list[str] = ["10-K", "10-Q", "4", "13F"]
    ) -> EdgarReport:
        # 1. Try MCP server
        # 2. On failure, fall back to cache
        # 3. Return with staleness metadata
```

### MCP Server Configuration

**Location:** `.mcp.json` (project root)

```json
{
  "mcpServers": {
    "sec-edgar": {
      "command": "uvx",
      "args": ["sec-edgar-mcp"],
      "env": {
        "SEC_EDGAR_USER_AGENT": "YourName (your.email@domain.com)"
      }
    }
  }
}
```

### Local Cache

**Location:** `src/mcp/edgar_cache.py`

**Storage:** SQLite database at `data/edgar_cache.db`

```sql
CREATE TABLE edgar_filings (
    ticker TEXT,
    filing_type TEXT,
    filing_date DATE,
    content JSON,
    retrieved_at TIMESTAMP,
    PRIMARY KEY (ticker, filing_type, filing_date)
);
```

**Cache Policy:**

| Filing Type | TTL | Rationale |
|-------------|-----|-----------|
| 10-K | 90 days | Annual filing, stable |
| 10-Q | 90 days | Quarterly filing |
| Form 4 | 7 days | Insider activity changes frequently |
| 13F | 45 days | Quarterly institutional filings |

## LangGraph Integration

### Graph Modification

**Location:** `src/graph/setup.py`

```python
# In GraphSetup.setup_graph()

# NEW: Add EDGAR analyst as entry point
workflow.add_node("edgar_analyst", edgar_analyst_node)

# MODIFIED: Update entry point and edges
workflow.add_edge(START, "edgar_analyst")

# EDGAR feeds into Fundamentals and Moat (parallel after EDGAR)
workflow.add_edge("edgar_analyst", "fundamentals_analyst")
workflow.add_edge("edgar_analyst", "moat_analyst")

# Other analysts still start from a parallel branch
workflow.add_edge(START, "market_analyst")
workflow.add_edge(START, "social_media_analyst")
workflow.add_edge(START, "news_analyst")
```

### State Extension

**Location:** `src/agents/utils/agent_states.py`

```python
class AgentState(MessagesState):
    # ... existing fields ...

    # NEW: EDGAR report for downstream consumption
    edgar_report: dict  # Structured SEC filing data
```

## Configuration

### Config Extension

**Location:** `src/default_config.py`

```python
DEFAULT_CONFIG = {
    # ... existing config ...

    # NEW: MCP configuration
    "mcp": {
        "edgar": {
            "enabled": True,
            "server_command": "uvx",
            "server_args": ["sec-edgar-mcp"],
            "user_agent": None,  # Required: "Name (email@domain.com)"
            "timeout_seconds": 30,
            "max_retries": 2,
        }
    },

    # NEW: Cache configuration
    "edgar_cache": {
        "enabled": True,
        "db_path": "data/edgar_cache.db",
        "ttl_days": {
            "10-K": 90,
            "10-Q": 90,
            "4": 7,
            "13F": 45,
        }
    }
}
```

### New Dependencies

**Location:** `pyproject.toml`

```toml
[project.dependencies]
# ... existing deps ...

# NEW: MCP integration
mcp = "^1.0.0"              # MCP Python SDK
sec-edgar-mcp = "^1.0.6"    # EDGAR MCP server (for local dev)
```

### Environment Setup

Required environment variable (SEC policy):

```bash
export SEC_EDGAR_USER_AGENT="YourName (your.email@domain.com)"
```

## Implementation Plan

### New Files

| File | Purpose |
|------|---------|
| `src/mcp/__init__.py` | Package init |
| `src/mcp/edgar_client.py` | MCP client wrapper |
| `src/mcp/edgar_cache.py` | SQLite caching layer |
| `src/agents/analysts/edgar_analyst.py` | EDGAR analyst agent |
| `.mcp.json` | MCP server configuration |

### Modified Files

| File | Change |
|------|--------|
| `src/agents/utils/agent_states.py` | Add `edgar_report: dict` field |
| `src/graph/setup.py` | Add EDGAR node, update edges |
| `src/graph/trading_graph.py` | Initialize EDGAR client, pass to graph |
| `src/agents/analysts/fundamentals_analyst.py` | Inject `edgar_report` into prompt |
| `src/agents/analysts/moat_analyst.py` | Inject `edgar_report` into prompt |
| `src/default_config.py` | Add MCP and cache config sections |
| `pyproject.toml` | Add `mcp` and `sec-edgar-mcp` dependencies |

## Risk Assessment

| Risk | Likelihood | Impact | Mitigation |
|------|------------|--------|------------|
| MCP server unavailable | Medium | High | Local cache fallback with staleness indicator |
| SEC rate limiting | Low | Medium | Caching reduces API calls; user-agent compliance |
| Data staleness | Medium | Low | Metadata tracks age; configurable TTLs |
| Integration complexity | Low | Medium | MCP isolated to single agent; existing tools unchanged |

## References

- [sec-edgar-mcp GitHub](https://github.com/stefanoamorelli/sec-edgar-mcp)
- [sec-edgar-mcp PyPI](https://pypi.org/project/sec-edgar-mcp/)
- [Official MCP Registry](https://registry.modelcontextprotocol.io/)
- [MCP Python SDK](https://modelcontextprotocol.io/docs/sdk/python)
