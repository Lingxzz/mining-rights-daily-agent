# System Architecture Diagram

```mermaid
flowchart TD
    User["User"] --> API["FastAPI /report"]
    API --> Graph["LangGraph StateGraph"]
    Graph --> Supervisor["Supervisor Agent"]
    Supervisor --> News["News Agent"]
    Supervisor --> Resource["Resource Agent"]
    Supervisor --> Price["Price Agent"]
    News --> NewsMCP["mining-news-mcp"]
    Resource --> PdfMCP["mineral-pdf-mcp"]
    Price --> PriceMCP["lme-price-mcp"]
    NewsMCP --> MiningRSS["Mining.com RSS"]
    NewsMCP --> GoogleRSS["Google News RSS"]
    PdfMCP --> PDF["NI43-101 PDF"]
    PriceMCP --> Mock["Mock Provider"]
    Mock -.future.-> LME["LME API"]
    Mock -.future.-> SHFE["SHFE API"]
    News --> Report["Report Agent"]
    Resource --> Report
    Price --> Report
    Report --> Markdown["Markdown Report"]
```
