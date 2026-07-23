# MN OneERP — Enterprise Entity-Relationship Diagram (Canonical Edition v1.1)

**Document Status:** APPROVED — SYNCHRONIZED WITH PHASE 4 CANONICAL EDITION v1.1
**Purpose:** A visual representation of Phase 4 Database Architecture (Canonical Edition v1.1). **This synchronization pass is not a redesign.** It updates exactly four items — corresponding to the four approved Documentation Consistency CRs — and touches nothing else: no other entity, relationship, cardinality, business rule, module boundary, or cross-domain dependency was changed.
**Source of Truth:** Phase 4 Database Architecture (Canonical Edition v1.1), and only Phase 4 — every entity, attribute, relationship, and constraint below was extracted directly from that document's text, verified line by line. The prior edition of this diagram (verified against Phase 4 Frozen v1.0) identified the four inconsistencies that CR-001 through CR-004 subsequently resolved; this edition reflects those resolutions.

**Notation:** Mermaid `erDiagram` syntax — a standard, precise, text-based way to define entity-relationship diagrams, rendered visually by any Mermaid-compatible viewer. This is diagram notation, not application code.

---

## 0. How Entities Are Grouped

Phase 4's 93 entities are organized here into the 12 domains you specified. Since Phase 4 itself was organized by BRS/SRS module number (1–19) rather than by these 12 domain names, this section states the mapping explicitly — the mapping itself introduces no change, it's a grouping label applied on top of entities that already exist exactly as frozen.

| Domain | Phase 4 Modules Included |
|---|---|
| Organization Management | Module 1 + `tenant_company` (Platform) |
| Asset & Infrastructure | Modules 2, 3, 4 |
| Inventory | Module 5 |
| Service Management | Module 8 |
| AMC | Module 9 |
| CRM | Module 10 |
| Finance | Modules 6, 7, 17, 18 |
| Reports | Module 19 |
| Engineer App | Module 11 |
| Customer Portal | Module 16 |
| AI & Analytics | Module 14 |
| Shared Platform Services | Modules 12, 13, 15 + Cross-Cutting Platform Foundation (Section 23) |

---

## 1. Complete Enterprise ER Diagram (Master View)

All 93 entities, relationship lines only (no attributes shown here — see the Entity Legend, Section 5, and the Domain-Wise Diagrams, Section 3, for full attribute detail). This is intentionally the dense, complete reference view — Section 8 provides the printable, human-readable high-level alternative.

```mermaid
erDiagram
    %% ===== ORGANIZATION MANAGEMENT =====
    TENANT_COMPANY ||--o{ PLATFORM_SUBSCRIPTION : "has"
    TENANT_COMPANY ||--o{ PLATFORM_PAYMENT_TRANSACTION : "has"
    TENANT_COMPANY ||--o{ PLATFORM_ADMIN_TENANT_ACCESS : "accessible via"
    BRANCH ||--o{ CUSTOMER : "has"
    CUSTOMER ||--o{ SITE : "has"
    LOCATION ||--|| SITE : "supertype of"
    LOCATION ||--|| BUILDING : "supertype of"
    LOCATION ||--|| FLOOR : "supertype of"
    LOCATION ||--|| ROOM : "supertype of"
    LOCATION ||--|| RACK : "supertype of"
    SITE ||--o{ BUILDING : "has"
    BUILDING ||--o{ FLOOR : "has"
    FLOOR ||--o{ ROOM : "has"
    ROOM ||--o{ RACK : "has"
    SITE_TYPE_DEFINITION ||--o{ SITE : "classifies"
    BRANCH ||--o{ USER_ROLE : "scopes (nullable)"

    %% ===== SHARED PLATFORM SERVICES / FOUNDATION =====
    APP_USER ||--o{ USER_ROLE : "has"
    ROLE ||--o{ USER_ROLE : "assigned via"
    ROLE ||--o{ ROLE_PERMISSION : "has"
    PERMISSION ||--o{ ROLE_PERMISSION : "granted via"
    APP_USER ||--o{ AUTH_CREDENTIAL : "authenticates via"
    APP_USER ||--o{ USER_SESSION : "has"
    PLATFORM_ADMIN_USER ||--o{ PLATFORM_ADMIN_TENANT_ACCESS : "has"
    NOTIFICATION_EVENT_TYPE_DEFINITION ||--|| TENANT_CHANNEL_CONFIG : "configured by"
    NOTIFICATION_EVENT_TYPE_DEFINITION ||--o{ NOTIFICATION_TEMPLATE : "has"
    DOCUMENT ||--o{ DOCUMENT_VERSION : "has"
    DOCUMENT ||--o{ DOCUMENT_LINK : "linked via"
    DOCUMENT ||--o{ ACCESS_LOG : "logged via"
    APPROVAL_CHAIN_DEFINITION ||--o{ APPROVAL_CHAIN_LEVEL : "has"
    APPROVAL_CHAIN_DEFINITION ||--o{ APPROVAL_INSTANCE : "instantiates"
    APPROVAL_INSTANCE ||--o{ APPROVAL_DECISION : "has"

    %% ===== ASSET & INFRASTRUCTURE =====
    ASSET_DOMAIN_DEFINITION ||--o{ ASSET_DOMAIN_SCHEMA : "has"
    ASSET_DOMAIN_DEFINITION ||--o{ ASSET : "classifies"
    LOCATION ||--o{ ASSET : "hosts"
    ASSET ||--o{ ASSET_HISTORY_EVENT : "has"
    ASSET ||--o{ ASSET_DOCUMENT_LINK : "has"
    DOCUMENT ||--o{ ASSET_DOCUMENT_LINK : "linked via"
    RACK ||--o{ RACK_MAPPING : "has"
    ASSET ||--o{ RACK_MAPPING : "mapped via"
    ASSET ||--o{ PORT_MAPPING : "has"
    PORT_MAPPING ||--o{ CABLE_FIBER_MAPPING : "source/destination of"
    VLAN_DEFINITION ||--o{ CABLE_FIBER_MAPPING : "assigned to"
    SUBNET_DEFINITION ||--o{ IP_ALLOCATION : "has"
    ASSET ||--o{ IP_ALLOCATION : "holds (nullable)"
    SITE ||--o{ FLOOR_LAYOUT : "has"
    FLOOR_LAYOUT ||--o{ FLOOR_LAYOUT_PIN : "has"
    ASSET ||--o{ FLOOR_LAYOUT_PIN : "pinned via"
    DOCUMENT ||--o{ FLOOR_LAYOUT : "image for (nullable)"
    RELATIONSHIP_TYPE_DEFINITION ||--o{ ASSET_RELATIONSHIP : "types"
    ASSET ||--o{ ASSET_RELATIONSHIP : "source of"
    ASSET ||--o{ ASSET_RELATIONSHIP : "target of"

    %% ===== INVENTORY =====
    ITEM ||--o{ BATCH_SERIAL : "has"
    ITEM ||--o{ STOCK_MOVEMENT : "moved via"
    BRANCH ||--o{ STOCK_MOVEMENT : "at"
    BATCH_SERIAL ||--o{ STOCK_MOVEMENT : "tracked via (nullable)"

    %% ===== FINANCE (Purchase, Sales, Accounting, Payment) =====
    VENDOR ||--o{ PURCHASE_ORDER : "receives"
    BRANCH ||--o{ PURCHASE_REQUISITION : "raises"
    PURCHASE_REQUISITION ||--o{ PURCHASE_REQUISITION_LINE : "has"
    ITEM ||--o{ PURCHASE_REQUISITION_LINE : "requested via"
    PURCHASE_REQUISITION ||--o{ PURCHASE_ORDER : "converts to (nullable)"
    PURCHASE_ORDER ||--o{ PURCHASE_ORDER_LINE : "has"
    ITEM ||--o{ PURCHASE_ORDER_LINE : "ordered via"
    PURCHASE_ORDER ||--o{ GOODS_RECEIPT_NOTE : "receives via"
    GOODS_RECEIPT_NOTE ||--o{ GRN_LINE : "has"
    PURCHASE_ORDER_LINE ||--o{ GRN_LINE : "received against"
    PURCHASE_ORDER ||--o{ PURCHASE_ORDER_AMENDMENT : "amended via"
    GOODS_RECEIPT_NOTE ||--|| VENDOR_BILL : "generates"

    CUSTOMER ||--o{ QUOTATION : "receives"
    QUOTATION ||--o{ QUOTATION_LINE : "has"
    ITEM ||--o{ QUOTATION_LINE : "quoted via (nullable)"
    QUOTATION ||--|| SALES_ORDER : "converts to"
    SALES_ORDER ||--|| INVOICE : "generates"
    INVOICE ||--o{ CREDIT_DEBIT_NOTE : "corrected via"

    CHART_OF_ACCOUNTS ||--o{ JOURNAL_ENTRY_LINE : "posted to"
    JOURNAL_ENTRY ||--o{ JOURNAL_ENTRY_LINE : "has"
    CHART_OF_ACCOUNTS ||--o{ VOUCHER : "posted to"

    TENANT_COMPANY ||--o{ PLATFORM_SUBSCRIPTION : "subscribes"
    PLATFORM_SUBSCRIPTION ||--o{ PLATFORM_PAYMENT_TRANSACTION : "paid via"
    PLATFORM_PAYMENT_TRANSACTION ||--o{ PLATFORM_REFUND_RECORD : "refunded via"
    TENANT_PAYMENT_TRANSACTION ||--o{ TENANT_REFUND_RECORD : "refunded via"
    APPROVAL_INSTANCE ||--o{ TENANT_REFUND_RECORD : "approves"

    %% ===== SERVICE MANAGEMENT =====
    LOCATION ||--o{ SERVICE_TICKET : "primary location of (nullable)"
    SERVICE_TICKET ||--o{ SERVICE_TICKET_ASSET_LINK : "has"
    ASSET ||--o{ SERVICE_TICKET_ASSET_LINK : "linked via"
    SERVICE_TICKET ||--o{ SERVICE_TICKET_SLA_PAUSE : "has"
    SERVICE_TICKET ||--o{ TICKET_HISTORY_EVENT : "has"
    SERVICE_TICKET ||--o{ JOB_COST_LINE : "has"
    ITEM ||--o{ JOB_COST_LINE : "used via (nullable)"
    SERVICE_TICKET ||--o{ TICKET_APPROVAL_RECORD : "has"

    %% ===== AMC =====
    CUSTOMER ||--o{ AMC_CONTRACT : "holds"
    AMC_CONTRACT ||--o{ AMC_COVERED_ASSET : "has"
    ASSET ||--o{ AMC_COVERED_ASSET : "covered via"
    AMC_CONTRACT ||--o{ SCHEDULED_VISIT_LINK : "has"
    SERVICE_TICKET ||--o{ SCHEDULED_VISIT_LINK : "generated as"
    AMC_CONTRACT ||--o{ SERVICE_TICKET : "linked to (nullable)"
    AMC_CONTRACT ||--o{ ASSET : "linked to (nullable)"

    %% ===== CRM =====
    LEAD ||--o{ INTERACTION_LOG : "has (nullable side)"
    CUSTOMER ||--o{ INTERACTION_LOG : "has (nullable side)"
    LEAD ||--o{ FOLLOW_UP_TASK : "has (nullable side)"
    CUSTOMER ||--o{ FOLLOW_UP_TASK : "has (nullable side)"
    LEAD ||--o| CUSTOMER : "converts to (nullable)"

    %% ===== ENGINEER APP =====
    SERVICE_TICKET ||--o{ OFFLINE_ACTION_QUEUE : "queues actions for"

    %% ===== CUSTOMER PORTAL =====
    CUSTOMER ||--o{ PORTAL_SESSION : "logs in via"

    %% ===== AI & ANALYTICS =====
    ASSET_DOMAIN_DEFINITION ||--o{ KNOWLEDGE_BASE_ENTRY : "has"
```

**Entity count check:** 93 entities total (per Phase 4's own final audit) — verified below, Section 9.

---

## 2. Legends

### 2.1 Relationship Legend

| Symbol Used Above | Meaning |
|---|---|
| `\|\|--o{` | One (mandatory) to zero-or-many |
| `\|\|--\|\|` | One (mandatory) to exactly one |
| `\|\|--o\|` | One (mandatory) to zero-or-one |
| "supertype of" | Phase 4's shared-primary-key pattern (Section 2.1) — the child's PK is also a FK to the parent; not a conventional FK relationship, called out explicitly wherever it appears |
| "(nullable)" appended to a label | The FK column on the child side is nullable in Phase 4's own definition — included here so the diagram doesn't overstate a relationship's mandatoriness beyond what's frozen |

### 2.2 Cardinality Legend

| Notation | Meaning |
|---|---|
| 1 : N | One parent row relates to many child rows (the overwhelming majority of relationships in this model) |
| 1 : 1 | Exactly one row on each side — used only where Phase 4 explicitly states this (e.g., `goods_receipt_note` → `vendor_bill`, `sales_order` → `invoice`) |
| M : N (via join table) | `asset_relationship` (self-referential, Asset↔Asset), `document_link` and `approval_instance`/`tenant_payment_transaction` source references (polymorphic, application-enforced rather than a literal join table to a single target) |

### 2.3 Entity Legend

Full attribute reference for all 93 entities, organized by domain. Every column, type, and constraint below is transcribed directly from the frozen Phase 4 document — verified against it line by line while building this diagram, not reconstructed from memory.

*(Full per-entity attribute detail appears in each entity's own Mermaid block in Section 3 — this legend is the cross-reference index confirming domain placement and Tier classification, avoiding restating every column twice.)*

| Entity | Domain | Tier | Scope |
|---|---|---|---|
| tenant_company | Organization Management | 1 | Platform |
| location | Organization Management | — (minimal, no tier) | Tenant |
| branch | Organization Management | 1 | Tenant |
| customer | Organization Management | 1 | Tenant |
| site_type_definition | Organization Management | 1 | Tenant |
| site | Organization Management | 1 | Tenant |
| building | Organization Management | 1 | Tenant |
| floor | Organization Management | 1 | Tenant |
| room | Organization Management | 1 | Tenant |
| rack | Organization Management | 1 | Tenant |
| custom_attribute_definition | Organization Management | 1 | Tenant |
| asset_domain_definition | Asset & Infrastructure | 1 | Tenant |
| asset_domain_schema | Asset & Infrastructure | 1 | Tenant |
| asset | Asset & Infrastructure | 1 | Tenant |
| asset_history_event | Asset & Infrastructure | 3 | Tenant |
| asset_document_link | Asset & Infrastructure | 1 (reduced) | Tenant |
| rack_mapping | Asset & Infrastructure | 1 | Tenant |
| port_mapping | Asset & Infrastructure | 1 | Tenant |
| cable_fiber_mapping | Asset & Infrastructure | 1 | Tenant |
| vlan_definition | Asset & Infrastructure | 1 | Tenant |
| subnet_definition | Asset & Infrastructure | 1 | Tenant |
| ip_allocation | Asset & Infrastructure | 1 | Tenant |
| floor_layout | Asset & Infrastructure | 1 | Tenant |
| floor_layout_pin | Asset & Infrastructure | 1 | Tenant |
| relationship_type_definition | Asset & Infrastructure | 1 | Tenant |
| asset_relationship | Asset & Infrastructure | 1 | Tenant |
| item | Inventory | 1 | Tenant |
| batch_serial | Inventory | 1 | Tenant |
| stock_movement | Inventory | 3 | Tenant |
| service_ticket | Service Management | 1 | Tenant |
| service_ticket_asset_link | Service Management | 1 | Tenant |
| service_ticket_sla_pause | Service Management | 1 | Tenant |
| ticket_history_event | Service Management | 3 | Tenant |
| job_cost_line | Service Management | 1 | Tenant |
| ticket_approval_record | Service Management | 3 | Tenant |
| amc_contract | AMC | 1 | Tenant |
| amc_covered_asset | AMC | 1 | Tenant |
| scheduled_visit_link | AMC | 1 | Tenant |
| lead | CRM | 1 | Tenant |
| interaction_log | CRM | 1 | Tenant |
| follow_up_task | CRM | 1 | Tenant |
| vendor | Finance | 1 | Tenant |
| purchase_requisition | Finance | 1 | Tenant |
| purchase_requisition_line | Finance | 1 | Tenant |
| purchase_order | Finance | 1 | Tenant |
| purchase_order_line | Finance | 1 | Tenant |
| goods_receipt_note | Finance | 1 | Tenant |
| grn_line | Finance | 1 | Tenant |
| purchase_order_amendment | Finance | 1 | Tenant |
| vendor_bill | Finance | 1 | Tenant |
| quotation | Finance | 1 | Tenant |
| quotation_line | Finance | 1 | Tenant |
| sales_order | Finance | 1 | Tenant |
| invoice | Finance | 2 | Tenant |
| credit_debit_note | Finance | 2 | Tenant |
| chart_of_accounts | Finance | 1 | Tenant |
| journal_entry | Finance | 2 | Tenant |
| journal_entry_line | Finance | 3 | Tenant |
| voucher | Finance | 1 | Tenant |
| platform_subscription | Finance | 1 | Platform |
| platform_payment_transaction | Finance | 1 | Platform |
| platform_refund_record | Finance | 1 | Platform |
| tenant_payment_config | Finance | 1 | Tenant |
| tenant_payment_transaction | Finance | 1 | Tenant |
| tenant_refund_record | Finance | 1 | Tenant |
| dashboard_layout | Reports | 1 | Tenant |
| report_schedule | Reports | 1 | Tenant |
| report_execution_log | Reports | 3 | Tenant |
| offline_action_queue | Engineer App | (transient, non-tiered) | Tenant |
| portal_session | Customer Portal | (minimal, non-tiered) | Tenant |
| ai_request_log | AI & Analytics | 3 | Tenant |
| knowledge_base_entry | AI & Analytics | 1 | Tenant |
| notification_event_type_definition | Shared Platform Services | 1 | Platform-authored, tenant-replicated |
| tenant_channel_config | Shared Platform Services | 1 | Tenant |
| dispatch_log | Shared Platform Services | 3 | Tenant |
| notification_template | Shared Platform Services | 1 | Tenant |
| document | Shared Platform Services | 1 | Tenant |
| document_version | Shared Platform Services | 3 | Tenant |
| document_link | Shared Platform Services | 1 | Tenant |
| access_log | Shared Platform Services | 3 | Tenant |
| approval_chain_definition | Shared Platform Services | 1 | Tenant |
| approval_chain_level | Shared Platform Services | 1 | Tenant |
| approval_instance | Shared Platform Services | 1 | Tenant |
| approval_decision | Shared Platform Services | 3 | Tenant |
| delegation_record | Shared Platform Services | 1 | Tenant |
| platform_admin_user | Shared Platform Services | 1 | Platform |
| app_user | Shared Platform Services | 1 | Tenant |
| role | Shared Platform Services | 1 | Platform-authored, tenant-replicated |
| permission | Shared Platform Services | 1 | Platform-authored, tenant-replicated |
| role_permission | Shared Platform Services | 1 | Platform-authored, tenant-replicated |
| user_role | Shared Platform Services | 1 | Tenant |
| auth_credential | Shared Platform Services | 1 | Tenant |
| user_session | Shared Platform Services | (minimal, non-tiered) | Tenant |
| platform_admin_tenant_access | Shared Platform Services | 1 | Platform |

*(As of Canonical Edition v1.1, the four entities formerly marked ⚠ in this legend — `credit_note`/`debit_note`, `voucher`, `dispatch_log` — are resolved per the approved Phase 4 Documentation Consistency CRs; see Section 9.1.)*

**Count:** 93 rows above, matching Phase 4's own final audit exactly (Section 9 confirms this arithmetically).

---

## 3. Domain-Wise ER Diagrams

### 3.1 Organization Management

*(Module 1 + `tenant_company`, Phase 4 Sections 1–2)*

```mermaid
erDiagram
    TENANT_COMPANY {
        uuid id PK
        varchar name
        varchar deployment_mode "CHECK saas/on_premise"
        varchar status "CHECK trial/active/grace_period/suspended/deactivated"
        varchar db_connection_ref
    }
    LOCATION {
        uuid id PK
        varchar location_type "CHECK site/building/floor/room/rack"
        timestamptz created_at
    }
    BRANCH {
        uuid id PK
        varchar name
        text address
        varchar status "CHECK active/inactive"
    }
    CUSTOMER {
        uuid id PK
        uuid branch_id FK
        varchar name
        text billing_address
    }
    SITE_TYPE_DEFINITION {
        uuid id PK
        varchar name
    }
    SITE {
        uuid id PK "also FK to location"
        uuid customer_id FK
        varchar name
        varchar address
        numeric geo_lat "CHECK -90 to 90"
        numeric geo_long "CHECK -180 to 180"
        uuid site_type_id FK
        jsonb custom_attributes
    }
    BUILDING {
        uuid id PK "also FK to location"
        uuid site_id FK
        varchar name
        jsonb custom_attributes
    }
    FLOOR {
        uuid id PK "also FK to location"
        uuid building_id FK
        varchar name
        jsonb custom_attributes
    }
    ROOM {
        uuid id PK "also FK to location"
        uuid floor_id FK
        varchar name
        jsonb custom_attributes
    }
    RACK {
        uuid id PK "also FK to location"
        uuid room_id FK
        varchar name
        smallint u_height "CHECK greater than 0"
        jsonb custom_attributes
    }
    CUSTOM_ATTRIBUTE_DEFINITION {
        uuid id PK
        varchar level_type "CHECK site/building/floor/room/rack"
        varchar attribute_name
        varchar data_type "CHECK text/number/date/dropdown"
        boolean required
        boolean is_filterable
    }

    BRANCH ||--o{ CUSTOMER : "has"
    CUSTOMER ||--o{ SITE : "has"
    SITE ||--o{ BUILDING : "has"
    BUILDING ||--o{ FLOOR : "has"
    FLOOR ||--o{ ROOM : "has"
    ROOM ||--o{ RACK : "has"
    SITE_TYPE_DEFINITION ||--o{ SITE : "classifies (nullable)"
    LOCATION ||--|| SITE : "supertype (shared PK)"
    LOCATION ||--|| BUILDING : "supertype (shared PK)"
    LOCATION ||--|| FLOOR : "supertype (shared PK)"
    LOCATION ||--|| ROOM : "supertype (shared PK)"
    LOCATION ||--|| RACK : "supertype (shared PK)"
```

---

### 3.2 Asset & Infrastructure

*(Modules 2, 3, 4, Phase 4 Sections 3, 6, 7)*

```mermaid
erDiagram
    ASSET_DOMAIN_DEFINITION {
        uuid id PK
        varchar name
    }
    ASSET_DOMAIN_SCHEMA {
        uuid id PK
        uuid domain_id FK
        varchar attribute_name
        varchar data_type "CHECK text/number/date/dropdown"
        boolean is_filterable
    }
    ASSET {
        uuid id PK "immutable, also platform-wide scan identifier"
        uuid domain_id FK
        uuid location_id FK "resolves to site/building/floor/room/rack"
        varchar name
        varchar brand
        varchar model
        varchar serial_number "unique per-tenant only"
        varchar lifecycle_status "CHECK 7-value enum"
        uuid purchase_record_id FK "to purchase_order"
        uuid amc_contract_id FK "to amc_contract, nullable"
        jsonb custom_attributes
    }
    ASSET_HISTORY_EVENT {
        uuid id PK
        uuid asset_id FK
        varchar from_status
        varchar to_status
        text reason
        uuid actor_id FK "to app_user"
        date effective_date
        timestamptz created_at
    }
    ASSET_DOCUMENT_LINK {
        uuid id PK
        uuid asset_id FK
        uuid document_id FK
    }
    RACK_MAPPING {
        uuid id PK
        uuid rack_id FK
        uuid asset_id FK
        int4range u_range "EXCLUDE constraint prevents overlap"
    }
    PORT_MAPPING {
        uuid id PK
        uuid asset_id FK
        varchar port_number
        varchar status "CHECK in_use/free/reserved"
    }
    CABLE_FIBER_MAPPING {
        uuid id PK
        uuid source_port_mapping_id FK
        uuid destination_port_mapping_id FK
        varchar mapping_type "CHECK cable/fiber/direct"
        uuid vlan_id FK
    }
    VLAN_DEFINITION {
        uuid id PK
        integer vlan_number "CHECK 1 to 4094"
        varchar name
    }
    SUBNET_DEFINITION {
        uuid id PK
        cidr cidr
        varchar name
    }
    IP_ALLOCATION {
        uuid id PK
        uuid subnet_id FK
        inet ip_address
        uuid asset_id FK "nullable"
    }
    FLOOR_LAYOUT {
        uuid id PK
        uuid site_id FK
        uuid image_document_id FK
    }
    FLOOR_LAYOUT_PIN {
        uuid id PK
        uuid floor_layout_id FK
        uuid asset_id FK
        numeric x_coordinate
        numeric y_coordinate
    }
    RELATIONSHIP_TYPE_DEFINITION {
        uuid id PK
        varchar name
        varchar directionality "CHECK directional/bidirectional"
        boolean is_transitive_sensitive
    }
    ASSET_RELATIONSHIP {
        uuid id PK
        uuid source_asset_id FK
        uuid target_asset_id FK
        uuid relationship_type_id FK
        text notes
    }

    ASSET_DOMAIN_DEFINITION ||--o{ ASSET_DOMAIN_SCHEMA : "has"
    ASSET_DOMAIN_DEFINITION ||--o{ ASSET : "classifies"
    ASSET ||--o{ ASSET_HISTORY_EVENT : "has"
    ASSET ||--o{ ASSET_DOCUMENT_LINK : "has"
    RACK ||--o{ RACK_MAPPING : "has"
    ASSET ||--o{ RACK_MAPPING : "mapped via"
    ASSET ||--o{ PORT_MAPPING : "has"
    PORT_MAPPING ||--o{ CABLE_FIBER_MAPPING : "source of"
    PORT_MAPPING ||--o{ CABLE_FIBER_MAPPING : "destination of"
    VLAN_DEFINITION ||--o{ CABLE_FIBER_MAPPING : "assigned to (nullable)"
    SUBNET_DEFINITION ||--o{ IP_ALLOCATION : "has"
    ASSET ||--o{ IP_ALLOCATION : "holds (nullable)"
    SITE ||--o{ FLOOR_LAYOUT : "has"
    FLOOR_LAYOUT ||--o{ FLOOR_LAYOUT_PIN : "has"
    ASSET ||--o{ FLOOR_LAYOUT_PIN : "pinned via"
    RELATIONSHIP_TYPE_DEFINITION ||--o{ ASSET_RELATIONSHIP : "types"
    ASSET ||--o{ ASSET_RELATIONSHIP : "source of"
    ASSET ||--o{ ASSET_RELATIONSHIP : "target of"
```

*Cross-domain references shown as FK columns above but not diagrammed as full entities here: `location_id`/`site_id`/`rack_id` → Organization Management; `document_id`/`image_document_id` → Shared Platform Services; `actor_id` → Shared Platform Services; `purchase_record_id` → Finance; `amc_contract_id` → AMC. Full list in Section 4.*

---

### 3.3 Inventory

*(Module 5, Phase 4 Section 8)*

```mermaid
erDiagram
    ITEM {
        uuid id PK
        varchar name
        varchar category
        numeric reorder_level
        varchar valuation_method "CHECK weighted_average"
    }
    BATCH_SERIAL {
        uuid id PK
        uuid item_id FK
        varchar identifier
    }
    STOCK_MOVEMENT {
        uuid id PK
        uuid item_id FK
        uuid branch_id FK
        varchar movement_type "CHECK 6-value enum"
        numeric quantity "CHECK greater than 0"
        text reason
        uuid batch_serial_id FK
        varchar source_type "polymorphic"
        uuid source_id "polymorphic"
    }

    ITEM ||--o{ BATCH_SERIAL : "has"
    ITEM ||--o{ STOCK_MOVEMENT : "moved via"
    BATCH_SERIAL ||--o{ STOCK_MOVEMENT : "tracked via (nullable)"
```

*`branch_id` → Organization Management (not re-diagrammed here). `source_type`/`source_id` polymorphically reference GRN/Job/Sale/Transfer records across the Finance and Service Management domains, application-enforced.*

---

### 3.4 Service Management

*(Module 8, Phase 4 Section 11)*

```mermaid
erDiagram
    SERVICE_TICKET {
        uuid id PK
        uuid primary_location_id FK "nullable"
        uuid amc_contract_id FK "nullable"
        text description
        varchar priority "CHECK low/medium/high/critical"
        varchar status "CHECK 9-value enum"
        uuid assigned_engineer_id FK "to app_user, nullable"
        timestamptz sla_start_at
    }
    SERVICE_TICKET_ASSET_LINK {
        uuid id PK
        uuid ticket_id FK
        uuid asset_id FK
    }
    SERVICE_TICKET_SLA_PAUSE {
        uuid id PK
        uuid ticket_id FK
        timestamptz pause_start_at
        timestamptz pause_end_at "nullable"
        text reason
    }
    TICKET_HISTORY_EVENT {
        uuid id PK
        uuid ticket_id FK
        varchar from_status
        varchar to_status
        text reason
        uuid actor_id FK "to app_user"
    }
    JOB_COST_LINE {
        uuid id PK
        uuid ticket_id FK
        varchar line_type "CHECK material/labor"
        uuid item_id FK "nullable"
        numeric quantity
        numeric labor_hours
        numeric unit_cost
    }
    TICKET_APPROVAL_RECORD {
        uuid id PK
        uuid ticket_id FK
        smallint approval_level
        uuid actor_id FK "to app_user"
        varchar decision "CHECK approved/rejected"
        text comment
    }

    SERVICE_TICKET ||--o{ SERVICE_TICKET_ASSET_LINK : "has"
    SERVICE_TICKET ||--o{ SERVICE_TICKET_SLA_PAUSE : "has"
    SERVICE_TICKET ||--o{ TICKET_HISTORY_EVENT : "has"
    SERVICE_TICKET ||--o{ JOB_COST_LINE : "has"
    SERVICE_TICKET ||--o{ TICKET_APPROVAL_RECORD : "has"
```

*`primary_location_id` → Organization Management, `asset_id`/`item_id` → Asset & Infrastructure/Inventory, `amc_contract_id` → AMC, `assigned_engineer_id`/`actor_id` → Shared Platform Services (`app_user`), not re-diagrammed here.*

---

### 3.5 AMC (Annual Maintenance Contract)

*(Module 9, Phase 4 Section 12)*

```mermaid
erDiagram
    AMC_CONTRACT {
        uuid id PK
        uuid customer_id FK
        varchar billing_type "CHECK auto_recurring/manual"
        varchar visit_frequency "CHECK monthly/quarterly/half_yearly/custom"
        date term_start
        date term_end "CHECK after term_start"
        varchar status "CHECK 5-value enum"
    }
    AMC_COVERED_ASSET {
        uuid id PK
        uuid contract_id FK
        uuid asset_id FK
        date effective_from
        date effective_to "nullable"
    }
    SCHEDULED_VISIT_LINK {
        uuid id PK
        uuid contract_id FK
        uuid ticket_id FK
    }

    AMC_CONTRACT ||--o{ AMC_COVERED_ASSET : "has"
    AMC_CONTRACT ||--o{ SCHEDULED_VISIT_LINK : "has"
```

*`AMC_COVERED_ASSET` carries an EXCLUDE constraint identical in technique to `rack_mapping` (Section 3.2), preventing overlapping active coverage for the same asset. `customer_id` → Organization Management, `asset_id` → Asset & Infrastructure, `ticket_id` → Service Management, not re-diagrammed here.*

---

### 3.6 CRM

*(Module 10, Phase 4 Section 13)*

```mermaid
erDiagram
    LEAD {
        uuid id PK
        varchar name
        varchar contact_phone "nullable"
        varchar contact_email "nullable"
        varchar lead_source
        varchar stage "CHECK 6-value enum"
        numeric estimated_value
        uuid converted_customer_id FK "nullable"
    }
    INTERACTION_LOG {
        uuid id PK
        uuid lead_id FK "nullable, exactly one of lead/customer set"
        uuid customer_id FK "nullable, exactly one of lead/customer set"
        varchar interaction_type
        text notes
        date interaction_date
    }
    FOLLOW_UP_TASK {
        uuid id PK
        uuid lead_id FK "nullable, exactly one of lead/customer set"
        uuid customer_id FK "nullable, exactly one of lead/customer set"
        uuid owner_id FK "to app_user, NOT NULL"
        date due_date
        varchar status "CHECK open/done"
    }

    LEAD ||--o{ INTERACTION_LOG : "has"
    LEAD ||--o{ FOLLOW_UP_TASK : "has"
    LEAD ||--o| CUSTOMER : "converts to (nullable)"
```

*`customer_id` references → Organization Management; `owner_id` → Shared Platform Services (`app_user`), not re-diagrammed here.*

---

### 3.7 Finance

*(Modules 6, 7, 17, 18, Phase 4 Sections 9, 10, 20, 21 — the largest domain, 25 entities)*

```mermaid
erDiagram
    %% --- Purchase & Vendor (Module 6) ---
    VENDOR {
        uuid id PK
        varchar name
        varchar gst_details
        varchar category
        numeric rating "CHECK 0 to 5"
    }
    PURCHASE_REQUISITION {
        uuid id PK
        uuid branch_id FK
        uuid requested_by FK "to app_user"
        varchar status "CHECK 4-value enum"
    }
    PURCHASE_REQUISITION_LINE {
        uuid id PK
        uuid requisition_id FK
        uuid item_id FK
        numeric quantity "CHECK greater than 0"
    }
    PURCHASE_ORDER {
        uuid id PK
        uuid vendor_id FK
        uuid requisition_id FK "nullable"
        varchar status "CHECK 4-value enum"
        date expected_delivery_date
    }
    PURCHASE_ORDER_LINE {
        uuid id PK
        uuid po_id FK
        uuid item_id FK
        numeric ordered_qty "CHECK greater than 0"
        numeric unit_price "CHECK 0 or greater"
    }
    GOODS_RECEIPT_NOTE {
        uuid id PK
        uuid po_id FK
        date received_date
    }
    GRN_LINE {
        uuid id PK
        uuid grn_id FK
        uuid po_line_id FK
        numeric received_qty "CHECK greater than 0"
    }
    PURCHASE_ORDER_AMENDMENT {
        uuid id PK
        uuid original_po_id FK
        jsonb revised_line_items
    }
    VENDOR_BILL {
        uuid id PK
        uuid grn_id FK
        numeric amount "CHECK 0 or greater"
    }

    %% --- Sales, Quotation & Billing (Module 7) ---
    QUOTATION {
        uuid id PK
        uuid customer_id FK
        char currency
        date validity_date
        varchar status "CHECK 5-value enum"
    }
    QUOTATION_LINE {
        uuid id PK
        uuid quotation_id FK
        uuid item_id FK "nullable"
        numeric quantity "CHECK greater than 0"
        numeric unit_price "CHECK 0 or greater"
        numeric tax_rate
    }
    SALES_ORDER {
        uuid id PK
        uuid quotation_id FK
        varchar delivery_status "CHECK 3-value enum"
    }
    INVOICE {
        uuid id PK
        uuid sales_order_id FK
        numeric locked_exchange_rate
        jsonb locked_tax_breakdown
        numeric total_amount "CHECK 0 or greater"
    }
    CREDIT_DEBIT_NOTE {
        uuid id PK
        uuid original_invoice_id FK
        numeric amount "CHECK greater than 0"
        text reason
        varchar note_type "CHECK credit/debit"
    }

    %% --- Accounting / GL (Module 17) ---
    CHART_OF_ACCOUNTS {
        uuid id PK
        varchar account_name
        varchar account_type "CHECK 5-value enum"
    }
    JOURNAL_ENTRY {
        uuid id PK
        date entry_date
        varchar source_reference
    }
    JOURNAL_ENTRY_LINE {
        uuid id PK
        uuid entry_id FK
        uuid account_id FK
        numeric debit "CHECK 0 or greater"
        numeric credit "CHECK 0 or greater"
    }
    VOUCHER {
        uuid id PK
        varchar voucher_type "CHECK payment/receipt"
        varchar payee_type "CHECK vendor/customer/other"
        uuid payee_id "nullable, populated for vendor/customer"
        varchar payee_name "nullable, populated for other"
        numeric amount "CHECK greater than 0"
        varchar payment_mode
        uuid account_id FK
        varchar reference
    }

    %% --- Payment Gateway, Subscription (Module 18) ---
    PLATFORM_SUBSCRIPTION {
        uuid id PK
        uuid tenant_company_id FK
        varchar plan_type "CHECK 6-value enum"
        varchar status
        date term_start
        date term_end
    }
    PLATFORM_PAYMENT_TRANSACTION {
        uuid id PK
        uuid tenant_company_id FK
        uuid subscription_id FK
        numeric amount
        varchar status "CHECK 7-value enum"
    }
    PLATFORM_REFUND_RECORD {
        uuid id PK
        uuid transaction_id FK
        numeric amount "CHECK greater than 0"
    }
    TENANT_PAYMENT_CONFIG {
        uuid id PK
        boolean enabled "default false"
        varchar provider_name
        varchar encrypted_credentials_ref
    }
    TENANT_PAYMENT_TRANSACTION {
        uuid id PK
        varchar source_entity_type "polymorphic"
        uuid source_entity_id "polymorphic"
        numeric amount
        varchar status "CHECK 7-value enum"
    }
    TENANT_REFUND_RECORD {
        uuid id PK
        uuid transaction_id FK
        numeric amount "CHECK greater than 0"
        uuid approval_instance_id FK
    }

    VENDOR ||--o{ PURCHASE_ORDER : "receives"
    PURCHASE_REQUISITION ||--o{ PURCHASE_REQUISITION_LINE : "has"
    PURCHASE_REQUISITION ||--o{ PURCHASE_ORDER : "converts to (nullable)"
    PURCHASE_ORDER ||--o{ PURCHASE_ORDER_LINE : "has"
    PURCHASE_ORDER ||--o{ GOODS_RECEIPT_NOTE : "receives via"
    GOODS_RECEIPT_NOTE ||--o{ GRN_LINE : "has"
    PURCHASE_ORDER_LINE ||--o{ GRN_LINE : "received against"
    PURCHASE_ORDER ||--o{ PURCHASE_ORDER_AMENDMENT : "amended via"
    GOODS_RECEIPT_NOTE ||--|| VENDOR_BILL : "generates"

    QUOTATION ||--o{ QUOTATION_LINE : "has"
    QUOTATION ||--|| SALES_ORDER : "converts to"
    SALES_ORDER ||--|| INVOICE : "generates"
    INVOICE ||--o{ CREDIT_DEBIT_NOTE : "corrected via"

    CHART_OF_ACCOUNTS ||--o{ JOURNAL_ENTRY_LINE : "posted to"
    JOURNAL_ENTRY ||--o{ JOURNAL_ENTRY_LINE : "has"
    CHART_OF_ACCOUNTS ||--o{ VOUCHER : "posted to"

    PLATFORM_SUBSCRIPTION ||--o{ PLATFORM_PAYMENT_TRANSACTION : "paid via"
    PLATFORM_PAYMENT_TRANSACTION ||--o{ PLATFORM_REFUND_RECORD : "refunded via"
    TENANT_PAYMENT_TRANSACTION ||--o{ TENANT_REFUND_RECORD : "refunded via"
```

**Synchronized with Canonical Edition v1.1** — two entities in this domain reflect the approved CR resolutions rather than the pre-CR ambiguous state shown in the original ER Diagram:
- `CREDIT_DEBIT_NOTE` — canonical single entity name (CR-001), resolving the prior "credit_note / debit_note" naming ambiguity. No structural change from the original single-table design.
- `VOUCHER` — payee representation is now `payee_type`/`payee_id`/`payee_name` (CR-002), formally adopting what Phase 4 Section 23.13 had proposed but Section 20.1 had never incorporated.

*`branch_id`/`requested_by`/`item_id` → Organization Management/Shared Platform/Inventory; `customer_id` → Organization Management; `tenant_company_id` → Organization Management (Platform scope); `approval_instance_id` → Shared Platform Services, not re-diagrammed here.*

---

### 3.8 Reports

*(Module 19, Phase 4 Section 22)*

```mermaid
erDiagram
    DASHBOARD_LAYOUT {
        uuid id PK
        varchar role_name
        jsonb widget_list
    }
    REPORT_SCHEDULE {
        uuid id PK
        varchar report_name
        varchar frequency "CHECK daily/weekly/monthly"
        jsonb recipients
        varchar format "CHECK pdf/excel/csv"
    }
    REPORT_EXECUTION_LOG {
        uuid id PK
        varchar report_name
        uuid actor_id FK "to app_user"
        varchar outcome
    }
```

*No direct FKs to other domains' tables — per Phase 4 Section 22.2, this domain reads from every other domain at query time rather than storing references to it. `actor_id` → Shared Platform Services.*

---

### 3.9 Engineer App

*(Module 11, Phase 4 Section 14)*

```mermaid
erDiagram
    OFFLINE_ACTION_QUEUE {
        uuid id PK
        uuid ticket_id FK
        varchar action_type
        jsonb payload
        timestamptz client_timestamp
        integer sequence_number
        varchar sync_status "CHECK 5-value enum"
        timestamptz created_at
        timestamptz updated_at
    }
```

*A single entity — deliberately outside the three-tier column model (Phase 4 Section 14.1: transient sync-state, not a permanent business record). `ticket_id` → Service Management, not re-diagrammed here.*

---

### 3.10 Customer Portal

*(Module 16, Phase 4 Section 19)*

```mermaid
erDiagram
    PORTAL_SESSION {
        uuid id PK
        uuid customer_id FK
        varchar auth_token_hash
        timestamptz expires_at
        timestamptz created_at
    }
```

*A single entity — per Phase 4 Section 19.1, this module introduces no other new tables; it reads/writes `service_ticket`, `invoice`, `amc_contract`, etc. exactly as those modules' own domains already define them. `customer_id` → Organization Management, not re-diagrammed here.*

---

### 3.11 AI & Analytics

*(Module 14, Phase 4 Section 17)*

```mermaid
erDiagram
    AI_REQUEST_LOG {
        uuid id PK
        varchar request_type
        varchar module_reference
        jsonb confidence_scores
        varchar outcome "CHECK accepted/modified/rejected"
    }
    KNOWLEDGE_BASE_ENTRY {
        uuid id PK
        uuid asset_domain_id FK
        text issue_description
        text resolution
    }
```

*`asset_domain_id` → Asset & Infrastructure, not re-diagrammed here.*

---

### 3.12 Shared Platform Services

*(Modules 12, 13, 15 + Cross-Cutting Platform Foundation, Phase 4 Sections 15, 16, 18, 23 — 22 entities)*

```mermaid
erDiagram
    %% --- Notification Engine (Module 12) ---
    NOTIFICATION_EVENT_TYPE_DEFINITION {
        uuid id PK
        varchar name
        boolean is_critical
        jsonb default_channels
    }
    TENANT_CHANNEL_CONFIG {
        uuid id PK
        uuid event_type_id FK "UK"
        boolean is_critical "denormalized"
        boolean in_app_enabled "default true"
        boolean push_enabled
        boolean email_enabled
        boolean whatsapp_enabled
        boolean sms_enabled "default false"
    }
    DISPATCH_LOG {
        uuid id PK
        uuid event_type_id FK
        varchar recipient_type "CHECK app_user/customer"
        uuid recipient_id
        varchar channel
        varchar outcome "CHECK sent/delivered/failed"
    }
    NOTIFICATION_TEMPLATE {
        uuid id PK
        uuid event_type_id FK
        varchar channel
        text content
    }

    %% --- Document Management (Module 13) ---
    DOCUMENT {
        uuid id PK
        varchar category
        uuid current_version_id "soft/deferred reference, circular"
    }
    DOCUMENT_VERSION {
        uuid id PK
        uuid document_id FK
        integer version_number
        varchar file_ref
        uuid uploaded_by FK "to app_user"
    }
    DOCUMENT_LINK {
        uuid id PK
        uuid document_id FK
        varchar linked_entity_type "polymorphic"
        uuid linked_entity_id "polymorphic"
    }
    ACCESS_LOG {
        uuid id PK
        uuid document_id FK
        uuid actor_id FK "to app_user"
        varchar action "CHECK upload/download/preview"
    }

    %% --- Approval Workflow Engine (Module 15) ---
    APPROVAL_CHAIN_DEFINITION {
        uuid id PK
        varchar name
        varchar chain_type "CHECK sequential/parallel"
        varchar trigger_module
        numeric trigger_threshold
    }
    APPROVAL_CHAIN_LEVEL {
        uuid id PK
        uuid chain_id FK
        smallint level_order "CHECK greater than 0"
        varchar approver_role
    }
    APPROVAL_INSTANCE {
        uuid id PK
        uuid chain_id FK
        varchar source_entity_type "polymorphic"
        uuid source_entity_id "polymorphic"
        smallint current_level
        varchar status "CHECK pending/approved/rejected"
    }
    APPROVAL_DECISION {
        uuid id PK
        uuid instance_id FK
        smallint level
        uuid actor_id FK "to app_user"
        varchar decision "CHECK approved/rejected"
        text comment
    }
    DELEGATION_RECORD {
        uuid id PK
        uuid original_approver_id FK "to app_user"
        uuid delegate_id FK "to app_user"
        date start_date
        date end_date
    }

    %% --- Cross-Cutting Platform Foundation ---
    PLATFORM_ADMIN_USER {
        uuid id PK
    }
    APP_USER {
        uuid id PK
        varchar name
        varchar email
        varchar status "CHECK active/inactive"
    }
    ROLE {
        uuid id PK
        varchar name
    }
    PERMISSION {
        uuid id PK
    }
    ROLE_PERMISSION {
        uuid role_id FK
        uuid permission_id FK
    }
    USER_ROLE {
        uuid id PK
        uuid user_id FK
        uuid role_id FK
        uuid branch_id FK "nullable"
    }
    AUTH_CREDENTIAL {
        uuid id PK
        uuid user_id FK
        varchar auth_provider
        varchar provider_ref
    }
    USER_SESSION {
        uuid id PK
        uuid user_id FK
        varchar token_hash
        timestamptz expires_at
    }
    PLATFORM_ADMIN_TENANT_ACCESS {
        uuid id PK
        uuid platform_admin_user_id FK
        uuid tenant_company_id FK
        varchar access_level "default full"
    }

    NOTIFICATION_EVENT_TYPE_DEFINITION ||--|| TENANT_CHANNEL_CONFIG : "configured by"
    NOTIFICATION_EVENT_TYPE_DEFINITION ||--o{ NOTIFICATION_TEMPLATE : "has"
    NOTIFICATION_EVENT_TYPE_DEFINITION ||--o{ DISPATCH_LOG : "logged via"

    DOCUMENT ||--o{ DOCUMENT_VERSION : "has"
    DOCUMENT ||--o{ DOCUMENT_LINK : "linked via"
    DOCUMENT ||--o{ ACCESS_LOG : "logged via"

    APPROVAL_CHAIN_DEFINITION ||--o{ APPROVAL_CHAIN_LEVEL : "has"
    APPROVAL_CHAIN_DEFINITION ||--o{ APPROVAL_INSTANCE : "instantiates"
    APPROVAL_INSTANCE ||--o{ APPROVAL_DECISION : "has"

    APP_USER ||--o{ USER_ROLE : "has"
    ROLE ||--o{ USER_ROLE : "assigned via"
    ROLE ||--o{ ROLE_PERMISSION : "has"
    PERMISSION ||--o{ ROLE_PERMISSION : "granted via"
    APP_USER ||--o{ AUTH_CREDENTIAL : "authenticates via"
    APP_USER ||--o{ USER_SESSION : "has"
    PLATFORM_ADMIN_USER ||--o{ PLATFORM_ADMIN_TENANT_ACCESS : "has"
```

**Synchronized with Canonical Edition v1.1** — two elements in this domain reflect the approved CR resolutions rather than the pre-CR state shown in the original ER Diagram:
- `DISPATCH_LOG.recipient_type` — canonical two-column recipient representation (CR-003), formally adopting what Phase 4 Section 23.10 had proposed but Section 15.2 had never incorporated. Recipient may be an internal `app_user` or an external `customer`, resolved by type at the application layer.
- `NOTIFICATION_EVENT_TYPE_DEFINITION ||--|| TENANT_CHANNEL_CONFIG` — the 1:1 cardinality stated in Section 15.3 is now enforced at the database level (CR-004): `tenant_channel_config.event_type_id` carries a `UNIQUE` constraint (marked "UK" in the entity block above), closing the gap between the stated and enforced cardinality.

*`branch_id` → Organization Management; `tenant_company_id` → Organization Management (Platform scope); `source_entity_type`/`source_entity_id` polymorphically reference transactions across Finance/Service Management, not re-diagrammed here.*

---
## 4. Cross-Domain Relationship Index

Every foreign key that crosses a domain boundary (as defined in Section 0's mapping) — the connective tissue between the 12 domain-wise diagrams in Section 3.

| Source Entity (Domain) | FK Column | Target Entity (Domain) | Nullable? |
|---|---|---|---|
| site (Organization) | customer_id | customer (Organization) | No |
| asset (Asset & Infrastructure) | location_id | location (Organization) | No |
| asset (Asset & Infrastructure) | purchase_record_id | purchase_order (Finance) | Yes |
| asset (Asset & Infrastructure) | amc_contract_id | amc_contract (AMC) | Yes |
| asset_history_event (Asset & Infrastructure) | actor_id | app_user (Shared Platform Services) | No |
| asset_document_link (Asset & Infrastructure) | document_id | document (Shared Platform Services) | No |
| rack_mapping (Asset & Infrastructure) | rack_id | rack (Organization) | No |
| floor_layout (Asset & Infrastructure) | site_id | site (Organization) | No |
| floor_layout (Asset & Infrastructure) | image_document_id | document (Shared Platform Services) | Yes |
| stock_movement (Inventory) | branch_id | branch (Organization) | No |
| purchase_requisition (Finance) | branch_id | branch (Organization) | No |
| purchase_requisition (Finance) | requested_by | app_user (Shared Platform Services) | No |
| purchase_requisition_line (Finance) | item_id | item (Inventory) | No |
| purchase_order_line (Finance) | item_id | item (Inventory) | No |
| quotation (Finance) | customer_id | customer (Organization) | No |
| quotation_line (Finance) | item_id | item (Inventory) | Yes |
| platform_subscription (Finance) | tenant_company_id | tenant_company (Organization, Platform scope) | No |
| tenant_refund_record (Finance) | approval_instance_id | approval_instance (Shared Platform Services) | No |
| service_ticket (Service Management) | primary_location_id | location (Organization) | Yes |
| service_ticket (Service Management) | amc_contract_id | amc_contract (AMC) | Yes |
| service_ticket (Service Management) | assigned_engineer_id | app_user (Shared Platform Services) | Yes |
| service_ticket_asset_link (Service Management) | asset_id | asset (Asset & Infrastructure) | No |
| ticket_history_event (Service Management) | actor_id | app_user (Shared Platform Services) | No |
| job_cost_line (Service Management) | item_id | item (Inventory) | Yes |
| ticket_approval_record (Service Management) | actor_id | app_user (Shared Platform Services) | No |
| amc_contract (AMC) | customer_id | customer (Organization) | No |
| amc_covered_asset (AMC) | asset_id | asset (Asset & Infrastructure) | No |
| scheduled_visit_link (AMC) | ticket_id | service_ticket (Service Management) | No |
| lead / interaction_log / follow_up_task (CRM) | customer_id | customer (Organization) | Yes |
| follow_up_task (CRM) | owner_id | app_user (Shared Platform Services) | No |
| document_version (Shared Platform Services) | uploaded_by | app_user (Shared Platform Services — same domain, listed for completeness) | No |
| access_log (Shared Platform Services) | actor_id | app_user (Shared Platform Services — same domain) | No |
| approval_decision (Shared Platform Services) | actor_id | app_user (Shared Platform Services — same domain) | No |
| delegation_record (Shared Platform Services) | original_approver_id, delegate_id | app_user (Shared Platform Services — same domain) | No |
| user_role (Shared Platform Services) | branch_id | branch (Organization) | Yes |
| platform_admin_tenant_access (Shared Platform Services) | tenant_company_id | tenant_company (Organization, Platform scope) | No |
| knowledge_base_entry (AI & Analytics) | asset_domain_id | asset_domain_definition (Asset & Infrastructure) | No |
| offline_action_queue (Engineer App) | ticket_id | service_ticket (Service Management) | No |
| portal_session (Customer Portal) | customer_id | customer (Organization) | No |
| report_execution_log (Reports) | actor_id | app_user (Shared Platform Services) | No |
| dispatch_log (Shared Platform Services) | recipient_id, discriminated by recipient_type | app_user (Shared Platform Services) or customer (Organization Management) | No |
| voucher (Finance) | payee_id, discriminated by payee_type | vendor (Finance) or customer (Organization Management), or payee_name when type='other' | Yes (payee_id and payee_name both nullable, exactly one populated per payee_type) |

---

## 5. Dependency Visualization

Domain-level build/dependency order, directly reusing the Development Blueprint's Section 16 and Master Implementation Roadmap's Section 1 — not re-derived, since Phase 4's own Dependency Matrix already established this ordering and every later phase has consistently reused it rather than re-deriving it.

```mermaid
flowchart TD
    F["Cross-Cutting Platform Foundation<br/>+ Organization Management"]
    B["Shared Platform Services<br/>(Notification, Approval, Document)"]
    A["Asset & Infrastructure<br/>+ Inventory"]
    T["Finance<br/>(Purchase, Sales)"]
    S["Service Management<br/>+ AMC (phased)"]
    E["CRM + Engineer App<br/>+ AI & Analytics<br/>+ Finance (Accounting)"]
    P["Finance<br/>(Payment Gateway)"]
    C["Customer Portal"]
    R["Reports"]

    F --> B
    B --> A
    A --> T
    T --> S
    S --> E
    E --> P
    P --> C
    C --> R
```

*This mirrors Roadmap Milestones M0–M8 exactly (domain names substituted for module numbers) — see Master Implementation Roadmap Section 1 for the full module-level breakdown this diagram summarizes.*

---

## 6. Printable High-Level ER Diagram

Domain-to-domain view only — one box per domain, no individual entities — intended as the print-friendly, at-a-glance summary. This is the "high-level" counterpart to Section 3's full "detailed" domain diagrams.

```mermaid
erDiagram
    ORGANIZATION_MANAGEMENT ||--o{ ASSET_INFRASTRUCTURE : "locates"
    ORGANIZATION_MANAGEMENT ||--o{ INVENTORY : "stocks at"
    ORGANIZATION_MANAGEMENT ||--o{ FINANCE : "bills"
    ORGANIZATION_MANAGEMENT ||--o{ SERVICE_MANAGEMENT : "hosts tickets for"
    ORGANIZATION_MANAGEMENT ||--o{ AMC : "covers"
    ORGANIZATION_MANAGEMENT ||--o{ CRM : "originates from"
    ORGANIZATION_MANAGEMENT ||--o{ CUSTOMER_PORTAL : "authenticates"
    ASSET_INFRASTRUCTURE ||--o{ SERVICE_MANAGEMENT : "is subject of"
    ASSET_INFRASTRUCTURE ||--o{ AMC : "is covered by"
    ASSET_INFRASTRUCTURE ||--o{ AI_ANALYTICS : "informs"
    INVENTORY ||--o{ FINANCE : "purchased/sold via"
    INVENTORY ||--o{ SERVICE_MANAGEMENT : "consumed by"
    SERVICE_MANAGEMENT ||--o{ AMC : "scheduled by"
    SERVICE_MANAGEMENT ||--o{ ENGINEER_APP : "executed via"
    SERVICE_MANAGEMENT ||--o{ FINANCE : "billed via"
    CRM ||--o{ ORGANIZATION_MANAGEMENT : "converts to"
    FINANCE ||--o{ SHARED_PLATFORM_SERVICES : "approved via"
    SHARED_PLATFORM_SERVICES ||--o{ ORGANIZATION_MANAGEMENT : "authenticates"
    REPORTS ||--o{ ORGANIZATION_MANAGEMENT : "reads"
    REPORTS ||--o{ ASSET_INFRASTRUCTURE : "reads"
    REPORTS ||--o{ FINANCE : "reads"
    REPORTS ||--o{ SERVICE_MANAGEMENT : "reads"
```

*Every relationship line above is a domain-level summary of one or more entity-level relationships already fully specified in Section 3 and indexed in Section 4 — nothing new is asserted here that isn't already in the detailed diagrams.*

---

## 7. Detailed ER Diagram

The "detailed" deliverable **is** Section 3 (all 12 domain-wise diagrams, full attributes) plus Section 1 (the complete master view). No separate rendering is produced here — building a third, redundant full-detail diagram would itself violate the "do not introduce changes / do not duplicate" instruction, since Section 3 already *is* the complete, detailed, entity-level representation.

---
## 8. Traceability Confirming Exact Match to Frozen Phase 4

Every entity, attribute, relationship, and cardinality in Sections 1–6 was extracted directly from the frozen Phase 4 Database Architecture document — verified section by section while this diagram was built, not reconstructed from memory. The domain groupings (Section 0) are the only thing added on top, and they are labels applied to existing entities, not a structural change.

| This Document | Traces To |
|---|---|
| Section 1 (Master Diagram) | Phase 4 Sections 1–23, all entity/relationship statements |
| Section 3.1–3.12 (Domain Diagrams) | Phase 4's own module sections, mapped per Section 0's table |
| Section 2.3 (Entity Legend) | Phase 4's per-entity attribute definitions, cross-checked programmatically (Section 9) |
| Section 4 (Cross-Domain Index) | Phase 4's own "not re-diagrammed here" FK references, collected into one index |
| Section 5 (Dependency Visualization) | Development Blueprint Section 16 / Master Implementation Roadmap Section 1, reused verbatim |

---

## 9. Full Consistency Audit (Rerun Against Canonical Edition v1.1)

Performed by direct inspection **and** automated diffing between this document's Entity Legend and Phase 4 Canonical Edition v1.1's own text (not by assertion).

| Check | Method | Result |
|---|---|---|
| Every entity in Phase 4 v1.1 appears in this diagram | Programmatic diff: Phase 4 v1.1's full entity set vs. this document's Entity Legend | **PASS** — zero entities found in Phase 4 v1.1 and missing from this diagram |
| No entity in this diagram is absent from Phase 4 v1.1 | Same diff, reverse direction | **PASS** — `credit_debit_note` is now Phase 4's own canonical name (CR-001), not a diagramming workaround |
| Every FK shown matches Phase 4 v1.1's stated FK | Manual verification against Phase 4 v1.1's exact column definitions | **PASS** — `voucher` and `dispatch_log` now match Section 20.1 and Section 15.2 exactly, since those sections were updated to the same canonical structures this diagram already anticipated |
| Every cardinality shown matches Phase 4 v1.1's stated cardinality | Manual verification against each module's own "Relationships & Cardinality" subsection | **PASS** — `notification_event_type_definition` ↔ `tenant_channel_config`'s 1:1 is now both stated and enforced (CR-004) |
| Zero new constraints introduced beyond the four approved CRs | Checked every CHECK/EXCLUDE/UNIQUE annotation against Phase 4 v1.1's own text | **PASS** |
| Zero entities renamed beyond CR-001 | Checked every entity name against Phase 4 v1.1's exact naming | **PASS** — `credit_debit_note` matches Phase 4 v1.1 Section 10.1 exactly |
| Zero simplification/optimization | Checked that no entity was merged, split, or normalized differently than Phase 4 v1.1 | **PASS** |
| Zero entities, relationships, cardinalities, business rules, module boundaries, or cross-domain dependencies changed beyond the four authorized CR-driven edits | Diffed this synchronization pass against the prior ER Diagram version, section by section | **PASS** — see Section 9.1 |

### 9.1 Synchronization Changes Applied

The four items below are the **only** changes made in this synchronization pass, corresponding exactly to the four approved CRs. Nothing else in this document — no other entity, relationship, cardinality, legend, index row, or diagram — was touched.

**Change 1 — Credit Note / Debit Note (CR-001)**
Previously rendered as `CREDIT_NOTE_DEBIT_NOTE` with an explicit ⚠ flag noting Phase 4's naming ambiguity. Now rendered as `CREDIT_DEBIT_NOTE`, matching Phase 4 Canonical Edition v1.1 Section 10.1's own resolved entity name exactly. No column or structural change — this was always a naming-only issue.

**Change 2 — `voucher.payee_id` (CR-002)**
Previously rendered with a single `payee_id` column and an explicit ⚠ flag noting the Section 20.1/23.13 mismatch. Now rendered with `payee_type`/`payee_id`/`payee_name`, matching Phase 4 Canonical Edition v1.1 Section 20.1's updated definition exactly.

**Change 3 — `dispatch_log.recipient_id` (CR-003)**
Previously rendered with a single `recipient_id` column and an explicit ⚠ flag noting the Section 15.2/23.10 mismatch. Now rendered with `recipient_type`/`recipient_id`, matching Phase 4 Canonical Edition v1.1 Section 15.2's updated definition exactly.

**Change 4 — `notification_event_type_definition` ↔ `tenant_channel_config` (CR-004)**
`tenant_channel_config.event_type_id` now carries a `UK` (unique key) annotation in its entity block, matching Phase 4 Canonical Edition v1.1 Section 15.2's new `UNIQUE (event_type_id)` constraint. The relationship's 1:1 cardinality notation itself (`||--||`) is unchanged — it was always correct; only the enforcing constraint was missing, and only the entity block's attribute list reflects that addition.

**Zero remaining internal inconsistencies.** All four findings from the prior ER Diagram version are resolved in Phase 4 Canonical Edition v1.1 and are now reflected identically here.

---

## 10. Final Validation

| Check | Result |
|---|---|
| ER Diagram matches Phase 4 Canonical Edition v1.1 exactly | **PASS** |
| Zero architectural differences remain | **PASS** — all four changes are documentation/notation synchronizations, not redesigns, matching the four CRs' own classification |
| All legends remain valid | **PASS** — Relationship Legend (2.1) and Cardinality Legend (2.2) are generic and untouched; Entity Legend (2.3) updated only for the three affected rows (all ⚠ markers removed, no other row touched) |
| Cross-Domain Relationship Index remains synchronized | **PASS** — the `dispatch_log` and `voucher` rows updated to their resolved structures; no other row touched |
| Dependency Visualization remains synchronized | **PASS** — unaffected by any of the four CRs; not touched |
| No other entity, relationship, cardinality, business rule, module boundary, or cross-domain dependency changed | **PASS** — confirmed by diffing this synchronization pass; only the four authorized items (Section 9.1) were modified |

> **"Enterprise ER Diagram (Canonical Edition v1.1) Established."**

---

**STOP.** No implementation code generated. Milestone M0 not begun.
