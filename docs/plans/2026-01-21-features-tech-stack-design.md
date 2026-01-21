# Features Tech Stack Additions

## Context
The README Features section is capability-focused and does not explicitly list the core technologies that implement those capabilities. The user requested to add technology stacks under Features, with a preference for including data stack items.

## Goal
Add a small, readable tech stack callout inside the Features section that names the orchestration, data processing, and data source technologies already present in the codebase. Keep the list short and consistent with existing feature bullet style.

## Proposed Change
Add three new Feature bullets under "## Features":
- Orchestration Stack: LangGraph + LangChain
- Data Processing: Pandas + Stockstats
- Data Sources: Alpha Vantage, Yahoo Finance, Google News, Reddit

## Non-Goals
- Do not add a new standalone Tech Stack section.
- Do not expand into installation instructions or dependency lists.
- Do not duplicate the existing RAG Memory (ChromaDB) bullet.

## Rationale
A small set of explicit tech stack bullets improves clarity for readers who want to know what powers the system without forcing them to inspect the architecture diagram or code. Keeping the list short avoids clutter and maintains the existing features-first emphasis.

## Risks and Mitigations
- Risk: The Features list becomes too long. Mitigation: limit to three concise bullets and use short labels.
- Risk: Tech callouts drift from implementation. Mitigation: only list technologies already used in the repository.
