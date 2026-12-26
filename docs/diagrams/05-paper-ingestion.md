# Paper ingestion

```mermaid
flowchart TD
  B[Upload] --> V[Validate PDF size and page limits]
  L[URL or identifier] --> H[Check each destination and redirect]
  H --> V
  V --> Q[Scoped queue]
  Q --> P[Parse text and layout]
  P --> D{Insufficient text}
  D -->|yes and available| O[Tesseract OCR]
  D -->|no| F[Page records and media]
  O --> F
  F --> A{Configured model}
  A -->|yes| K[Validate cited findings]
  A -->|no| I[Queue indexing]
  K --> I
  Q -->|timeout| E[Failure and retry history]
```

Partial parsing and unavailable model features are surfaced independently.

[Diagram index](README.md)
