# Engineering drawings (illustrative, not rendered)

| Type | Coverage |
| --- | --- |
| Context/component | D1, R1-R5 |
| Data | D2, R1-R4 |
| Sequence | D3, R1-R3 |
| State | D4, R2-R4 |
| User flow | D5, R1-R5 |
| Trust boundary | D6, R5 |
| Deployment | D7, R4-R5 |
| Dependency | D8, T1-T5 |

## D1 — components and dependency boundaries

```mermaid
flowchart LR
    U1[Local operator] --> C1[C1 Browser UI]
    C1 -->|I1 I2 I3 HTTP| C2[C2 HTTP service]
    C2 -->|Validated transactions| C4[(C4 SQLite)]
    C3[C3 Local worker] -->|Conditional claim and update| C4
```

R1-R5: no direct browser-to-store access and no external queue.

## D2 — persistent identity and state

```mermaid
erDiagram
    JOB {
        string id PK
        string request_key UK
        string kind
        string status
        int attempts
        string error_summary
    }
```

R1-R4: unique request key within the one local store; error summary nullable; one durable record per job.

## D3 — submit, complete, retry

```mermaid
sequenceDiagram
    actor U1 as Local operator
    participant C1 as C1 UI
    participant C2 as C2 API
    participant C4 as C4 Store
    participant C3 as C3 Worker
    U1->>C1: Submit allowed kind
    C1->>C2: I1 request key and token
    C2->>C4: Validate and insert or find
    alt Duplicate key with changed payload
        C4-->>C2: Conflict
        C2-->>C1: 409 safe error
    else New or identical
        C4-->>C2: Job ID
        C2-->>C1: 201 or 200
        C3->>C4: Conditional claim
        C3->>C4: Complete or fail
    end
    U1->>C1: Retry failed job
    C1->>C2: I3 retry with token
    C2->>C4: Conditional failed-to-queued
    C4-->>C2: Result
    C2-->>C1: 200 or 409 or 404
```

R1-R3: API and worker use transactional state guards; existing records survive conflicting requests.

## D4 — legal state transitions

```mermaid
stateDiagram-v2
    [*] --> queued: submit
    queued --> running: claim and increment attempt
    running --> succeeded: completion
    running --> failed: handler error or restart
    failed --> queued: explicit retry
    succeeded --> [*]
```

R2-R4: no requeue of running or succeeded jobs; recovery is running -> failed, never direct replay.

## D5 — operator flow

```mermaid
flowchart TD
    Open[Open dashboard] --> Loading[Loading jobs]
    Loading -->|Fetch failed| Error[Safe error and retry fetch]
    Error --> Loading
    Loading -->|No jobs| Empty[Empty state and submit]
    Loading -->|Jobs exist| List[State list]
    Empty --> Submit[Submit allowed kind]
    List --> Submit
    Submit -->|Valid| Loading
    Submit -->|Rejected| Feedback[Accessible validation feedback]
    Feedback --> Submit
    List -->|Failed job selected| Retry[Retry action]
    Retry -->|200| Loading
    Retry -->|Conflict| Error
```

R1-R5: include keyboard-accessible controls, feedback and visible failures.

## D6 — trust boundary

```mermaid
flowchart LR
    Untrusted[Browser input and other origins]
    subgraph Host[Loopback service trust boundary]
        Gate[C2 Origin session CSRF and input validation]
        Store[(C4 SQLite)]
        Handler[C3 Allowlisted handler]
        Gate --> Store
        Handler --> Store
    end
    Untrusted -->|I1 I3 mutations| Gate
    Remote[Remote network] -.->|Not bound| Gate
```

R5: reject remote binding, invalid origins/tokens and unapproved kinds; no arbitrary execution. No claim that a diagram proves security.

## D7 — deployment and recovery

```mermaid
flowchart TB
    subgraph Device[One local device]
        Browser[C1 Browser]
        subgraph Process[Single server process]
            API[C2 Loopback API]
            Worker[C3 Single worker]
        end
        Disk[(C4 Persistent database file)]
        Browser --> API
        API --> Disk
        Worker --> Disk
    end
    Restart[Process restart] --> Recover[Mark running jobs failed]
    Recover --> Worker
```

R4-R5: durable store survives process restart; recovery precedes worker claims.

## D8 — implementation dependencies

```mermaid
flowchart LR
    T1[T1 contracts and store] --> T2[T2 API]
    T1 --> T3[T3 worker and recovery]
    T2 --> T4[T4 dashboard]
    T3 --> T4
    T4 --> T5[T5 integrated checks]
```

Tasks T1-T5 map to DECISIONS.md. T2/T3 may run in parallel only with a fixed shared-store contract and disjoint ownership.
