# Use cases

```mermaid
flowchart LR
  Owner[Researcher and workspace owner]
  Operator[Private operator]
  subgraph Lab
    A([Create workspace and import])
    B([Review claims and page citations])
    C([Compare methods and investigate gaps])
    D([Profile data and freeze experiment])
    E([Approve or reject exact operations])
    F([Inspect runs and verification])
    G([Start or pause agent research])
    H([Export evidence])
    I([Provision worker and monitor status])
  end
  Owner --> A & B & C & D & E & F & G & H
  Operator --> I
  D --> E
  G --> E
  F --> H
```

The operator is a deployment responsibility. Authorization of research stays with the application owner.

[Diagram index](README.md)
