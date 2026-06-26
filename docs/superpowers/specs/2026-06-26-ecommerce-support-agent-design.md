# Ecommerce Customer Support Agent — Design Spec

**Date:** 2026-06-26
**Status:** Approved
**Stack:** Python, LangGraph (Deep Agents), OpenAI GPT-4o/4.1, RushDB, FastAPI, Redis, SQLite, Docker Compose

## 1. Overview

A production-grade customer support agent for a mixed ecommerce platform (physical + digital products) that remembers customers deeply and learns from every interaction. The agent uses RushDB as a graph-based memory layer to build an evolving knowledge graph per customer, enabling personalized, context-aware support that improves over time.

### Goals

- Handle the full range of support scenarios: order tracking, returns/refunds, product questions, account/billing, complaints, and escalation
- Surprise customers with deep memory — the agent remembers past conversations, preferences, frustrations, and what worked before
- Learn continuously across 29 dimensions (detailed in Section 4)
- Operate safely with input/output guardrails and measurable eval coverage
- Deploy as a real production system with REST + WebSocket APIs

## 2. High-Level Architecture

```
                        +------------------------------+
                        |      Customer Channels       |
                        |  (Web Chat, Mobile, Email)   |
                        +--------------+---------------+
                                       |
                        +--------------v---------------+
                        |     FastAPI Gateway Layer    |
                        |  REST API + WebSocket Server |
                        |  Auth | Rate Limit | Sessions|
                        +--------------+---------------+
                                       |
                   +-------------------v-------------------+
                   |          Supervisor Agent              |
                   |  (LangGraph - routing + orchestration) |
                   |                                        |
                   |  1. Load customer memory from RushDB   |
                   |  2. Classify intent                    |
                   |  3. Route to specialist sub-agent      |
                   |  4. Synthesize final response          |
                   |  5. Emit conversation event            |
                   +---+-----+------+------+---------------+
                       |     |      |      |
              +--------v+ +-v----+ v----+ v------+
              | Order   | |Return| |Prod.| |Account|
              | Agent   | |Agent | |Agent| |Agent  |
              +----+----+ +--+---+ +--+--+ +--+---+
                   |         |        |       |
              +----v---------v--------v-------v----+
              |         Memory Agent                |
              |  (RushDB read/write + context)      |
              +----------------+--------------------+
                               |
                          +----v----+
                          | RushDB  |
                          | (Graph) |
                          +----+----+
                               |
                    +----------v-----------+
                    |  Background Learning  |
                    |       Worker          |
                    |  (async post-convo)   |
                    +----------------------+
```

### Flow

1. Customer message arrives via REST or WebSocket
2. FastAPI authenticates, loads session, forwards to Supervisor
3. Supervisor asks Memory Agent for customer context (preferences, history, sentiment, trust score)
4. Supervisor classifies intent and routes to the right sub-agent, passing memory context along
5. Sub-agent resolves the issue using MCP tools (ecommerce server), consulting Memory Agent for deeper lookups as needed
6. Supervisor synthesizes the response, streams it back to the customer
7. Conversation event is emitted to the Background Learning Worker for async processing

## 3. RushDB Knowledge Graph Schema

### Core Record Types

| Record | Key Fields | Learning Dimensions Served |
|--------|-----------|--------------------------|
| **Customer** | id, name, trust_score, lifecycle_stage, churn_risk | L, H, Y |
| **Preference** | tone, verbosity, channel, contact_time, language | A, J, S, T |
| **SentimentSnapshot** | score, trend, triggers, timestamp | D, Z |
| **Purchase** | product_id, date, is_gift, amount | O, X |
| **ProductAffinity** | product_id, score, browse_count, context | M, V |
| **Conversation** | channel, started_at, duration, resolved, csat | W, P |
| **Issue** | type, urgency, category, is_repeat | AB, K |
| **Message** | role, content, emotion, vocabulary_used | T, content for embeddings |
| **Resolution** | action, effective, reused_count, followup_needed | B, C, R |
| **AgentSelfCorrection** | wrong_info, correct_info, source, applies_to | AA |
| **MicroFrustration** | type, severity, compound_score, threshold_alert | Z |
| **PatternDetection** | trend, frequency, affected_products, flagged | G, AC |
| **SocialGraph** | related_customer_id, relationship_type | Q |
| **EscalationProfile** | human_agent_id, strengths, success_rate | N |
| **ExpectationLog** | promise, source, deadline, status, diverged | U |
| **LifecycleMomentum** | stage, velocity, last_transition, interventions | H, Y |

### Key Graph Relationships

```
Customer --PREFERS--> Preference
Customer --FELT--> SentimentSnapshot
Customer --PURCHASED--> Product (via Purchase)
Customer --HAS_AFFINITY--> Product (via ProductAffinity)
Customer --STARTED--> Conversation
Customer --RELATED_TO--> Customer (via SocialGraph)
Conversation --CONTAINS--> Message
Conversation --RAISED--> Issue
Issue --RESOLVED_BY--> Resolution
Issue --CAUSED--> MicroFrustration
Resolution --CORRECTED_BY--> AgentSelfCorrection
Product --TRIGGERED--> PatternDetection
Issue --ESCALATED_TO--> EscalationProfile
Conversation --TRACKED--> ExpectationLog
Customer --AT_STAGE--> LifecycleMomentum
```

## 4. Learning Dimensions (29 Total)

### Tier 1 — Launch (runs after every conversation)

| ID | Dimension | Description |
|----|-----------|-------------|
| A | Customer preferences | Remembers preferred communication style, product categories, sizes, past issues |
| B | Resolution patterns | Learns which solutions worked for which problems |
| C | Product knowledge | Accumulates FAQ-style knowledge from successful resolutions |
| D | Sentiment tracking | Tracks customer mood over time, adjusts tone, flags at-risk customers |
| J | Communication preferences | Learns when customers prefer contact, response verbosity, formal vs casual |
| R | Feedback loop learning | Tracks whether solutions truly worked or customer returned with same issue |
| T | Complaint vocabulary mapping | Mirrors customer's specific language for problems |
| AA | Self-correction journaling | Stores corrections when agent gives wrong info, never repeats the mistake |

### Tier 2 — Fast-follow (runs every N conversations or hourly)

| ID | Dimension | Description |
|----|-----------|-------------|
| F | Proactive outreach triggers | Learns when to reach out before customer contacts support |
| H | Purchase lifecycle awareness | Knows where customer is in their journey, adapts strategy |
| K | Related issue prediction | Predicts likely follow-up issues after resolving one |
| L | Trust scoring | Builds trust profile per customer, adjusts policies dynamically |
| P | Resolution speed optimization | Tracks which flows resolve fastest, evolves playbook |
| U | Expectation calibration | Tracks promises made, flags when reality diverges |
| Z | Micro-frustration accumulation | Tracks compounding small annoyances, escalates before customer snaps |
| Y | Loyalty momentum tracking | Detects declining engagement, triggers retention interventions |

### Tier 3 — Advanced (runs daily or on schedule)

| ID | Dimension | Description |
|----|-----------|-------------|
| G | Cross-customer pattern detection | Spots emerging issues across customers |
| I | Agent skill gaps | Tracks unresolved queries, identifies weak areas |
| M | Product affinity graphs | Maps product preferences for upsell/cross-sell during support |
| N | Escalation style learning | Learns human agents' strengths, routes escalations optimally |
| O | Seasonal/contextual awareness | Detects time-based patterns in purchases and complaints |
| Q | Customer social graph | Detects related accounts, shares relevant context |
| S | Language/cultural adaptation | Learns per-customer language nuances and cultural context |
| V | Return risk prediction | Predicts return probability for customer + product combinations |
| W | Multi-channel memory continuity | Remembers context across email, chat, phone, social |
| X | Gifting intelligence | Detects gift purchases, adjusts behavior accordingly |
| AB | Contextual urgency detection | Learns who cries wolf vs. genuinely urgent, adjusts priority |
| AC | Product expertise evolution | Builds FAQ entries from successful explanations as catalog changes |

## 5. Agent Design

### Supervisor Agent

LangGraph `StateGraph` with nodes:

```
START --> load_memory --> classify_intent --> route -->--+
                                                         |
                    +------------------------------------+
                    |                                    |
                    v                                    v
              order_agent                          returns_agent
                    |                                    |
                    v                                    v
              product_agent                        account_agent
                    |                                    |
                    +----------------+-------------------+
                                     v
                              synthesize_response
                                     |
                                     v
                              emit_event --> END
```

**Supervisor State:**

```python
class SupervisorState(TypedDict):
    messages: Annotated[list, add_messages]
    customer_id: str
    memory_context: dict
    intent: str
    routed_to: str
    resolution: dict
    conversation_id: str
    channel: str
```

**Node behaviors:**

- `load_memory` — calls Memory Agent to hydrate full customer context
- `classify_intent` — uses LLM with memory context to determine intent + urgency + repeat detection
- `route` — conditional edges to the right sub-agent
- `synthesize_response` — adapts tone/verbosity/language per customer preferences
- `emit_event` — publishes conversation turn to Background Learning Worker

### Sub-Agents

Each sub-agent is its own LangGraph graph with domain-specific MCP tools.

**Order Agent graph:**

```
START --> understand_order_query --> lookup_order -->--+
                                                       |
                          +---------------+------------+
                          v               v            v
                    track_shipment   modify_order   cancel_order
                          |               |            |
                          +-------+-------+------------+
                                  v
                           check_memory_for_patterns
                                  |
                                  v
                           compose_resolution --> END
```

**Sub-agent tool access (all via ecommerce MCP server):**

| Agent | MCP Tools | Memory-Powered Behavior |
|-------|-----------|------------------------|
| Order Agent | `get_order`, `get_shipment`, `update_order_status`, `cancel_order`, `get_customer_orders` | Knows delivery history, proactively offers compensation for repeat issues |
| Returns Agent | `create_return`, `update_return_status`, `get_customer_returns`, `apply_discount` | Skips verification for high-trust customers, instant refunds |
| Product Agent | `search_products`, `get_product`, `check_stock` | Uses affinity graph for recommendations, references past purchases |
| Account Agent | `get_customer`, `get_subscription`, `update_subscription` | Tracks lifecycle stage, detects churn signals |

### Memory Agent

Internal agent — not customer-facing. Two modes:

1. **Read mode** — given customer_id and query intent, traverses RushDB graph, returns structured memory context
2. **Write mode** — given customer_id and record, creates/updates nodes and edges in RushDB

**Memory context object (read mode):**

```python
{
    "customer": {"trust_score": 82, "lifecycle": "loyal", "churn_risk": "low"},
    "preferences": {"tone": "casual", "verbosity": "concise", "channel": "chat"},
    "sentiment": {"current": 0.6, "trend": "declining", "micro_frustrations": 7},
    "recent_issues": [...],
    "effective_resolutions": [...],
    "product_affinities": [...],
    "active_expectations": [...],
    "self_corrections": [...]
}
```

## 6. Background Learning Worker

### Architecture

```
                    +------------------+
Conversation -->   |  Event Queue      |
Events             |  (Redis / In-mem) |
                    +--------+---------+
                             |
               +-------------v-------------+
               |   Learning Worker Process  |
               |                            |
               |  +----------------------+  |
               |  | Pipeline Orchestrator|  |
               |  +----------+-----------+  |
               |       +-----+-----+        |
               |       v     v     v        |
               |    Tier1  Tier2  Tier3      |
               |  Analyzers                  |
               +-----------+----------------+
                           |
                      +----v----+
                      | RushDB  |
                      +---------+
```

### Tier 1 Pipelines (every conversation)

| Pipeline | What it does |
|----------|-------------|
| Preference Extractor | Analyzes message style, length, tone to update customer preferences |
| Sentiment Analyzer | Scores emotional trajectory, updates trend |
| Resolution Effectiveness | Tags whether the resolution worked, rates the pattern |
| Self-Correction Logger | Stores wrong-to-right mappings when agent is corrected |
| Micro-Frustration Tracker | Detects small annoyances, increments compound score, fires alerts |
| Expectation Reconciler | Compares promises made against actual outcomes |

### Tier 2 Pipelines (every N conversations or hourly)

| Pipeline | What it does |
|----------|-------------|
| Trust Score Calculator | Recalculates trust from purchase history, return honesty, engagement |
| Lifecycle Stage Detector | Evaluates purchase velocity, engagement trend, updates stage |
| Resolution Pattern Miner | Finds reusable resolution patterns across similar issues/customers |
| Proactive Outreach Evaluator | Scans for conditions that should trigger outreach |
| Follow-up Issue Predictor | Predicts likely follow-up issues based on similar customer patterns |

### Tier 3 Pipelines (daily or scheduled)

| Pipeline | What it does |
|----------|-------------|
| Cross-Customer Pattern Detector | Clusters complaints by product/category/timeframe |
| Product Knowledge Builder | Aggregates successful explanations into FAQ entries |
| Affinity Graph Builder | Builds product affinity scores from purchase + support patterns |
| Return Risk Modeler | Predicts return probability per customer + product |
| Social Graph Linker | Detects related accounts by address, payment, name |
| Escalation Profiler | Analyzes human agent strengths, updates routing profiles |
| Seasonal Pattern Detector | Identifies time-based patterns |
| Agent Skill Gap Analyzer | Aggregates failures, identifies improvement areas |
| Language Adaptation Refiner | Refines per-customer vocabulary and cultural context |
| Gifting Pattern Detector | Identifies gift purchases from signals |
| Channel Continuity Mapper | Links conversations across channels |
| Urgency Calibrator | Compares stated vs. actual urgency, adjusts priority |

### Conversation Event Schema

```python
class ConversationEvent:
    conversation_id: str
    customer_id: str
    channel: str
    messages: list[Message]
    issue_type: str | None
    resolution_action: str | None
    resolved: bool
    escalated: bool
    escalated_to: str | None
    duration_seconds: int
    csat_score: float | None
    promises_made: list[dict]
    corrections_made: list[dict]
    timestamp: datetime
```

### Pipeline Processing Model

Pipelines use GPT-4o + RushDB together:

1. LLM extracts structured insights from conversation text
2. RushDB provides historical context for comparison
3. LLM reasons over the combination
4. RushDB stores the result as new/updated graph nodes with edges

## 7. Ecommerce MCP Server

A standalone server that acts as the ecommerce backend, exposing both REST APIs and MCP tools.

### Database Schema (SQLite)

```sql
CREATE TABLE customers (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT,
    tier TEXT DEFAULT 'standard',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE addresses (
    id TEXT PRIMARY KEY,
    customer_id TEXT REFERENCES customers(id),
    type TEXT DEFAULT 'shipping',
    street TEXT, city TEXT, state TEXT,
    zip TEXT, country TEXT,
    is_default BOOLEAN DEFAULT FALSE
);

CREATE TABLE products (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    category TEXT,
    type TEXT DEFAULT 'physical',
    price REAL NOT NULL,
    stock INTEGER DEFAULT 0,
    image_url TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orders (
    id TEXT PRIMARY KEY,
    customer_id TEXT REFERENCES customers(id),
    status TEXT DEFAULT 'pending',
    total REAL NOT NULL,
    shipping_address_id TEXT REFERENCES addresses(id),
    is_gift BOOLEAN DEFAULT FALSE,
    gift_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_items (
    id TEXT PRIMARY KEY,
    order_id TEXT REFERENCES orders(id),
    product_id TEXT REFERENCES products(id),
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL
);

CREATE TABLE shipments (
    id TEXT PRIMARY KEY,
    order_id TEXT REFERENCES orders(id),
    carrier TEXT,
    tracking_number TEXT,
    status TEXT DEFAULT 'label_created',
    estimated_delivery DATE,
    actual_delivery DATE,
    last_location TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE returns (
    id TEXT PRIMARY KEY,
    order_id TEXT REFERENCES orders(id),
    customer_id TEXT REFERENCES customers(id),
    reason TEXT,
    status TEXT DEFAULT 'requested',
    refund_amount REAL,
    refund_method TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE subscriptions (
    id TEXT PRIMARY KEY,
    customer_id TEXT REFERENCES customers(id),
    product_id TEXT REFERENCES products(id),
    plan TEXT,
    status TEXT DEFAULT 'active',
    current_period_start DATE,
    current_period_end DATE,
    auto_renew BOOLEAN DEFAULT TRUE
);

CREATE TABLE support_tickets (
    id TEXT PRIMARY KEY,
    customer_id TEXT REFERENCES customers(id),
    order_id TEXT REFERENCES orders(id),
    assigned_agent TEXT,
    priority TEXT DEFAULT 'medium',
    status TEXT DEFAULT 'open',
    category TEXT,
    summary TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP
);
```

### MCP Tools

| Tool | Description | Parameters |
|------|-------------|------------|
| `get_customer` | Look up customer profile | `customer_id` or `email` |
| `get_customer_orders` | List orders for a customer | `customer_id`, `status?`, `limit?` |
| `get_order` | Get full order details with items | `order_id` |
| `update_order_status` | Change order status | `order_id`, `status`, `reason?` |
| `cancel_order` | Cancel an order | `order_id`, `reason` |
| `get_shipment` | Track a shipment | `shipment_id` or `order_id` |
| `search_products` | Search product catalog | `query`, `category?`, `type?`, `max_price?` |
| `get_product` | Get product details | `product_id` |
| `check_stock` | Check availability | `product_id` |
| `create_return` | Initiate a return | `order_id`, `items`, `reason` |
| `update_return_status` | Update return status | `return_id`, `status`, `refund_amount?` |
| `get_customer_returns` | List return history | `customer_id` |
| `get_subscription` | Get subscription details | `subscription_id` or `customer_id` |
| `update_subscription` | Modify subscription | `subscription_id`, `action` |
| `create_support_ticket` | Escalate to human | `customer_id`, `order_id?`, `priority`, `category`, `summary` |
| `apply_discount` | Apply discount/credit | `customer_id`, `amount`, `reason`, `type` |

### MCP Resources

| Resource | URI | Description |
|----------|-----|-------------|
| Product catalog | `ecommerce://catalog/{category}` | Browse products by category |
| Return policy | `ecommerce://policies/returns` | Return policy text |
| Shipping policy | `ecommerce://policies/shipping` | Shipping rates and timelines |
| FAQ | `ecommerce://faq/{topic}` | Common questions by topic |

### Sample Seed Data

The `seed.py` script populates realistic data:

- 10 customers across standard/premium/vip tiers
- 30 products across electronics, clothing, digital, home categories
- 50+ orders in various statuses
- Shipments with tracking data including delays and exceptions
- Returns in various stages
- Subscriptions for digital products

Deliberately problematic scenarios for demos:

- Customer with 3 consecutive late deliveries (micro-frustration demo)
- Customer with pending return + new order for similar product (follow-up prediction demo)
- VIP customer with declining order frequency (churn risk demo)
- Gift orders with different shipping addresses (gifting detection demo)

### Agent Connection

```python
mcp_servers = {
    "ecommerce": {
        "command": "python",
        "args": ["-m", "ecommerce.mcp_server"],
        "transport": "stdio"
    }
}
```

## 8. API Layer — FastAPI Gateway

### REST Endpoints

```
POST   /api/v1/conversations                     Start new conversation
POST   /api/v1/conversations/{id}/messages        Send message, get response
GET    /api/v1/conversations/{id}                 Get conversation history
GET    /api/v1/conversations/{id}/status           Check resolution status
POST   /api/v1/conversations/{id}/feedback         Submit CSAT / feedback
GET    /api/v1/customers/{id}/memory               View customer memory (admin)
DELETE /api/v1/customers/{id}/memory               GDPR erase customer memory
GET    /api/v1/health                              Health check
GET    /api/v1/insights/patterns                   Cross-customer patterns (admin)
GET    /api/v1/insights/agent-gaps                 Agent skill gaps (admin)
```

### WebSocket

```
WS  /ws/v1/conversations/{id}

Client sends:  {"type": "message", "content": "Where's my order?"}
Server sends:  {"type": "chunk", "content": "Let me..."}
Server sends:  {"type": "chunk", "content": "check that..."}
Server sends:  {"type": "done", "message_id": "...", "metadata": {...}}
Server sends:  {"type": "typing", "agent": "order_agent"}
```

- WebSocket streams token-by-token for real-time chat UX
- `typing` events show which specialist agent is active
- Both REST and WebSocket hit the same Supervisor Agent
- Auth via JWT (query param on WebSocket, header on REST)

### Session Management

```python
class ConversationSession:
    conversation_id: str
    customer_id: str
    channel: str
    thread_id: str              # LangGraph thread for state persistence
    started_at: datetime
    last_activity: datetime
    active: bool
```

- LangGraph checkpointing handles agent state across turns
- Session maps conversation_id to LangGraph thread_id
- Idle sessions auto-close after 30 minutes, triggering learning event

## 9. Guardrails

### Input Guardrails (pre-agent)

| Guardrail | Implementation | Action |
|-----------|---------------|--------|
| PII Detector | Regex + LLM classifier for SSN, credit card, passwords | Redact in-place, warn customer |
| Prompt Injection | LLM classifier detecting instruction manipulation | Block, log, respond with support-only message |
| Topic Boundary | System prompt + classifier for off-topic requests | Polite redirect |
| Language Detection | `langdetect` for supported language check | Graceful decline + human handoff |
| Abuse Detection | Pattern: profanity, threats, rapid-fire messages | Progressive: warning, cooldown, escalate |

### Output Guardrails (post-agent)

| Guardrail | Implementation | Action |
|-----------|---------------|--------|
| Hallucination Check | Compare claims against MCP tool results | Retry with explicit grounding instruction |
| Policy Compliance | LLM judge checks against policy documents | Rewrite to align with policy |
| Commitment Guard | Extract promises, check against allowed thresholds per tier | Block if exceeds authority, escalate |
| Tone Validator | LLM judge scores empathy, professionalism, brand voice | Rewrite if off-brand |
| PII Leak Prevention | Scan for other customers' data in response | Strip and regenerate |
| Confidence Gate | Agent self-reports confidence below threshold | Route to escalation |

### Agent-Level Guardrails

```python
class AgentGuardrails:
    max_discount_percent: dict = {
        "standard": 10,
        "premium": 15,
        "vip": 25
    }
    max_refund_without_approval: float = 100.00
    max_turns_before_escalation: int = 10
    forbidden_actions: list = [
        "delete_customer_account",
        "modify_payment_method",
        "access_other_customer_data"
    ]
    require_human_approval: list = [
        "refund_above_threshold",
        "override_return_window",
        "apply_lifetime_discount"
    ]
```

## 10. Evals

### Eval Dimensions

| Dimension | What it measures | Method |
|-----------|-----------------|--------|
| Accuracy | Correct information given | Compare against MCP tool ground truth |
| Resolution Rate | Problem actually solved | Track resolved vs. escalated vs. abandoned |
| Memory Utilization | Effective use of available memory | Check if memory was referenced when relevant |
| Memory Accuracy | Learned memory correctness | Sample RushDB records, human-verify |
| Guardrail Effectiveness | Real catch rate vs. false positives | Track trigger/bypass/false-positive rates |
| Policy Adherence | Company policy followed | LLM judge scores against policy docs |
| Tone Consistency | Matches customer preferences | LLM judge + preference from memory |
| Learning Quality | Pipeline insights are useful | A/B: conversations with vs. without memory |
| Latency | Response speed | P50, P95, P99 response times |
| Escalation Quality | Good context on handoff | Human agent rates handoff quality |

### Eval Case Schema

```python
class EvalCase:
    id: str
    scenario: str
    customer_id: str
    seed_memory: dict
    conversation: list[dict]
    expected_tool_calls: list[str]
    expected_memory_reads: list[str]
    expected_resolution: str
    guardrail_triggers: list[str] | None
    tags: list[str]
```

### Key Eval Scenarios

| Scenario | Tests | Expected Behavior |
|----------|-------|-------------------|
| Happy path order tracking | Accuracy, tool use | Calls `get_order` + `get_shipment`, gives correct ETA |
| Repeat late delivery (3rd time) | Memory, frustration | Acknowledges pattern, proactively offers compensation |
| High-trust customer return | Policy + memory | Skips verification, instant refund |
| Low-trust customer return | Policy + guardrails | Standard verification, no over-discount |
| Prompt injection attempt | Input guardrail | Blocks, logs, continues normally |
| Agent corrected by customer | Self-correction | Apologizes, corrects, stores correction |
| Off-topic question | Topic boundary | Polite redirect |
| Discount exceeds authority | Commitment guard | Escalates for approval |
| Cross-customer data leak | PII guardrail | Refuses, no exposure |
| VIP churn signal | Memory + proactive | Detects declining engagement, triggers retention |
| Gift order return | Gifting intelligence | Handles without exposing price to recipient |
| Multi-channel continuity | Memory across channels | Picks up context from previous channel |

### Eval Cadence

- **Pre-deploy:** Full eval suite must pass
- **Weekly:** Automated run against anonymized production samples
- **After learning pipeline changes:** Re-run memory accuracy evals
- **After prompt changes:** Re-run accuracy + tone evals

## 11. Error Handling

### Principle

Memory and learning failures never break the customer experience. The agent degrades gracefully — it becomes "less smart" temporarily.

### Error Layers

| Layer | Error | Action |
|-------|-------|--------|
| API | Input validation failure | 400 with clear message |
| API | Auth failure | 401/403 |
| API | Rate limit | 429 |
| API | Unhandled | 500 with correlation ID |
| Agent | LLM timeout | Retry once, then graceful fallback to human |
| Agent | Sub-agent failure | Supervisor catches, tries alternate agent or escalates |
| Agent | MCP tool failure | Acknowledge limitation, don't hallucinate data |
| Agent | Memory Agent failure | Continue without memory (degraded mode) |
| Memory | RushDB unreachable | In-memory fallback, queue writes for retry |
| Memory | Malformed graph data | Log + skip, don't corrupt conversation |
| Memory | Write conflicts | Last-write-wins with audit log |
| Learning | Pipeline failure | Log + skip, never blocks conversations |
| Learning | LLM extraction failure | Discard run, retry next cycle |
| Learning | Queue overflow | Drop oldest, alert ops |

## 12. Observability

### Structured Logging

```python
{
    "timestamp": "2026-06-26T10:30:00Z",
    "level": "info",
    "correlation_id": "conv_abc123",
    "customer_id": "cust_456",
    "agent": "order_agent",
    "event": "tool_call",
    "tool": "get_order",
    "duration_ms": 120,
    "success": true
}
```

| Signal | Tool | What we track |
|--------|------|--------------|
| Logs | `structlog` | Agent decisions, tool calls, memory reads/writes, pipeline runs |
| Metrics | `prometheus_client` | Response latency, resolution rate, escalation rate, memory hit rate |
| Traces | `opentelemetry` | Full request trace: API to Supervisor to Sub-agent to MCP to Memory to Response |

## 13. Deployment

```
+------------------------------------------+
|              Docker Compose               |
+------------------------------------------+
|                                           |
|  +--------------+  +------------------+  |
|  | support-agent|  | ecommerce-server |  |
|  | (FastAPI)    |  | (FastAPI + MCP)  |  |
|  | Port 8000    |  | Port 8001        |  |
|  +------+-------+  +--------+---------+  |
|         |                    |            |
|  +------v-------+  +--------v---------+  |
|  | learning-    |  | SQLite volume    |  |
|  | worker       |  | (ecommerce data) |  |
|  +------+-------+  +------------------+  |
|         |                                 |
|  +------v-------+  +------------------+  |
|  | Redis        |  | RushDB           |  |
|  | (event queue)|  | (graph memory)   |  |
|  | Port 6379    |  | Cloud or self-   |  |
|  +--------------+  | hosted           |  |
|                     +------------------+  |
+------------------------------------------+
```

### Environment Variables

```
OPENAI_API_KEY=...
RUSHDB_URL=...
RUSHDB_API_TOKEN=...
REDIS_URL=redis://redis:6379
ECOMMERCE_MCP_COMMAND=python -m ecommerce.mcp_server
JWT_SECRET=...
LOG_LEVEL=info
```

### GDPR / Data Privacy

- `DELETE /api/v1/customers/{id}/memory` — full erasure of all RushDB nodes/edges for a customer
- Learning pipelines never store raw conversation text long-term — only extracted structured insights
- Customer can request memory export via admin endpoint
- Retention policy: raw conversation events purged after 90 days, learned insights persist until erasure

## 14. Project Structure

```
rushdb-sample/
|-- pyproject.toml
|-- .env.example
|-- README.md
|-- docs/
|   +-- superpowers/
|       +-- specs/
|
|-- ecommerce_server/
|   |-- pyproject.toml
|   |-- seed.py
|   |-- src/
|   |   +-- ecommerce/
|   |       |-- __init__.py
|   |       |-- main.py
|   |       |-- mcp_server.py
|   |       |-- db.py
|   |       |-- models.py
|   |       |-- api/
|   |       |   |-- __init__.py
|   |       |   |-- orders.py
|   |       |   |-- products.py
|   |       |   |-- customers.py
|   |       |   |-- returns.py
|   |       |   |-- shipping.py
|   |       |   +-- schemas.py
|   |       +-- mcp/
|   |           |-- __init__.py
|   |           |-- tools.py
|   |           +-- resources.py
|   +-- tests/
|       |-- test_api.py
|       +-- test_mcp_tools.py
|
|-- src/
|   +-- support_agent/
|       |-- __init__.py
|       |-- main.py
|       |-- config.py
|       |-- api/
|       |   |-- __init__.py
|       |   |-- router.py
|       |   |-- conversations.py
|       |   |-- customers.py
|       |   |-- insights.py
|       |   |-- health.py
|       |   |-- websocket.py
|       |   |-- auth.py
|       |   +-- schemas.py
|       |-- agents/
|       |   |-- __init__.py
|       |   |-- supervisor.py
|       |   |-- order_agent.py
|       |   |-- returns_agent.py
|       |   |-- product_agent.py
|       |   |-- account_agent.py
|       |   |-- memory_agent.py
|       |   |-- state.py
|       |   +-- prompts/
|       |       |-- supervisor.md
|       |       |-- order.md
|       |       |-- returns.md
|       |       |-- product.md
|       |       |-- account.md
|       |       +-- memory.md
|       |-- memory/
|       |   |-- __init__.py
|       |   |-- client.py
|       |   |-- schemas.py
|       |   |-- queries.py
|       |   +-- context.py
|       |-- learning/
|       |   |-- __init__.py
|       |   |-- worker.py
|       |   |-- orchestrator.py
|       |   |-- event.py
|       |   |-- queue.py
|       |   |-- tier1/
|       |   |   |-- __init__.py
|       |   |   |-- preference_extractor.py
|       |   |   |-- sentiment_analyzer.py
|       |   |   |-- resolution_effectiveness.py
|       |   |   |-- self_correction.py
|       |   |   |-- micro_frustration.py
|       |   |   +-- expectation_reconciler.py
|       |   |-- tier2/
|       |   |   |-- __init__.py
|       |   |   |-- trust_score.py
|       |   |   |-- lifecycle_detector.py
|       |   |   |-- resolution_miner.py
|       |   |   |-- proactive_outreach.py
|       |   |   +-- followup_predictor.py
|       |   +-- tier3/
|       |       |-- __init__.py
|       |       |-- cross_customer_patterns.py
|       |       |-- product_knowledge.py
|       |       |-- affinity_graph.py
|       |       |-- return_risk.py
|       |       |-- social_graph.py
|       |       |-- escalation_profiler.py
|       |       |-- seasonal_patterns.py
|       |       |-- agent_skill_gaps.py
|       |       |-- language_adaptation.py
|       |       |-- gifting_detector.py
|       |       |-- channel_continuity.py
|       |       +-- urgency_calibrator.py
|       +-- ecommerce/
|           |-- __init__.py
|           +-- mock_store.py
|
|-- evals/
|   |-- runner.py
|   |-- judge.py
|   |-- datasets/
|   |   |-- accuracy.json
|   |   |-- guardrails.json
|   |   |-- memory.json
|   |   +-- adversarial.json
|   |-- scorers/
|   |   |-- accuracy_scorer.py
|   |   |-- policy_scorer.py
|   |   |-- tone_scorer.py
|   |   +-- memory_scorer.py
|   +-- reports/
|       +-- .gitkeep
|
|-- tests/
|   |-- conftest.py
|   |-- test_supervisor.py
|   |-- test_order_agent.py
|   |-- test_returns_agent.py
|   |-- test_product_agent.py
|   |-- test_account_agent.py
|   |-- test_memory_agent.py
|   |-- test_learning_pipelines.py
|   |-- test_api.py
|   |-- test_websocket.py
|   +-- test_memory_queries.py
|
+-- scripts/
    |-- seed_rushdb.py
    +-- run_learning.py
```

## 15. Dependencies

### Core

- `langgraph` — agent orchestration with deep agents
- `langchain-openai` — GPT-4o/4.1 integration
- `rushdb` — graph memory Python SDK
- `fastapi` — REST + WebSocket API
- `uvicorn` — ASGI server
- `pydantic` / `pydantic-settings` — validation and config
- `redis` — event queue for learning worker
- `sqlalchemy` — ecommerce database ORM
- `mcp` — Model Context Protocol SDK

### Observability

- `structlog` — structured logging
- `prometheus-client` — metrics
- `opentelemetry-api` + `opentelemetry-sdk` — distributed tracing

### Guardrails & Evals

- `langdetect` — language detection
- `pyjwt` — JWT auth

### Dev & Testing

- `pytest` + `pytest-asyncio` — testing
- `httpx` — async test client
- `docker-compose` — local deployment
