# MCP operations

```mermaid
sequenceDiagram
  participant S as Supervisor
  participant B as Private bridge
  participant M as In-process MCP session
  participant A as Scoped service
  participant D as SQL
  S->>B: Stage, owner and workflow
  B->>M: Register fixed permitted tools
  B->>M: Request typed operation
  M->>A: Check scope and budget
  alt Approved operation and valid inputs
    A->>D: Read or record authorized work
    D-->>A: Record references
    A-->>M: Structured output
  else Invalid grant or scope
    A-->>M: Refusal
  end
  M-->>B: Result and event
  B-->>S: Checkpoint input
```

No public tool port. The server does not expose arbitrary shell operations.

[Diagram index](README.md)
