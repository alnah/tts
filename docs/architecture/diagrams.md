# Mermaid diagram templates

Copy a template and keep only the elements that answer your question. Delete the rest.

## Situation

Use a template when a diagram needs to answer one system question. Each template below starts with that question. For rules and diagram lifetimes, see [README.md](README.md).

## Problem

A diagram with too many boxes hides the answer. A copied template can also keep irrelevant elements. Start from the question, then remove every element that does not support it.

## Response

### System context

Question: who uses the system, and which external systems does it call?

```mermaid
C4Context
  title System context for <system>
  Person(user, "User", "Short description")
  System(system, "<System>", "Short description")
  Rel(user, system, "Uses")
```

### Container view

Question: which applications, services, or stores make up the system?

```mermaid
C4Container
  title Container diagram for <system>
  Person(user, "User")
  System_Boundary(boundary, "<System>") {
    Container(api, "API", "Technology", "Short description")
    ContainerDb(db, "Database", "Technology", "Stores data")
  }
  Rel(user, api, "Uses", "HTTPS")
  Rel(api, db, "Reads and writes", "SQL")
```

### Domain classes

Question: which classes and relations define a key domain area?

```mermaid
classDiagram
  class Order {
    +id: string
    +submit(): void
  }
  class Customer {
    +id: string
  }
  Customer "1" --> "*" Order : places
```

Use this template for a small area. Generate a larger class view from the code when possible.

### State machine

Question: which states exist, and which transitions are allowed?

```mermaid
stateDiagram-v2
  [*] --> Draft
  Draft --> Submitted: submit
  Submitted --> Accepted: approve
  Submitted --> Rejected: reject
  Accepted --> [*]
  Rejected --> [*]
```

### Call sequence

Question: which calls happen, in which order, and with which timeouts?

```mermaid
sequenceDiagram
  actor User
  participant API
  participant Service
  participant DB
  User->>API: POST /orders
  API->>Service: createOrder(data)
  Service->>DB: insert(order)
  DB-->>Service: order id
  Service-->>API: order
  API-->>User: 201 Created
```

## Evaluation

### Update rule

Change the diagram in the same pull request as the code. If the diagram no longer answers a question, delete it. Keep one question per diagram and link the diagram from its design document, ADR, or specification.
