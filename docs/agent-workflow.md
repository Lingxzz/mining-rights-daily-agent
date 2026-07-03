# Agent Workflow Diagram

```mermaid
flowchart LR
    START((START)) --> Supervisor["Supervisor: plan, route, validate"]
    Supervisor --> News["News Agent"]
    Supervisor --> Resource["Resource Agent"]
    Supervisor --> Price["Price Agent"]
    News --> Report["Report Agent"]
    Resource --> Report
    Price --> Report
    Report --> END((END))
```
