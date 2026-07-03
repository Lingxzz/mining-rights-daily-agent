# Sequence Diagram

```mermaid
sequenceDiagram
    participant U as User
    participant A as FastAPI
    participant G as LangGraph
    participant S as Supervisor
    participant N as News Agent
    participant R as Resource Agent
    participant P as Price Agent
    participant M1 as mining-news-mcp
    participant M2 as mineral-pdf-mcp
    participant M3 as lme-price-mcp
    participant W as Report Agent

    U->>A: POST /report {mine}
    A->>G: ainvoke state
    G->>S: plan briefing
    par news
        G->>N: collect news
        N->>M1: search_news
        M1-->>N: articles
    and resources
        G->>R: extract resources
        R->>M2: extract_resources
        M2-->>R: indicated and inferred resources
    and prices
        G->>P: analyze trend
        P->>M3: get_trend
        M3-->>P: price trend
    end
    G->>W: combine outputs
    W-->>G: markdown report
    G-->>A: final_report
    A-->>U: {report}
```
