# How the agents work together

```mermaid
flowchart TD
    O(["OWNER • Scope and authorization"])
    C["COORDINATOR<br/>Contract • stage routing • evidence"]
    G["TASK GATE<br/>Validate • status • artifact hashes"]
    V["VIDEO AGENT<br/>References • storyboard • render"]
    S["SOFTWARE AGENT<br/>Code • tests • smoke check"]
    Q["INDEPENDENT QA<br/>Evidence for every check"]
    R(["ACCEPTED RESULT"])
    O -->|"Brief + required outputs"| C
    C -->|"Check stage readiness"| G
    G -->|"Only ready stage"| C
    C -->|"Media task"| V
    C -->|"Engineering task"| S
    V -->|"Artifacts + report"| Q
    S -->|"Artifacts + report"| Q
    Q -->|"Failed or unknown: defects"| C
    Q -->|"Verified checks"| G
    G -->|"All gates passed"| R
    C -.->|"Targeted correction"| V
    C -.->|"Targeted correction"| S
    R --> O
    classDef owner fill:#16324F,stroke:#7CA9D9,color:#fff
    classDef coord fill:#285B9C,stroke:#7CA9D9,color:#fff
    classDef gate fill:#146C62,stroke:#65CEC0,color:#fff
    classDef worker fill:#283D57,stroke:#7CA9D9,color:#fff
    classDef review fill:#6C472D,stroke:#E3AC76,color:#fff
    class O,R owner
    class C coord
    class G gate
    class V,S worker
    class Q review
```

| Role | Receives | Produces | Must not do |
|---|---|---|---|
| Owner | Findings, final result | Goal, authorization, changes | — |
| Coordinator | Goal, evidence, status | Contract, scoped task, gate record | Quietly weaken a requirement |
| Video agent | Approved media task, assets | Storyboard, pilot, render, QA notes | Approve itself or overwrite originals |
| Software agent | Approved engineering task, repo | Code, tests, entry-point evidence | Change unrelated scope or self-approve |
| Independent QA | Contract, actual artifacts | Per-check verdict, evidence, defects | Mark an unverified claim true |
| Gate CLI | Contract, reviewer report, files | Status, scoped prompts, hashes | Assert subjective quality automatically |

## Stage lifecycle

```mermaid
stateDiagram-v2
  [*] --> Contract
  Contract --> Ready: valid and predecessors accepted
  Ready --> Working: worker assigned
  Working --> Review: deliverables and evidence
  Review --> Rework: fail or unknown
  Rework --> Working: targeted correction
  Review --> Accepted: every check verified
  Accepted --> Ready: next stage unlocked
  Accepted --> Review: changed artifacts
  Accepted --> Finished: final stage accepted
  Finished --> [*]
```

## Handoff sequence

```mermaid
sequenceDiagram
    participant H as Owner
    participant C as Coordinator
    participant G as CLI gate
    participant W as Selected worker
    participant Q as QA
    H->>C: Goal, scope, deliverables
    C->>G: validate and status
    G-->>C: ready stage + prompt
    C->>W: Scoped assignment
    W-->>C: Artifacts and evidence
    C->>Q: Contract + actual artifacts
    Q-->>C: Review report
    C->>G: record review
    alt All checks pass
        G-->>C: unlock dependent stage
    else Failed or missing checks
        G-->>C: blocked
        C->>W: correction with findings
    end
    C-->>H: Verified result or precise blocker
```

Role packs are independent and optional. A user can invoke one skill without the coordinator or the local gate, but then the automated gate does not enforce the sequence. No hidden automation or account access is required.

