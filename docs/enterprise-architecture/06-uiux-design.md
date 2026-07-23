# MN OneERP — UI/UX Design

**Document Status:** APPROVED — FROZEN (Phase 6 Complete)
**Phase:** "Phase 6" per your framing — Complete
**Source of Truth:** Phase 2 BRS + Phase 3 SRS + Phase 4 Database Architecture + Phase 5 API Design (all Frozen). This phase specifies *experience and behavior* on top of what's already frozen — it introduces no new business capability, no new data, no new operation.

## Formal Phase 6 Declaration

> **Phase 6 (UI/UX Design) is COMPLETE.**
> **Phase 6 is APPROVED.**
> **Phase 6 is FROZEN.**

Final Review Summary: 19/19 modules · enterprise UI/UX methodology consistently applied · approved terminology (Desktop-first/Mobile-first/Hybrid) consistently enforced · shared components correctly reused · role-based visibility via "Hidden, not Disabled" · offline behaviour documented only where functionally required · Dynamic Field Renderer reused across applicable modules · Mobile-first correctly applied to Engineer App and Customer Portal · full traceability to frozen SRS and API Design · zero Critical issues · zero High issues. No further modifications without a formally approved Change Request.

---

## 0. Scope Boundary

Same discipline as every prior phase — stated up front.

- **Layout Structure** → logical screen regions and their hierarchy/relationship (header, primary content area, action bar, side panel) — not pixel dimensions, exact grid systems, spacing values, or breakpoints.
- **UI Components** → component *type and purpose* in generic UX vocabulary (a searchable dropdown, a multi-step wizard, a confirmation modal, a data table with inline actions) — never a framework-specific widget name (no `ListView.builder`, no `TextFormField`, no Material/Cupertino references, no HTML tags).
- **Form Fields** → field-level *behavior* (what the user does, what the system does in response) — not exact input control types or markup.
- **No visual design decisions** — no colors, typography, iconography, spacing systems, or design-tool output (Figma frames, style guides). This document describes *what a screen must do and communicate*, not what it looks like.

---

## 1. UI/UX Design Methodology

### 1.1 Design Objectives
- Translate every SRS module's Screen Specifications (Part 6) and API Design's Operations (Part 3) into concrete, logically-complete screen behavior — every screen a user can reach must have a defined purpose, a defined set of states, and a defined path back to a frozen requirement.
- Ensure every business rule enforced server-side (BRS/SRS/API Design) has a *corresponding UX signal* — a validation failure the API returns must be something the UI actually surfaces clearly, never silently swallowed or shown as a generic error.
- Design for the actual role distribution established across all three frozen documents: back-office desktop use (Company Admin, Accounts, Purchase) vs. mobile-first field use (Field Engineer) vs. external customer use (Portal) are treated as genuinely different design contexts, not one responsive layout stretched across all three.

### 1.2 Screen Inventory Methodology
Every screen in SRS's Part 6 (Screen Specifications) becomes an inventory entry here; no screen is invented that wasn't already implied by SRS, and no SRS screen is dropped. Modals/dialogs/confirmations that don't warrant a full navigable screen are inventoried too, distinguished from full screens.

### 1.3 Navigation Flow Methodology
Documented as a directed path between screens — how a user actually arrives at and leaves each screen — cross-referencing SRS's own Screen Flow notes (Part 10, BRS-derived) rather than re-deriving navigation from scratch.

### 1.4 User Journey Methodology
One journey per primary role interacting with the module (per SRS's own Permission Matrix, Part 10 SRS / Section 7 API Design's Authorization Requirements) — describing the realistic end-to-end sequence that role follows, not just a list of screens they can access.

### 1.5 Screen Purpose
One clear sentence per screen — what decision or task it exists to support.

### 1.6 Layout Structure
Logical regions only (Section 0). Every region's purpose is stated; regions are described by their relationship to each other (primary vs. secondary, persistent vs. contextual), not by exact positioning.

### 1.7 UI Components
Named by type and purpose (Section 0), reused consistently across modules where the same underlying need recurs (e.g., the same "dynamic field renderer" concept serves both Module 1's custom attributes and Module 2's domain-specific fields — named once, referenced by both, not redefined per module).

### 1.8 Form Fields
Restates each SRS module's Field Specifications (Part 7) in UX-behavior terms: what the field does on entry, on blur, on error — not its exact input type.

### 1.9 Validation Behaviour
Every validation layer from API Design's Section 2.4 (input/business/permission) gets a corresponding UX treatment: input validation surfaces inline and immediately where feasible; business validation (e.g., a duplicate-name check) surfaces at the point of conflict, not buried in a generic error list; permission validation results in the action being *unavailable*, not offered-then-rejected, wherever the caller's role is known in advance.

### 1.10 Empty States
Every list/collection screen gets an explicit empty state — never a blank screen — guiding the user toward the first meaningful action.

### 1.11 Loading States
Distinguished by *what* is loading and *how long it plausibly takes* — a sub-second lookup gets a subtle indicator; an async job (bulk import, AI processing) gets a distinct, informative state (progress, not just a spinner), consistent with each module's own SRS Performance Considerations (Part 20).

### 1.12 Error States
Every error category from API Design's Section 2.6 (input, permission, not-found, business-rule, conflict) gets a distinct UX treatment — the user should be able to tell *what kind* of problem occurred and what to do next, never a bare "something went wrong."

### 1.13 Success Feedback
Calibrated to the action's significance — a routine field edit gets a brief, non-blocking acknowledgment; a significant action (asset created, contract renewed) gets a clearer, slightly more prominent confirmation, often with a natural next-step offered.

### 1.14 Role-Based Visibility
An action or screen a role cannot perform is **hidden**, not shown-and-disabled, wherever SRS's Permission Matrix marks it as fully inaccessible (not just conditionally restricted) — consistent with API Design's Section 2.7 principle that authorization failures shouldn't be something a user routinely encounters by exploring the UI.

### 1.15 Mobile Responsiveness
Each module is classified by its actual primary usage context (from BRS/SRS role analysis) — back-office/desktop-primary, field/mobile-primary, or genuinely dual-context — and designed accordingly, rather than a single responsive treatment applied uniformly regardless of who actually uses the screen and how.

### 1.16 Offline Behaviour
Explicitly stated per module, even when the answer is "not applicable" — silence on this point is treated as a gap, not an implicit "no," given how central offline-first design is to this platform (Module 11).

### 1.17 Notification Behaviour
Cross-referenced directly to each module's SRS Notification Logic (Part 13) and API Design Notification Triggers (Section 12/varies) — every event that fires a notification gets a UX note on how/whether the currently-open screen reflects it live versus the user discovering it via the Notification Center.

### 1.18 Traceability
Every screen traces to its SRS Screen Specification and its API Design Operations — this document adds *experience*, not new capability.

---

## 2. Documentation Template (per module)

Matches the numbering used throughout (this phase's Section N = SRS Module N = API Design Section N), with all 18 parts from Section 1 above, applied per module.

---

## 3. Module 1 — Organization & Company Management

### 3.1 Screen Inventory
| Screen/Interaction | Type |
|---|---|
| Company List | Full screen (Super Admin only) |
| Branch List | Full screen |
| Hierarchy Tree View | Full screen |
| Add/Edit Hierarchy Node | Full screen or panel (dynamic per level type) |
| Custom Attribute Configuration | Full screen (Company Admin) |
| Bulk Import | Full screen with async progress |
| Branch Deactivation Confirmation | Modal |

### 3.2 Navigation Flow
Main Menu → Organization Setup → Branch List *or* Hierarchy Tree View. From Branch List, selecting a branch opens its Customer list, which drills into Site → Building → Floor → Room → Rack, each level reachable via breadcrumb (not just forward navigation — a user can jump back to any ancestor level in one action). Custom Attribute Configuration is reached from Company Settings, not from within the tree itself, since it configures the tree's *behavior* rather than being part of it. Bulk Import is a toolbar action from the Hierarchy Tree View.

### 3.3 User Journey
- **Company Admin:** logs in → Organization Setup → builds Branch → Customer → Site → ... → Rack top-down → configures custom attributes as needed → periodically bulk-imports large datasets.
- **Branch Manager:** logs in → sees only their own branch's hierarchy → adds Customers/Sites/etc. within that scope → cannot see or reach other branches at all.
- **Field Engineer:** never visits this module's own screens — encounters the hierarchy only as a location-picker embedded within other modules (e.g., selecting a Site while creating a ticket).

### 3.4 Screen Purpose
- Company List: manage which tenant companies exist (platform operations).
- Branch List: manage a company's branches.
- Hierarchy Tree View: navigate and manage the full Site→Rack structure.
- Add/Edit Hierarchy Node: create or edit one level of the hierarchy.
- Custom Attribute Configuration: define what extra fields each level type can carry.
- Bulk Import: create many hierarchy nodes from a file.

### 3.5 Layout Structure
- **Hierarchy Tree View:** primary region = expandable/collapsible tree (lazy-loaded, per SRS Section 2.5); secondary region = selected node's detail/summary panel; persistent top region = search/filter + breadcrumb.
- **Add/Edit Hierarchy Node:** single form region — core fields grouped first, dynamically-rendered custom attribute fields grouped separately below with a clear visual separation between "standard" and "custom" fields; a persistent action bar (Save/Cancel).
- **Bulk Import:** file selection region, template-download link, and a distinct progress region that appears only once an import is running.

### 3.6 UI Components
Expandable/collapsible tree component; breadcrumb; **dynamic field renderer** (renders different fields based on level type and Company configuration — this exact component recurs in Module 2, named once here); confirmation modal (used for deactivation, carrying the cascade-impact count); async progress indicator; searchable/filterable list.

### 3.7 Form Fields
Site Name (text, validated on blur for uniqueness within its Customer); Customer (searchable selector); Address (multi-line text); Geo Latitude/Longitude (numeric entry, with an alternative map-based selection path where available); Site Type (selector, sourced from Company configuration); custom attribute fields (type and presence entirely driven by Custom Attribute Configuration, not fixed).

### 3.8 Validation Behaviour
Name uniqueness checked as the user finishes entering a name (on blur), not only at final submit — surfaced inline at the field, with a "view existing" path to the conflicting record (API Design Section 4.6). Geo-coordinate range validated as entered. The Save action stays disabled until all mandatory fields are valid — never "submit and see the error list."

### 3.9 Empty States
A Hierarchy Tree View with nothing yet shows a guided prompt ("no branches yet") with a clear first action, not a blank tree. Custom Attribute Configuration with none defined explains what custom attributes are for before prompting to add one.

### 3.10 Loading States
Tree node expansion shows a small inline indicator at the expanding node only — never a full-screen block, consistent with the lazy-load requirement (SRS Section 2.5). Bulk Import shows a determinate progress indicator (percentage or row count), not an indeterminate spinner, since it's a bounded async job with a known total.

### 3.11 Error States
Duplicate name → inline error at the specific field, with the conflicting record referenced directly, not a generic toast. Bulk import with partial failures → a distinct "completed with N errors" state (not framed as a failure, since valid rows did succeed), with a downloadable error report.

### 3.12 Success Feedback
Node created → brief, non-blocking acknowledgment; the tree updates in place to show the new node, no full reload. Bulk import with zero errors → a clear "N records imported successfully" confirmation.

### 3.13 Role-Based Visibility
Company List → visible only to Super Admin, entirely absent from the menu for everyone else. Branch-level create/edit → Company Admin sees and can act on all branches; Branch Manager sees and can act on only their own; all other roles see the hierarchy read-only, further scoped to their own module's needs (e.g., a Field Engineer's location-picker shows only locations relevant to their assigned jobs).

### 3.14 Mobile Responsiveness
Classified as **Desktop-first, Mobile-capable** — this is fundamentally a back-office configuration module, but Branch Managers may occasionally need it from a tablet. The Hierarchy Tree View's detail panel collapses behind a tap-to-expand pattern on narrow viewports instead of a fixed side-by-side split; forms stack to a single column; the tree itself remains fully usable via vertical scroll with the same lazy-load behavior regardless of viewport.

### 3.15 Accessibility Considerations
Tree expand/collapse controls are keyboard-operable and announce their state (expanded/collapsed) to assistive technology. Form validation errors are announced at the point of failure, not conveyed by visual styling alone. Status indicators (active/inactive branch) carry a non-color signal as well as color. Touch targets are sized for tablet use even though the primary context is desktop.

### 3.16 Offline Behaviour
**Not applicable to this module's own screens** — per SRS Section 2.18, the hierarchy is edited online-only. The *only* offline dimension is a read-only slice of hierarchy data cached inside the Engineer App (Module 11) for job-context lookups, which is that module's own screen, not this one's.

### 3.17 Notification Behaviour
Bulk import completion (SRS Section 2.13 / API Design Section 4.12) appears in the Notification Center regardless of whether the user is still on the Bulk Import screen — if they are, the screen also reflects completion inline; if they've navigated away, the notification is how they find out.

### 3.18 Traceability
| Screen | SRS Reference | API Design Reference |
|---|---|---|
| Branch List, Hierarchy Tree View | SRS Module 1 Section 2.6 | API Design Section 4.3 |
| Add/Edit Hierarchy Node | SRS Module 1 Section 2.6/2.7 | API Design Section 4.3/4.4 |
| Custom Attribute Configuration | SRS Module 1 Section 2.6 | API Design Section 4.3 |
| Bulk Import | SRS-FR-ORG-005 | API Design Section 4.3 (Bulk Import action) |

---

## 4. Module 2 — Asset & Infrastructure Management

### 4.1 Screen Inventory
| Screen/Interaction | Type |
|---|---|
| Asset List | Full screen |
| Asset Detail | Full screen (tabbed) |
| Add/Edit Asset | Full screen |
| Lifecycle Transition | Modal/panel from Asset Detail |
| QR/Barcode Label Print | Modal or dedicated screen (single or batch) |
| Bulk Import | Full screen with async progress |

### 4.2 Navigation Flow
Main Menu → Assets → Asset List (filterable/searchable) → selecting an asset opens Asset Detail (tabs: Overview, History, Documents, Relationships). Lifecycle Transition is a persistent, prominent action from Asset Detail, reachable regardless of active tab. Add Asset (from the List's toolbar) first offers a choice — Manual Entry or AI-Assisted (photo) — before showing any fields. **A distinct entry path exists outside this flow entirely:** scanning a QR code (from the Engineer App) opens directly to that specific Asset's current-status view, bypassing List and Search altogether.

### 4.3 User Journey
- **Store Officer:** Asset List → filter by domain/status → Add Asset (manual or AI-assisted) → review/complete fields → Save → print QR label.
- **Field Engineer:** scans a QR code → lands directly on Asset Detail's current-status view — this journey never touches Asset List.
- **IT Head:** Asset Detail's History tab, reviewed as context before approving a related service job in a different module.

### 4.4 Screen Purpose
- Asset List: browse/filter/search assets.
- Asset Detail: view and manage everything about one asset.
- Add/Edit Asset: create a new asset or edit its core/domain fields.
- Lifecycle Transition: move an asset to its next valid status, with a reason.
- QR/Barcode Label Print: generate a physical label.
- Bulk Import: create many assets from a file.

### 4.5 Layout Structure
- **Asset List:** persistent filter/search region (top), primary data-table region (domain, status, location columns), a contextual bulk-action region that appears only when rows are selected.
- **Asset Detail:** header region (name, domain, current status), tabbed body region, and a persistent "Transition Lifecycle" action visible from every tab, not buried inside one of them.
- **Add/Edit Asset:** domain selector at the top (creation only, locked after), driving a dynamically-rendered field region beneath it.

### 4.6 UI Components
Domain selector (drives dynamic re-render); **dynamic field renderer** (same component concept as Module 1's, reused, not reinvented); data table with inline status indicators; tabbed panel; QR/barcode preview and print action; photo capture/upload control (AI-assisted creation, job documentation); a distinct **confidence-flagged field indicator** for AI-extracted low-confidence values (SRS Section 3.5) — visually and semantically distinct from a normal field, never presented identically to a user-verified one.

### 4.7 Form Fields
Domain-specific fields render dynamically per the selected domain; core fields (name, brand, model, serial number, location) are fixed regardless of domain and always present.

### 4.8 Validation Behaviour
Domain is editable only at creation — the edit form presents it as read-only, with reclassification requiring its own distinct, separate action rather than simply unlocking the field. Lifecycle Transition presents *only* the valid next states for the asset's current status — never an invalid option that then fails on submit (API Design Section 5.4). Serial number uniqueness is checked inline.

### 4.9 Empty States
An Asset List with nothing yet (new tenant) shows a guided prompt with two clear, distinct paths — "Add manually" and "Try AI-assisted creation" — not one generic button hiding the choice.

### 4.10 Loading States
AI-assisted creation shows a distinct "analyzing photo..." state (not a generic spinner), since it may take close to SRS's ~10-second target — the underlying form stays visible but inert beneath it, rather than being replaced entirely. QR label generation shows a brief inline indicator for a single label, or per-item progress for a batch.

### 4.11 Error States
Invalid lifecycle transition is prevented by construction (Section 4.8), not caught after the fact. AI service unreachable during AI-assisted creation → the screen gracefully falls back to an empty manual form with a subtle notice that AI assistance is temporarily unavailable — asset creation itself is never blocked by this. Scrap blocked by active AMC coverage → shows the specific linked AMC contract with a direct path to it, not just a blocked action.

### 4.12 Success Feedback
Asset created → confirmation with an immediate, easy option to print its QR label (a common next step, offered rather than requiring a separate navigation). Lifecycle transition completed → the status indicator updates in place with a brief acknowledgment; the History tab reflects the new entry immediately without a manual refresh.

### 4.13 Role-Based Visibility
Reclassify Domain → visible only to Company Admin/Super Admin, entirely absent for other roles (SRS Section 3.10). Field Engineer's Lifecycle Transition options are limited to what's relevant within their current assigned job — not the full transition set a Store Officer sees.

### 4.14 Mobile Responsiveness
This module has **two genuinely distinct primary contexts**, designed separately rather than with one compromise layout — classified overall as **Hybrid**: (a) Asset List/Detail/Add-Edit — **Desktop-first**, tablet-capable, following the same responsive collapsing pattern as Module 1 (tabs stack to a scrollable single column on narrow viewports); (b) the **QR-scan → Asset Detail journey** — **Mobile-first** by design, since it's the dominant path for Field Engineers, who are this journey's primary and near-exclusive audience.

### 4.15 Accessibility Considerations
Domain-driven dynamic field changes are announced to assistive technology when the field set actually changes, not left as a silent visual swap. The AI-confidence indicator (Section 4.6) carries a non-color signal (icon or text label), never relying on color alone. QR/barcode previews include a text-equivalent of the encoded identifier, both for accessibility and as a manual-entry fallback.

### 4.16 Offline Behaviour
Asset List/Detail/Add-Edit are online-only management screens. A **read-only slice** of Asset data relevant to a Field Engineer's assigned jobs is cached inside the Engineer App (Module 11) — a different module's own screens, cross-referenced here, not duplicated. A Lifecycle Transition performed from within the Engineer App while offline queues per that module's own sync mechanism (SRS Module 11) — distinct from this module's screens, which have no offline mode of their own.

### 4.17 Notification Behaviour
Warranty expiring → surfaces in the Notification Center with a direct link back to the specific Asset Detail screen. Scrap-blocked → shown inline immediately on the attempting screen, plus a separate notification to IT Head (informational, since they weren't necessarily present at the moment).

### 4.18 Traceability
| Screen | SRS Reference | API Design Reference |
|---|---|---|
| Asset List, Asset Detail | SRS Module 2 Section 3.6 | API Design Section 5.3 |
| Add/Edit Asset | SRS Module 2 Section 3.6/3.7 | API Design Section 5.3 |
| Lifecycle Transition | SRS Module 2 Section 3.11 | API Design Section 5.3 (Transition Lifecycle action) |
| QR/Barcode Label Print | SRS-FR-AST-004 | API Design Section 5.3 (Generate QR/Barcode Label action) |
| Bulk Import | SRS-FR-AST-005 | API Design Section 5.3 |

---

---

## 6. Module 3 — Digital Infrastructure Mapping

*(SRS Module 3, API Design Section 7)*

### 6.1 Screen Inventory
Rack Elevation View, Port Mapping Grid, IPAM Table, Floor Layout Canvas, Room-Wise Visualization.

### 6.2 Navigation Flow
Main Menu → Infrastructure Mapping → Rack View / IPAM / Floor Layout tabs (top-level tab switch, not nested navigation). Selecting a device within Rack Elevation opens its connectivity detail in place (Section 6.5), not a separate screen.

### 6.3 User Journey
- **Network/IT Engineer:** opens Rack Elevation for a specific rack → selects a device → sees its full connectivity chain (port → patch panel → switch → VLAN → IP) inline → allocates or corrects an IP directly from that view.
- **Field Engineer:** rarely visits this module directly — reaches connectivity info by first finding the Asset (Module 2), which links here.

### 6.4 Screen Purpose
Rack Elevation: see what occupies a rack by position. Port Mapping Grid: manage per-device port status. IPAM Table: manage subnets and allocation. Floor Layout Canvas: place devices on a floor plan. Room-Wise Visualization: see everything mapped within one room at once.

### 6.5 Layout Structure
Rack Elevation: a vertical rack-position region (primary) with a contextual detail panel that opens beside or below it when a device is selected — never a separate screen. IPAM Table: filter region (top) + primary data-table region, with allocation status visually distinct per row.

### 6.6 UI Components
Rack elevation renderer (visualizes U-position occupancy); connectivity-chain inline panel; IP allocation form with a live availability check; floor-plan canvas with draggable device markers; room aggregation view (reuses the data-table component from other modules).

### 6.7 Form Fields
Cable/Fiber mapping: source and destination device/port (each a searchable selector), mapping type (selector), VLAN (optional selector). IP allocation: IP address (entry with format/range validation), subnet (selector).

### 6.8 Validation Behaviour
IP conflict is checked live as the value is entered/selected, before save is even attempted, per API Design Section 7.4's "Check IP Availability" pre-flight — the user sees the conflict before committing, not after.

### 6.9 Empty States
A Rack Elevation for an empty rack shows a clear "no devices mapped yet" state with a direct "map a device" action, not a blank grid.

### 6.10 Loading States
Room-Wise Visualization (an aggregation across mapping types) shows a brief loading indicator while assembling, since it's a computed cross-type view, not a single-table fetch.

### 6.11 Error States
IP conflict → inline at the IP field, the conflicting device named directly. Invalid/nonexistent endpoint reference in a cable mapping → inline at the specific selector, not a form-wide error.

### 6.12 Success Feedback
Mapping created/updated → the Rack Elevation or connectivity chain updates in place immediately, confirming visually rather than requiring a separate acknowledgment.

### 6.13 Role-Based Visibility
Create/edit actions → Network/IT Engineer and Company Admin only. All other roles see mapping data read-only, scoped to their own visibility needs elsewhere (e.g., via an Asset's own detail view).

### 6.14 Mobile Responsiveness
**Desktop-first** — this is inherently a detail-dense, precision-oriented technical tool (rack elevations, IP tables) best suited to a larger screen; mobile access is not a primary design target, though the underlying data remains reachable read-only from a phone if needed.

### 6.15 Accessibility Considerations
The rack elevation's visual U-position layout needs a text-equivalent list view as an alternative for screen-reader users, since a purely spatial visualization isn't inherently accessible. IP conflict and mapping errors are announced at the point of failure.

### 6.16 Offline Behaviour
**Not Applicable** — mapping is a back-office/technical function performed online only, per SRS Module 3 Section 4.18.

### 6.17 Notification Behaviour
IP conflict detected → surfaces inline, immediate (no separate notification needed since the user is present). Orphaned mapping detected → Notification Center entry for IT Head, since this is typically discovered in a periodic review, not live.

### 6.18 Traceability
SRS Module 3 Section 4.6 → API Design Section 7.3.

---

## 7. Module 4 — Asset Relationship Management

*(SRS Module 4, API Design Section 8)*

### 7.1 Screen Inventory
Related Assets Tab (embedded within Asset Detail, Module 2), Dependency Explorer (standalone).

### 7.2 Navigation Flow
Reached primarily from within an Asset's own detail view (Module 2) — the Related Assets tab. The standalone Dependency Explorer is reached from the Infrastructure menu directly, for open-ended multi-hop exploration rather than a single asset's immediate relationships.

### 7.3 User Journey
- **IT Head/Facility Manager:** opens an Asset's Related Assets tab → sees what it powers/is powered by, grouped by relationship type → for a wider question ("what's the full dependency chain"), switches to Dependency Explorer and expands hop by hop.

### 7.4 Screen Purpose
Related Assets Tab: see and manage one asset's direct relationships. Dependency Explorer: navigate multi-hop dependency chains starting from any asset.

### 7.5 Layout Structure
Related Assets Tab: relationships grouped by type (not one flat list), each group showing linked assets with a quick summary. Dependency Explorer: a starting-asset selector plus an expandable graph region, one hop revealed at a time rather than the full transitive closure rendered at once.

### 7.6 UI Components
Grouped relationship list; expandable dependency graph (one-hop-at-a-time expansion, reusing the same lazy-expansion concept as Module 1's hierarchy tree); relationship-type selector.

### 7.7 Form Fields
Add Relationship: target asset (searchable selector), relationship type (selector, Company-configurable list), notes (optional text).

### 7.8 Validation Behaviour
A relationship that would create a circular chain (for transitive-sensitive types like "Powers") is rejected immediately, with the existing chain shown so the user understands why — never a generic rejection.

### 7.9 Empty States
An asset with no relationships shows "no relationships defined" with a direct "add relationship" prompt.

### 7.10 Loading States
Dependency Explorer's multi-hop expansion shows a brief indicator per hop expanded, consistent with the one-hop-at-a-time interaction model.

### 7.11 Error States
Circular dependency attempt → inline, with the existing chain displayed. Duplicate relationship (same pair + type) → inline, existing link highlighted.

### 7.12 Success Feedback
Relationship added/removed → the grouped list updates in place immediately.

### 7.13 Role-Based Visibility
Define relationship types → Company Admin only. Create/remove relationships → Company Admin, IT Head/Facility Manager. Other roles → read-only within their own asset visibility scope.

### 7.14 Mobile Responsiveness
**Hybrid** — the Related Assets tab (embedded in Asset Detail) inherits Module 2's dual-context design; the standalone Dependency Explorer is desktop-first, given its exploratory, detail-dense nature.

### 7.15 Accessibility Considerations
The dependency graph needs a text-equivalent (a nested list) alternative to the visual graph for screen-reader users, same principle as Module 3's rack elevation.

### 7.16 Offline Behaviour
**Not Applicable** — relationship management is a back-office function, per SRS Module 4 Section 5.18.

### 7.17 Notification Behaviour
Relationship removed from a safety-relevant asset → Notification Center entry for IT Head.

### 7.18 Traceability
SRS Module 4 Section 5.6 → API Design Section 8.3.

---

## 8. Module 5 — Inventory Management

*(SRS Module 5, API Design Section 9)*

### 8.1 Screen Inventory
Stock Dashboard, Stock-In/Stock-Out/Adjustment forms, Transfer form, Movement History.

### 8.2 Navigation Flow
Main Menu → Inventory → Stock Dashboard (branch-scoped by default) → selecting an item opens its Movement History. Stock-In/Out/Adjustment/Transfer are reached as actions from the Dashboard, not separate menu items.

### 8.3 User Journey
- **Store Officer:** Stock Dashboard → sees reorder-level flags → responds to a low-stock item by initiating a stock request elsewhere, or records a Transfer from another branch.
- **Field Engineer:** never visits these screens directly — logs material usage from within a Service Job (Module 8), which triggers a Stock-Out behind the scenes.

### 8.4 Screen Purpose
Stock Dashboard: branch-level stock overview with reorder flags. Stock-In/Out/Adjustment: record a specific movement type. Transfer: move stock between branches. Movement History: chronological ledger for one item.

### 8.5 Layout Structure
Stock Dashboard: a primary item-list region with quantity and reorder-status columns, filterable by branch/category. Transfer form: a two-sided layout (source branch, destination branch) showing both quantities updating together, not as two disconnected steps.

### 8.6 UI Components
Reorder-flag indicator (visually distinct, not just a number); item selector with batch/serial sub-selector for tracked items; movement-type action set (In/Out/Adjustment/Transfer as distinct, clearly labeled actions, not one generic "edit stock" button).

### 8.7 Form Fields
Item (selector), branch/warehouse (selector), quantity (numeric entry), reason (required text for adjustments), batch/serial (selector, shown only for tracked items).

### 8.8 Validation Behaviour
A stock-out exceeding availability is blocked inline, showing the actual available quantity — not a generic "insufficient stock" message. Adjustment requires a reason before the action is enabled.

### 8.9 Empty States
A branch with no stock yet shows a clear "no items in stock" state distinguishing "record a stock-in" from "this branch hasn't received any items yet."

### 8.10 Loading States
Standard brief indicators; Transfer shows both legs' status together since it's a single atomic action, never appearing as if one leg succeeded before the other.

### 8.11 Error States
Insufficient stock → inline, available quantity shown. Interrupted transfer → surfaces as one atomic failure; no state ever shows stock "missing" from both locations.

### 8.12 Success Feedback
Stock-in/out recorded → Dashboard quantity updates immediately in place. Transfer completed → both branches' views reflect the change without a manual refresh.

### 8.13 Role-Based Visibility
Store/Inventory Officer, Company Admin → full. Field Engineer → stock-out only, and only via the Service Job flow (Module 8), never this module's own screens directly. Accounts → view valuation only.

### 8.14 Mobile Responsiveness
**Hybrid** — Store Officers may work from a tablet on the warehouse floor; the Dashboard and movement forms are designed to work reasonably on a mid-size touch device, though full desktop remains the primary context for reporting/valuation views.

### 8.15 Accessibility Considerations
Reorder-status indicators use both color and a text/icon signal. Quantity input fields clearly announce validation errors (insufficient stock) to assistive technology at the point of entry.

### 8.16 Offline Behaviour
**Not Applicable for this module's own screens** — however, stock-out triggered *from within* a Service Job (Module 8) inherits that job's offline behavior via Module 11's sync mechanism; this module's own Dashboard/forms are online-only.

### 8.17 Notification Behaviour
Low stock → surfaces in the Notification Center for Store/Purchase Officer, with a direct link to the item. Stock-out blocked → shown inline immediately to the requesting user. Transfer completed → notification to both branches' Store Officers.

### 8.18 Traceability
SRS Module 5 Section 6.6 → API Design Section 9.3.

---

## 9. Module 6 — Purchase & Vendor Management

*(SRS Module 6, API Design Section 10)*

### 9.1 Screen Inventory
Requisition List/Form, PO List/Detail, GRN Entry, Vendor Master.

### 9.2 Navigation Flow
Main Menu → Purchase → Requisitions / POs / GRNs / Vendors tabs. A Requisition, once approved, offers a direct "Convert to PO" action rather than requiring the user to navigate away and start a new PO from scratch.

### 9.3 User Journey
- **Purchase Officer:** Requisition List → reviews an approved requisition → Convert to PO → sends to vendor → tracks GRNs as they arrive against that PO.
- **Store Officer:** GRN Entry, reached directly from a PO's detail view, pre-filled with the remaining ordered quantity per line.

### 9.4 Screen Purpose
Requisition List/Form: raise and track purchase requests. PO List/Detail: manage purchase orders and their receipt status. GRN Entry: record goods received. Vendor Master: manage vendor records.

### 9.5 Layout Structure
PO Detail: header (vendor, status) + line-item table showing ordered vs. received quantity per line, live + a GRN history region beneath. GRN Entry: PO reference (fixed once opened from a PO) + per-line quantity fields, pre-filled with remaining amounts.

### 9.6 UI Components
Ordered-vs-received progress indicator per line item; PO status badge (Open/Partially Received/Fully Received/Closed); Amend action (distinct from Edit, only appears once a GRN exists).

### 9.7 Form Fields
PO: vendor (selector), line items (repeating item/quantity/price rows), linked requisition (auto-populated if converted). GRN: received quantity per line (numeric, pre-filled with remaining), received date.

### 9.8 Validation Behaviour
GRN quantity is capped at the remaining ordered amount inline — the field itself won't accept more, with a clear indication of the maximum. Attempting to edit a PO with existing GRN activity redirects straight to the Amend flow rather than allowing the edit to proceed and then fail.

### 9.9 Empty States
A new Vendor Master with no vendors shows a guided "add your first vendor" prompt.

### 9.10 Loading States
Standard brief indicators; no long-running async operations in this module beyond bulk import (shared pattern with Module 1/2).

### 9.11 Error States
Over-receipt attempt → prevented by construction (Section 9.8), not caught after submission. Vendor deactivated mid-process → new PO creation blocked for that vendor with a clear message; existing open POs remain visible and unaffected.

### 9.12 Success Feedback
GRN recorded → PO detail's received-quantity column updates immediately, status badge updates if now fully received.

### 9.13 Role-Based Visibility
Purchase Officer, Company Admin → create/edit requisitions and POs. Store Officer → GRN entry. Configured Approver → approve/reject (routed through Module 15's own UI, not duplicated here). Accounts → Vendor Bill view only.

### 9.14 Mobile Responsiveness
**Desktop-first** — procurement is a back-office, detail-dense workflow; not designed as a primary mobile experience.

### 9.15 Accessibility Considerations
The ordered-vs-received progress indicator carries a text equivalent (e.g., "60 of 100 received"), not conveyed by a bar's fill level alone.

### 9.16 Offline Behaviour
**Not Applicable** — procurement is a back-office function with no offline requirement.

### 9.17 Notification Behaviour
Requisition Pending Approval → routed through Module 15's notification mechanism. PO Approved → Notification Center for Purchase Officer. GRN Recorded → Notification Center for Purchase Officer and Accounts.

### 9.18 Traceability
SRS Module 6 Section 7.6 → API Design Section 10.3.

---

## 10. Module 7 — Sales, Quotation & Billing

*(SRS Module 7, API Design Section 11)*

### 10.1 Screen Inventory
Quotation Builder, Sales Order List/Detail, Invoice List/Detail, Credit/Debit Note Form.

### 10.2 Navigation Flow
Main Menu → Sales → Quotations / Sales Orders / Invoices tabs. An accepted Quotation offers a direct "Convert to Sales Order" action; a delivered Sales Order offers "Generate Invoice." Invoice Detail offers only "Issue Credit Note" — there is no Edit action anywhere on that screen (Section 10.6).

### 10.3 User Journey
- **Sales Executive:** Quotation Builder → sends to customer → on acceptance, Convert to Sales Order → tracks delivery → Accounts takes over for invoicing.
- **Accounts User:** Sales Order Detail → Generate Invoice (tax computed, rate locked automatically) → later, if a correction is needed, Issue Credit Note rather than any edit path.

### 10.4 Screen Purpose
Quotation Builder: author line items, tax, discount, validity. Sales Order Detail: track conversion and delivery. Invoice Detail: view a generated, immutable invoice. Credit/Debit Note Form: correct a finalized invoice.

### 10.5 Layout Structure
Quotation Builder: line-item table (primary) + tax/discount/currency summary region + validity period, with a clear visual state (Draft/Sent/Accepted/Expired) always visible. Invoice Detail: read-only display of all fields including the locked exchange rate and tax breakdown, with "Issue Credit Note" as the only available action.

### 10.6 UI Components
Line-item repeating table (reused pattern across Modules 6/7); status badge with an "Expired" treatment that visually disables the Convert action rather than allowing a click that then fails; multi-currency selector.

### 10.7 Form Fields
Quotation: customer (selector), line items (item/quantity/price/tax), currency (selector, defaults to tenant base), validity period (date, default +30 days).

### 10.8 Validation Behaviour
A Quotation past its validity date shows "Expired" and the Convert action is visually disabled with an explanation, replaced by "Re-validate" — never an active-looking button that fails on click.

### 10.9 Empty States
A new tenant's Quotation list shows a guided "create your first quotation" prompt.

### 10.10 Loading States
Invoice generation (tax computation + rate lock) shows a brief distinct "generating invoice..." state, since it's a meaningful, non-instant business action, not a routine save.

### 10.11 Error States
Expired quotation conversion attempt → prevented by construction. Credit Note amount exceeding the original invoice → inline, rejected before submission.

### 10.12 Success Feedback
Invoice generated → clear confirmation with the invoice number, and an immediate option to send it to the customer or download it.

### 10.13 Role-Based Visibility
Sales Executive → quotations, discounts up to their configured cap (above-cap discounts show a "requires approval" state rather than being silently blocked). Accounts → invoice generation, credit/debit notes.

### 10.14 Mobile Responsiveness
**Desktop-first** for quotation building and invoicing (detail-dense, multi-line-item work); customers themselves interact with quotations/invoices through the Portal (Module 16), which has its own separate, appropriately lighter design.

### 10.15 Accessibility Considerations
Currency and tax figures are presented with clear labeling (not relying on symbol/position alone) for assistive technology and international users.

### 10.16 Offline Behaviour
**Not Applicable** — sales/billing is a back-office and Portal function, not part of the offline-first Engineer workflow.

### 10.17 Notification Behaviour
Quotation sent → customer. Quotation expiring soon → Notification Center for Sales Executive. Invoice generated → customer. Credit Note issued → customer and Accounts.

### 10.18 Traceability
SRS Module 7 Section 8.6 → API Design Section 11.3.

---

## 11. Module 8 — Service Management

*(SRS Module 8, API Design Section 12 — the most operation-rich module, matching its API Design characterization)*

### 11.1 Screen Inventory
Ticket List (Kanban + table toggle), Ticket Detail (tabbed), Create Ticket dialog, Assignment screen, Job Execution flow (cross-referenced to Module 11's own screens), Approval screen.

### 11.2 Navigation Flow
Main Menu → Service → Ticket List, defaulting to Kanban view grouped by status, with a table-view toggle for a denser alternative. Selecting a ticket opens Ticket Detail with tabs (Details/Timeline/Documents/Billing/Approval) — the "Transition"/"Assign"/"Approve" actions are persistent regardless of active tab, not buried inside one.

### 11.3 User Journey
- **Customer (via Portal, cross-referenced Module 16):** raises a ticket → tracks its status.
- **Service Coordinator:** Ticket List (Kanban) → sees new tickets → Assign (auto-suggested or manual) → monitors SLA countdown per card → intervenes on breach alerts.
- **Field Engineer:** never uses this module's own back-office screens — works exclusively through the Engineer App's own Job Execution flow (Module 11), which is *the same conceptual action* (Submit Job Completion) as this module's API, presented through a completely different, mobile-first screen.
- **Approver:** Approval screen — reviews photos/material/signature side-by-side, Approve or Reject with a mandatory comment on reject.

### 11.4 Screen Purpose
Ticket List: browse/triage tickets. Ticket Detail: manage everything about one ticket. Create Ticket: raise a new one. Assignment: assign an engineer. Approval: review and decide on a completed job.

### 11.5 Layout Structure
Ticket List (Kanban): status columns (primary) with cards showing priority and a live SLA countdown, color-coded by proximity to breach. Ticket Detail: header (status, SLA) + tabbed body + a persistent action region for the ticket's current available actions (Assign/Accept/Complete/Approve, whichever apply to its current state). Approval screen: photo/material/signature shown together in one view for a single-glance review, not spread across tabs requiring extra navigation.

### 11.6 UI Components
Kanban board (drag-and-drop between status columns where the action is valid); SLA countdown indicator (color-coded); tabbed detail panel; approval review panel (media + data together); assignment picker showing auto-suggested candidates with their reasoning (skill/zone/load) alongside a manual override option.

### 11.7 Form Fields
Create Ticket: site/asset (selector), description (text, min-length enforced), priority (selector, default Medium), attachments (optional). Approval decision: decision (Approve/Reject), comment (required only on Reject, but always available).

### 11.8 Validation Behaviour
The Kanban card's available drag-targets are limited to valid next statuses — dragging to an invalid column is prevented, not attempted-and-reverted. The Approve/Reject action requires a comment specifically when rejecting; the Approve path doesn't force an unnecessary comment.

### 11.9 Empty States
A Coordinator's Kanban board with zero tickets shows a calm, clear "no open tickets" state — a genuinely good state, framed positively, not as if something is missing.

### 11.10 Loading States
SLA countdowns update live/continuously (not requiring a manual refresh) — this is a defining characteristic of the Ticket List's loading behavior, distinguishing it from a typical static list.

### 11.11 Error States
Incomplete job-completion submission (from the Engineer App, cross-referenced) surfaces on Ticket Detail as a clear "pending completion" indicator if viewed by a Coordinator, not an error state exactly, but a distinguishable in-progress state. Approval rejection without a comment → the Approve/Reject action itself won't submit until a comment is present for Reject.

### 11.12 Success Feedback
Ticket closed → the card/detail view reflects "Closed" immediately; if a chargeable job, a clear link to the resulting invoice is offered as the natural next step.

### 11.13 Role-Based Visibility
Customer (Portal) → own tickets only, and a subset of actions (raise, view, accept quotation-linked payment where applicable). Coordinator → full assignment/oversight within scope. Field Engineer → the Engineer App's own screens only, never this module's back-office UI. Approver → the Approval screen, scoped to their configured chain level.

### 11.14 Mobile Responsiveness
**Hybrid, by role rather than by screen:** the Coordinator/Approver-facing screens (Ticket List, Detail, Approval) are desktop-first; the Field Engineer's entire interaction with "tickets" happens through Module 11's genuinely mobile-first Job Execution flow — these are two different design solutions for two different roles' realities, not one screen forced to serve both.

### 11.15 Accessibility Considerations
SLA countdown color-coding is paired with a text/numeric indicator, never color alone. Kanban drag-and-drop has a keyboard-accessible equivalent (a status-change menu action) for users who can't use drag interactions.

### 11.16 Offline Behaviour
**Functionally required, fully offline** for the Field Engineer's Job Execution path — but that behavior lives entirely in Module 11's own screens and is documented there, not duplicated here. This module's own Coordinator/Approver-facing screens are online-only.

### 11.17 Notification Behaviour
Assigned → Engineer. Pending Approval → Approver. SLA Breach → Coordinator and Branch Manager, with the highest-priority treatment in the Notification Center of any event in this module. Closed → Customer. Reopened → original Engineer.

### 11.18 Traceability
SRS Module 8 Section 9.6 → API Design Section 12.3.

---

## 12. Module 9 — AMC (Annual Maintenance Contract) Management

*(SRS Module 9, API Design Section 13)*

### 12.1 Screen Inventory
Contract List/Detail, Renewal Calendar, Coverage Certificate view/download.

### 12.2 Navigation Flow
Main Menu → AMC → Contract List / Renewal Calendar tabs. Contract Detail offers "Add/Remove Covered Asset," "Renew," and "View Visit History" as persistent actions.

### 12.3 User Journey
- **Service Coordinator:** Renewal Calendar (color-coded by days-to-expiry) → spots a contract nearing expiry → reaches out to the customer → processes renewal (auto or manual per the contract's billing type).
- **Customer (via Portal):** views their own coverage and visit history, read-only.

### 12.4 Screen Purpose
Contract List/Detail: manage AMC contracts and coverage. Renewal Calendar: track upcoming renewals at a glance. Coverage Certificate: view/download proof of coverage.

### 12.5 Layout Structure
Contract Detail: header (customer, status, term) + covered-asset list (with an "Add Asset" action that runs the overlap check live) + scheduled-visit history. Renewal Calendar: a calendar-style view where each contract's expiry is color-coded by urgency (reusing the same countdown-visualization concept as Module 8's SLA indicators, applied to a longer timeframe).

### 12.6 UI Components
Coverage color-coded calendar; asset-coverage list with an inline overlap-conflict indicator when adding an asset already covered elsewhere; renewal action (context-sensitive: shows "Auto-Renewing" status for auto-recurring contracts, or an active "Renew Now" button for manual ones).

### 12.7 Form Fields
Contract: customer (selector), covered assets (multi-selector, validated live against overlap), billing type (selector), visit frequency (selector), term (date range).

### 12.8 Validation Behaviour
Adding an asset already covered by another active contract is blocked inline, with the conflicting contract named directly — not discovered only on save.

### 12.9 Empty States
A new Contract List shows a guided "create your first AMC contract" prompt.

### 12.10 Loading States
Bulk scheduled-visit generation (happens at contract activation) shows a brief "generating visit schedule..." state if it's not instantaneous, since it's producing multiple records at once.

### 12.11 Error States
Overlap attempt → prevented by construction. Auto-billing payment failure → the contract shows a distinct "payment issue" flag rather than an alarming failure state, since coverage isn't immediately revoked.

### 12.12 Success Feedback
Contract renewed → confirmation with the new term period clearly shown; scheduled visits for the new term appear immediately in the visit history.

### 12.13 Role-Based Visibility
Service Coordinator, Company Admin → full contract management. Field Engineer → executes scheduled visits through Module 8's own screens, not this module's. Customer (Portal) → own coverage, read-only.

### 12.14 Mobile Responsiveness
**Desktop-first** — contract management is a back-office function; the Portal's own customer-facing coverage view (Module 16) is separately designed for that context.

### 12.15 Accessibility Considerations
The Renewal Calendar's color-coded urgency indicators are paired with explicit day-count text, not color alone.

### 12.16 Offline Behaviour
**Not Applicable** — contract management is a back-office function; scheduled-visit *execution* inherits Module 11's offline behavior once the visit ticket exists, documented there.

### 12.17 Notification Behaviour
Nearing expiry → Coordinator and Customer. Auto-renewal invoice generated → Customer and Accounts. Scheduled visit due → assigned Engineer.

### 12.18 Traceability
SRS Module 9 Section 10.6 → API Design Section 13.3.

---

## 13. Module 10 — CRM

*(SRS Module 10, API Design Section 14)*

### 13.1 Screen Inventory
Lead Pipeline (Kanban), Lead/Opportunity Detail, Customer 360 View, Follow-up Task List.

### 13.2 Navigation Flow
Main Menu → CRM → Pipeline (Kanban, default) / Customer 360 tabs. A Won opportunity offers a direct "Convert to Customer" action from its card/detail, not a separate flow to find and re-create the customer.

### 13.3 User Journey
- **Sales Executive:** Pipeline → drags a lead through stages as it progresses → logs interactions along the way → on Won, converts to Customer with one action, all history carried forward automatically.
- **Branch Manager:** Customer 360 View for context before a customer escalation, seeing CRM interactions interleaved with Service tickets and Sales invoices in one timeline.

### 13.4 Screen Purpose
Lead Pipeline: manage the sales funnel visually. Lead/Opportunity Detail: manage one lead's information and history. Customer 360 View: see everything about a customer in one place. Follow-up Task List: track owed follow-ups.

### 13.5 Layout Structure
Pipeline (Kanban): stage columns (reusing the same Kanban pattern as Module 8's ticket board) with lead cards showing estimated value. Customer 360: one chronological timeline region interleaving CRM/Service/Sales events, not separate tabs per source.

### 13.6 UI Components
Kanban board (shared component pattern with Module 8); interleaved timeline (a distinct component from a simple activity log, since it merges data from three different modules into one coherent sequence); follow-up task reminder indicator.

### 13.7 Form Fields
Lead: name/company (text), contact info (phone/email, at least one required), lead source (selector), estimated value (numeric, optional).

### 13.8 Validation Behaviour
A likely-duplicate lead (matching phone/email) shows a warning with a "view existing" option, but doesn't block creation — the user decides whether to proceed or merge. A follow-up task without an assigned owner won't save; the owner field is highlighted as the blocker.

### 13.9 Empty States
A new Pipeline with no leads shows a guided "add your first lead" prompt across the stage columns.

### 13.10 Loading States
Customer 360's cross-module aggregation shows a brief loading state while assembling the interleaved timeline, since it's pulling from three different sources.

### 13.11 Error States
Conversion with missing mandatory Customer fields → the flow pauses with the specific missing fields highlighted, not a failure — the user completes them and proceeds, rather than starting over.

### 13.12 Success Feedback
Lead converted → clear confirmation, with a direct link to the new Customer record and its (now-populated) 360 view.

### 13.13 Role-Based Visibility
Sales Executive → own leads by default (team-wide only if explicitly granted). Branch Manager → branch-wide. Company Admin → all.

### 13.14 Mobile Responsiveness
**Hybrid** — the Pipeline Kanban and lead detail work reasonably on a tablet for a Sales Executive on the move; Customer 360's dense timeline is more comfortable on a larger screen but remains usable narrower.

### 13.15 Accessibility Considerations
The Kanban's drag-and-drop stage transitions have a keyboard-accessible equivalent (a stage-change menu), same principle as Module 8.

### 13.16 Offline Behaviour
**Not Applicable** — CRM is a back-office function with no Engineer App offline dependency.

### 13.17 Notification Behaviour
Follow-up task due → Notification Center for the assigned Sales Executive. Lead inactive beyond a configurable period → Sales Executive and Branch Manager.

### 13.18 Traceability
SRS Module 10 Section 11.6 → API Design Section 14.3.

---

## 14. Module 11 — Engineer Mobile App (Flutter, Offline-First)

*(SRS Module 11, API Design Section 15 — structurally distinct from every other module, mobile-first by definition)*

### 14.1 Screen Inventory
My Jobs (today's cached list), Job Detail, Job Execution Steps (Check-in → Diagnosis/AI Suggestion → Material Usage → Photos → Signature → Submit), Sync Status screen.

### 14.2 Navigation Flow
App Home → My Jobs (the day's pre-cached assignments) → Job Detail → Job Execution, a guided step-by-step flow rather than a free-form form — each step must be completed (or explicitly skipped where optional) before advancing to the next, since SRS defines this as an ordered sequence, not an arbitrary form.

### 14.3 User Journey
- **Field Engineer, connected:** opens My Jobs → selects today's first job → Check-in (GPS auto-captured) → reviews AI troubleshooting suggestions → logs material used → captures photos → captures customer signature → Submit → moves to the next job.
- **Field Engineer, disconnected (the defining scenario for this module):** identical journey, entirely usable with zero connectivity — every step above works offline, queues locally, and the Engineer proceeds through their full day without any indication that anything is "different" about being offline, beyond the sync-status indicator per job.

### 14.4 Screen Purpose
My Jobs: today's assigned work, cached for offline access. Job Detail: one job's information before starting execution. Job Execution Steps: the guided field-work flow. Sync Status: what's synced, pending, or needs attention.

### 14.5 Layout Structure
My Jobs: a single-column list, optimized for one-handed scrolling and tapping (mobile-first, not a responsive-desktop-layout scaled down). Job Execution: one step visible at a time (not a long scrolling form), with clear forward/back navigation and a visible step-progress indicator.

### 14.6 UI Components
Sync-status indicator per job card (Pending/Synced/Failed/Conflict — distinct visual treatment for each, since "Conflict" is meaningfully different from "Failed"); GPS auto-capture indicator with a manual-entry fallback; material-usage entry (searchable item selector + quantity, working from the same cached item list used offline); photo capture control; signature capture pad; AI troubleshooting suggestion panel (shown during the Diagnosis step, clearly marked as advisory).

### 14.7 Form Fields
Check-in: GPS coordinates (auto-captured), manual location note (shown only if GPS is unavailable). Material Usage: item (selector, from cached list), quantity. Completion: resolution notes (text, required).

### 14.8 Validation Behaviour
The Submit action stays disabled until every mandatory step is genuinely complete (photo captured, material entry present even if zero, signature captured) — each missing requirement is indicated at its own step, not as a single generic error at the end. This validation works identically online and offline.

### 14.9 Empty States
My Jobs with zero assignments for the day shows a calm, clear "no jobs scheduled today" state.

### 14.10 Loading States
Pre-caching the day's jobs (while online, before the Engineer heads out) shows a determinate progress indicator, not indefinite spinning, since it's a bounded, known-size operation. AI troubleshooting suggestions show a brief "checking for suggestions..." state that never blocks the Engineer from proceeding manually if it takes too long.

### 14.11 Error States
**A sync conflict is deliberately not presented as an "error"** — it's its own distinct state, showing both the offline-captured version and the server's current version side-by-side, with a clear explanation that both are preserved and one needs manual resolution (typically by a Coordinator, cross-referenced to Module 8). GPS unavailable → the Check-in step offers manual location entry immediately, without blocking progress.

### 14.12 Success Feedback
Each Job Execution step gives a brief, clear confirmation before advancing (so the Engineer always knows the prior step registered). A fully synced job shows a quiet, unobtrusive "Synced" indicator — success here should be calm, not celebratory, since it's the expected outcome of routine work.

### 14.13 Role-Based Visibility
Field Engineer only, strictly scoped to their own assigned jobs — there is no "browse all jobs" view in this app; it shows only what's relevant to this specific user's day.

### 14.14 Mobile Responsiveness
**Mobile-first, exclusively** — this entire module has no desktop-equivalent design; it is designed for a phone or small tablet held/used one-handed in field conditions (as stated directly in SRS Module 11's own NFRs), and every layout decision above reflects that as the *only* context, not one of several.

### 14.15 Accessibility Considerations
Large, clearly-spaced tap targets throughout, given field conditions (gloves, poor lighting, one-handed use) place a higher accessibility bar than typical office software. Sync-status states use both color and iconography/text, never color alone — critical given a Conflict state specifically must never be mistaken for a routine Synced state.

### 14.16 Offline Behaviour
**Functionally required — this module's entire reason for existing.** Every screen and every step of Job Execution works with zero connectivity: local action queue with ordered replay on reconnect, per-job sync status always visible, and conflicts explicitly surfaced (never silently resolved either direction) per BR-ENG-002. This is documented in full here rather than treated as an edge case, since it *is* the case.

### 14.17 Notification Behaviour
Sync conflict detected → high-priority, persists in the Notification Center until resolved (both for the Engineer and the Coordinator, cross-referenced Module 8). Sync failed after retries → Engineer, with a manual retry option surfaced directly from the notification. Job successfully synced → low-priority, subtle — this should never interrupt the Engineer's next task.

### 14.18 Traceability
SRS Module 11 Section 12.6 → API Design Section 15.3.

---

## 15. Module 12 — Notification Engine

*(SRS Module 12, API Design Section 16)*

### 15.1 Screen Inventory
Notification Center (recipient view), Notification Settings (Admin, event × channel matrix), Template Editor.

### 15.2 Navigation Flow
Notification Center is reached from a persistent, always-accessible icon/entry point (not buried in a menu), since it's checked frequently across every role. Notification Settings and Template Editor are reached from Company Settings, distinct from the Center itself.

### 15.3 User Journey
- **Any user:** taps the Notification Center from wherever they are in the app → sees unread items → taps one → lands directly on the relevant screen elsewhere in the platform (a ticket, an invoice, etc.) — the Notification Center is a cross-cutting entry point, not a destination in itself.
- **Company Admin:** Notification Settings → reviews the event × channel matrix → toggles non-critical channels per event, seeing In-App locked "on" for critical events with a clear explanation why.

### 15.4 Screen Purpose
Notification Center: see and act on one's own notifications. Notification Settings: configure which channels fire for which events. Template Editor: customize notification wording.

### 15.5 Layout Structure
Notification Center: a chronological list, unread visually distinct from read, each item linking directly to its source. Notification Settings: a matrix layout (events as rows, channels as columns), with the In-App column visually locked for critical-event rows rather than merely disabled.

### 15.6 UI Components
Notification list item (with a clear source-link); event × channel matrix (a distinct component from a typical settings form, since it's inherently tabular); template editor with protected placeholder markers (visually distinct from freely-editable text, so an Admin can see at a glance what can't be removed).

### 15.7 Form Fields
Settings row: channel toggles (Push/Email/WhatsApp/SMS — booleans; In-App shown but not interactive for critical events). Template: free text with protected placeholder segments.

### 15.8 Validation Behaviour
Attempting to toggle off In-App for a critical event is prevented at the interaction level — the toggle itself doesn't respond for that specific row, with a tooltip/inline explanation, rather than allowing the toggle and then rejecting on save.

### 15.9 Empty States
A Notification Center with nothing yet shows a plain, calm "no notifications" state — not an error or an unusual condition.

### 15.10 Loading States
Standard brief indicators; no long-running operations in this module's own screens.

### 15.11 Error States
Template edit attempting to remove a protected placeholder → prevented at the point of editing (the placeholder simply can't be deleted via normal text editing), not caught on save.

### 15.12 Success Feedback
Settings saved → brief, unobtrusive confirmation; the matrix reflects the new state immediately.

### 15.13 Role-Based Visibility
Notification Center → every role, showing only their own notifications. Settings/Template Editor → Company Admin only.

### 15.14 Mobile Responsiveness
**Hybrid** — the Notification Center must work well on mobile, since it's a cross-cutting entry point used from every context including the Engineer App; Settings/Template Editor are desktop-first administrative screens.

### 15.15 Accessibility Considerations
Unread notifications are distinguished by more than just a color/weight change — an explicit "unread" label or icon for assistive technology. The locked In-App toggle state is announced clearly, not just visually implied.

### 15.16 Offline Behaviour
**Not Applicable for configuration screens.** The Notification *Center* itself, when accessed from the Engineer App, shows whatever was last synced — cross-referenced to Module 11's own offline behavior rather than having its own separate offline design.

### 15.17 Notification Behaviour
This module *is* the notification mechanism — its own meta-event (dispatch failure rate exceeding a threshold) surfaces to Super Admin as a platform-health signal, distinct from any tenant-facing notification.

### 15.18 Traceability
SRS Module 12 Section 13.6 → API Design Section 16.3.

---

## 16. Module 13 — Document Management

*(SRS Module 13, API Design Section 17)*

### 16.1 Screen Inventory
Document Repository Browser (standalone), Document Tab (embedded within Asset/Customer/Site/Job records), Upload Dialog, Version History view.

### 16.2 Navigation Flow
Reached two ways: (a) a standalone Document Repository Browser under the main menu for cross-record search, and (b) a Document tab embedded directly within whichever record a document belongs to (Asset Detail, Ticket Detail, etc.) — the same underlying document, two different entry points depending on whether the user is starting from "find a document" or "I'm already looking at this asset."

### 16.3 User Journey
- **Field Engineer (via embedded tab):** on an Asset's Document tab → quickly finds the relevant manual without leaving the asset context.
- **IT Head (via standalone Browser):** searches across the whole repository by category/keyword for a document without knowing in advance which specific record it's attached to.

### 16.4 Screen Purpose
Repository Browser: search across all documents. Document Tab: manage documents for one specific record. Upload Dialog: add a new document or version. Version History: see a document's past versions.

### 16.5 Layout Structure
Document Tab: a list of attached documents grouped or filterable by category, with a clear "Upload" action. Upload Dialog: file selection + category picker + linked-record confirmation, in that order, since category determines size/type limits the file selection should respect.

### 16.6 UI Components
Document list item with category badge and preview thumbnail where applicable; upload dialog with drag-and-drop-style file selection (described behaviorally — a clear drop/select target, not a specific widget); version history timeline (reusing the timeline concept from Module 10's Customer 360, applied to document versions instead of business events); in-app preview panel (for PDFs/images).

### 16.7 Form Fields
Upload: file (with size/type validated against the selected category before acceptance), category (selector), linked record(s) (pre-filled if uploaded from an embedded tab, selectable if from the standalone Browser), notes (optional).

### 16.8 Validation Behaviour
Size/type limits are checked at file selection, before any upload begins — a user attempting an oversized file sees the rejection immediately, not after a wasted upload attempt. Category-based access is enforced at preview/download, independently of whether the document appeared in a list — a restricted document simply won't open for an unauthorized user even if visible in a list.

### 16.9 Empty States
A record's Document tab with nothing yet shows "no documents attached" with a direct upload prompt, distinguishing it clearly from an error state.

### 16.10 Loading States
Large-file upload shows a determinate progress indicator; preview generation for a large PDF shows a brief "preparing preview..." state rather than an indefinite spinner.

### 16.11 Error States
Oversized/wrong-type file → rejected at selection, with the specific limit stated. Unauthorized access attempt at preview/download → a clear "you don't have access to this document" state, distinct from a generic error, even in the rare case it's reached (e.g., via a stale link).

### 16.12 Success Feedback
Upload complete → the document appears in the relevant list immediately; re-upload (new version) → the version history updates in place, with the new version clearly marked as current.

### 16.13 Role-Based Visibility
Category-based, Company-configurable — a document category a role can't access is simply not shown in previews/downloads for them, even if its metadata (name, category) is visible in a list.

### 16.14 Mobile Responsiveness
**Hybrid** — Field Engineers frequently need document access (manuals, warranty cards) from the field via the embedded tab within the Engineer App's own context; the standalone Repository Browser is desktop-first for administrative/audit use.

### 16.15 Accessibility Considerations
Document previews include a text-equivalent description (filename, category) for screen-reader users who can't consume the preview visually. Upload progress is announced, not only visually indicated.

### 16.16 Offline Behaviour
Documents relevant to a Field Engineer's assigned jobs (manuals, prior photos) are cached for offline viewing as part of Module 11's own pre-cache — this module's own upload/browse screens are online-only, but the *read* case for cached documents is functionally required within Module 11's context.

### 16.17 Notification Behaviour
Document uploaded to a notification-configured category (tenant-optional) → configured recipients. Upload rejected → the uploading user, immediate and inline (not delayed to a notification, since they're present).

### 16.18 Traceability
SRS Module 13 Section 14.6 → API Design Section 17.3.

---

## 17. Module 14 — AI Module

*(SRS Module 14, API Design Section 18)*

### 17.1 Screen Inventory
AI Search Bar (global, not a standalone screen), AI Tools Menu (Power/UPS/Solar Calculators, BOQ Generator, Knowledge Base browser), Troubleshooting Suggestion Panel (contextual, within Module 8's Job Execution).

### 17.2 Navigation Flow
The AI Search Bar is globally accessible from anywhere in the platform (a persistent element, not a page to navigate to). The AI Tools Menu is a dedicated destination for the standalone calculators/BOQ/Knowledge Base. Troubleshooting suggestions appear *within* another module's own flow (Module 8's Diagnosis step) rather than as a separate destination a user navigates to deliberately.

### 17.3 User Journey
- **Any user:** types into the global AI Search Bar from wherever they are → sees ranked results across assets/tickets/documents/customers, scoped to what they're allowed to see.
- **Sales Executive:** AI Tools Menu → BOQ Generator → enters site requirements → gets an itemized starting point for a proposal.
- **Field Engineer:** mid-Job-Execution, sees troubleshooting suggestions surface automatically at the Diagnosis step, without navigating anywhere separately.

### 17.4 Screen Purpose
AI Search: find anything across the platform via free text. AI Tools Menu: access calculators and the BOQ generator. Troubleshooting Panel: surface relevant suggestions during field diagnosis.

### 17.5 Layout Structure
AI Search results: grouped by data type (Assets/Tickets/Documents/Customers), not one undifferentiated list. Calculators: a simple input-region-plus-computed-result layout, no navigation away from the inputs while adjusting them. Troubleshooting Panel: a compact, clearly "advisory" region within the existing Diagnosis step, not a full-screen takeover.

### 17.6 UI Components
Global search input (persistent, always reachable); grouped/ranked results list; calculator input forms with live-updating computed results; confidence-flagged suggestion cards (reusing the same confidence-indicator concept established in Module 2, applied to troubleshooting suggestions instead of extracted asset fields).

### 17.7 Form Fields
Calculators: numeric inputs specific to each type (load, backup time, power factor, etc.), each with plausible-range validation. BOQ Generator: site requirements (structured input).

### 17.8 Validation Behaviour
Calculator inputs validate range as entered (e.g., a negative load value is rejected immediately, not after calculation). AI-extracted or AI-suggested content is never presented as if already-applied — it's always visually and behaviorally distinct until a user explicitly confirms.

### 17.9 Empty States
AI Search with no matches shows a clear "no results" state with a suggestion to broaden the query, not a blank area.

### 17.10 Loading States
AI Search shows results progressively as they're found where feasible, or a brief "searching..." state otherwise. A degraded/unreachable AI service shows the same search interface still working via keyword fallback — the user isn't shown a broken-looking state, just a quieter results set with a subtle note.

### 17.11 Error States
AI service unreachable is deliberately **not** an error state — every AI-dependent feature has a defined fallback (keyword search, manual entry) that keeps the underlying task fully usable; the UI communicates "AI-enhanced results temporarily limited" as an informational note, not a failure.

### 17.12 Success Feedback
A troubleshooting suggestion applied/accepted → a brief acknowledgment, and the outcome (accepted/modified/rejected) is what's logged, not shown as a prominent success state, since it's a routine part of the workflow.

### 17.13 Role-Based Visibility
AI Search results are filtered through the searching user's own permissions — no separate configuration needed, since the underlying data's own access rules apply automatically.

### 17.14 Mobile Responsiveness
**Hybrid, context-dependent:** the global Search Bar and Troubleshooting Panel need to work well on the Engineer App (mobile-first, since that's where troubleshooting suggestions are actually consumed); the Calculators/BOQ Generator are more naturally desktop-first, used during proposal preparation.

### 17.15 Accessibility Considerations
Confidence indicators on suggestions use non-color signals. Calculator results are announced to assistive technology as they update, not only shown visually.

### 17.16 Offline Behaviour
**Not Applicable** — AI features require connectivity to the self-hosted inference service; within the Engineer App's offline mode, the Troubleshooting Panel simply doesn't appear (itself a form of the graceful degradation this module is built around) rather than showing a broken or error state.

### 17.17 Notification Behaviour
AI service degraded/unreachable for an extended period → Super Admin, affected Company Admins (a platform-health signal, not user-facing).

### 17.18 Traceability
SRS Module 14 Section 15.6 → API Design Section 18.3.

---

## 18. Module 15 — Approval Workflow Engine

*(SRS Module 15, API Design Section 19)*

### 18.1 Screen Inventory
My Pending Approvals, Approval Chain Builder (Admin), Delegation Form.

### 18.2 Navigation Flow
My Pending Approvals is reached from a persistent entry point (similar prominence to the Notification Center, since timely action matters). Approval Chain Builder is reached from Company Settings. Approving/rejecting a specific item is done inline from the pending list or by drilling into the source transaction (a PO, a ticket) — never a separate disconnected screen from the thing being approved.

### 18.3 User Journey
- **Approver:** My Pending Approvals → sees items awaiting them (including anything delegated to them) → reviews the underlying transaction's context → Approves or Rejects (comment required on reject).
- **Company Admin:** Approval Chain Builder → defines levels and their roles → attaches the chain to a trigger module/threshold.

### 18.4 Screen Purpose
My Pending Approvals: act on items awaiting decision. Chain Builder: configure approval routing. Delegation Form: hand off approval authority temporarily.

### 18.5 Layout Structure
My Pending Approvals: a list with each item summarizing its source transaction, with Approve/Reject actions available directly from the list for straightforward cases, and a "view full context" path into the source record for anything needing more review. Chain Builder: an ordered list of levels (role + order), with a type toggle (Sequential/Parallel) affecting how the list is interpreted.

### 18.6 UI Components
Pending-approval list item (transaction summary + inline actions); level-ordering control (add/remove/reorder levels); delegation date-range picker with a clear "currently active" indicator once set.

### 18.7 Form Fields
Chain: name (text), levels (repeating role + order), type (Sequential/Parallel selector), trigger module and threshold (selectors/numeric). Delegation: delegate (selector), date range.

### 18.8 Validation Behaviour
A chain can't be saved with zero levels — the Save action itself stays unavailable until at least one level exists, not a post-save rejection. Rejecting an item requires a comment — the Reject action's confirmation step includes the comment field directly, not a separate step that could be skipped.

### 18.9 Empty States
My Pending Approvals with nothing awaiting the user shows a calm "nothing pending" state — genuinely good news, not an unusual condition.

### 18.10 Loading States
Standard brief indicators; chain resolution (determining the current approver) happens fast enough that no dedicated loading state is typically needed.

### 18.11 Error States
Zero-level chain save attempt → prevented by construction. Rejection without a comment → the action itself won't submit, comment field highlighted.

### 18.12 Success Feedback
Approval/rejection recorded → the item disappears from My Pending Approvals immediately, with a brief confirmation; the source transaction (PO, ticket) reflects the decision without needing a separate refresh.

### 18.13 Role-Based Visibility
Chain Builder → Company Admin only. My Pending Approvals → the configured Approver role or an active delegate, showing only what's actually theirs to act on. Auditor → read-only history across all chains.

### 18.14 Mobile Responsiveness
**Hybrid** — approvals often need timely action regardless of device; My Pending Approvals is designed to work well on mobile (a Branch Manager approving from their phone), while Chain Builder (a configuration task) is desktop-first.

### 18.15 Accessibility Considerations
The Sequential/Parallel chain-type toggle clearly labels what each means in plain language, not just an icon distinction. Pending items awaiting the longest are distinguishable, not just visually but with an explicit "waiting X days" indicator for assistive technology.

### 18.16 Offline Behaviour
**Not Applicable** — approval decisions require connectivity; they are always an online, back-office (or Portal-adjacent) action, never part of the Engineer App's offline scope.

### 18.17 Notification Behaviour
New approval pending → the current-level approver or active delegate, always at least In-App regardless of other channel configuration. Approval delegated to you → the delegate. Delegation ending soon → the original approver.

### 18.18 Traceability
SRS Module 15 Section 16.6 → API Design Section 19.3.

---

## 19. Module 16 — Customer Self-Service Portal

*(SRS Module 16, API Design Section 20 — the platform's only externally-facing, customer-authenticated surface)*

### 19.1 Screen Inventory
Portal Home (Tickets / Assets & AMC / Invoices & Quotations / Profile tabs), Raise Ticket form, Profile update form.

### 19.2 Navigation Flow
Customer logs in → Portal Home, tabbed by category. Raising a ticket, accepting a quotation, and paying an invoice are each reachable directly from their relevant tab, without requiring the customer to understand the platform's own internal module boundaries (they never see "Module 8" or "Module 7" — just "My Tickets" and "My Invoices").

### 19.3 User Journey
- **Customer:** logs in → checks ticket status → raises a new one if needed → separately, reviews an invoice and pays it directly from the same screen, without needing to contact the tenant's staff for either.

### 19.4 Screen Purpose
Portal Home: the customer's own dashboard across tickets, assets/AMC, invoices/quotations, and profile. Raise Ticket: submit a new service request. Profile: update contact details.

### 19.5 Layout Structure
Portal Home: a simple tabbed structure, deliberately less dense than the equivalent internal screens (Ticket List, Invoice List) — this is a self-service surface for non-technical external users, not a scaled-down version of the staff tools.

### 19.6 UI Components
Simplified ticket-status list (fewer columns/filters than the internal Ticket List, since a customer doesn't need branch/priority-triage controls); "Pay Now" action (surfaced only where the tenant has enabled tenant-level payment collection, per Module 18); simplified document download list.

### 19.7 Form Fields
Raise Ticket: site (selector, restricted to the customer's own registered sites only), asset (optional, restricted similarly), description (text, min-length), photos (optional).

### 19.8 Validation Behaviour
Site/asset selection is restricted to the customer's own records at the selector level — there is no way to even attempt selecting another customer's site, since it's never offered as an option, not merely rejected after selection.

### 19.9 Empty States
A customer with no registered sites sees "Raise a Ticket" as unavailable, replaced with a clear support-contact message — never a broken or empty form.

### 19.10 Loading States
Standard brief indicators appropriate to a lighter, external-facing surface.

### 19.11 Error States
Any attempt to access data outside the customer's own scope (including via a manipulated link) results in a plain "not found" presentation — never revealing that the data exists but is inaccessible, which could itself leak information about another customer's records.

### 19.12 Success Feedback
Ticket raised → clear confirmation with an expected-next-step indication ("we'll assign this shortly"). Payment successful → clear confirmation with the receipt immediately available.

### 19.13 Role-Based Visibility
Customer only, strictly scoped to their own data — this entire module has no other role using its interface.

### 19.14 Mobile Responsiveness
**Mobile-first** — customers overwhelmingly access self-service portals from a phone; the design prioritizes that context, with desktop as the secondary, naturally-scaling case rather than the reverse.

### 19.15 Accessibility Considerations
Given this is the platform's only surface used by people entirely outside the organization (no assumption of trained staff), accessibility bar is set deliberately high: clear plain-language labels (no internal module jargon), strong color contrast, and full keyboard/screen-reader operability for every action including payment.

### 19.16 Offline Behaviour
**Not Applicable** — the Portal is a connected web experience; it has no offline mode, unlike the Engineer App.

### 19.17 Notification Behaviour
Ticket status changes → the customer, across their enabled channels (Email/WhatsApp/In-App). New invoice available → the customer.

### 19.18 Traceability
SRS Module 16 Section 17.6 → API Design Section 20.3.

---

## 20. Module 17 — Accounting / General Ledger

*(SRS Module 17, API Design Section 21)*

### 20.1 Screen Inventory
Chart of Accounts Editor, Ledger Views (GL/Customer/Vendor), Voucher Entry, Cash Book/Bank Book, Financial Reports.

### 20.2 Navigation Flow
Main Menu → Accounting → Chart of Accounts / Ledgers / Vouchers / Reports tabs. A posted Journal Entry's detail view offers only "Reverse/Adjust" — there is no Edit action anywhere on that screen, mirroring Module 7's Invoice treatment exactly (the same immutability principle, the same UI solution).

### 20.3 User Journey
- **Accounts User:** Voucher Entry → records a payment/receipt → Ledger Views to check running balances → Financial Reports on demand (Trial Balance, P&L, Balance Sheet) for period-end review.

### 20.4 Screen Purpose
Chart of Accounts: configure the account structure. Ledger Views: see balances and transaction history. Voucher Entry: record payments/receipts. Financial Reports: generate standard statements.

### 20.5 Layout Structure
Ledger View: account selector + a running-balance transaction list, each entry linking back to its source (an Invoice, a GRN, a manual voucher). Journal Entry Detail: read-only line-item display with the only available action being "Reverse."

### 20.6 UI Components
Account selector (searchable); running-balance ledger list; voucher entry form; report parameter selector (date range, branch) feeding into a generated report view.

### 20.7 Form Fields
Voucher: payee (selector), amount (numeric), payment mode (selector), account (selector), reference (optional text).

### 20.8 Validation Behaviour
A voucher/manual entry that wouldn't balance is prevented from saving, with a clear indication of the imbalance amount — the user sees exactly what's off before attempting to submit, not a rejection after the fact.

### 20.9 Empty States
A new tenant's Chart of Accounts (before any customization) shows the platform-provided default template with a clear "customize" path, not an empty configuration screen.

### 20.10 Loading States
Financial report generation shows a brief "generating report..." state, since it involves aggregating a period's transactions.

### 20.11 Error States
Missing account mapping on an auto-posting event → surfaces as a flagged item in the Ledger view for Accounts to resolve, not a silent gap the tenant discovers only at month-end. Attempted edit of a posted entry → there is no edit control to attempt; Reverse is the only path offered.

### 20.12 Success Feedback
Voucher recorded → the relevant ledger's balance updates immediately in view.

### 20.13 Role-Based Visibility
Accounts/Billing Officer → vouchers, ledger views, reports. Company Admin → Chart of Accounts configuration. Auditor → read-only across all of it.

### 20.14 Mobile Responsiveness
**Desktop-first** — accounting work is detail-dense and precision-oriented; not designed as a primary mobile experience.

### 20.15 Accessibility Considerations
Financial figures (debits/credits, balances) are labeled explicitly, not conveyed by column position or color alone, given the consequences of misreading a financial screen.

### 20.16 Offline Behaviour
**Not Applicable** — accounting is a back-office function with no Engineer App offline dependency.

### 20.17 Notification Behaviour
Auto-posting failed (missing mapping) → Accounts User and Company Admin. Month-end close reminder (tenant-optional) → Accounts User.

### 20.18 Traceability
SRS Module 17 Section 18.6 → API Design Section 21.3.

---

## 21. Module 18 — Payment Gateway, Subscription & Licensing Management

*(SRS Module 18, API Design Section 22 — split scope, mirroring every prior phase's platform/tenant separation)*

### 21.1 Screen Inventory
Platform Billing (Super Admin), Tenant Payment Settings (Company Admin), Payment Checkout, Offline Payment Recording form, Refund Request form.

### 21.2 Navigation Flow
**Platform Billing and Tenant Payment Settings are two entirely separate screens, never merged into one** — reached from completely different menu contexts (Super Admin's platform-level area vs. a tenant's own Company Settings), reinforcing the independence established at every prior phase visually as well as structurally.

### 21.3 User Journey
- **Super Admin:** Platform Billing → reviews tenant subscription statuses across the platform → follows up on lapses/renewals.
- **Company Admin:** Tenant Payment Settings → enables customer payment collection → configures a provider → their own customers subsequently see "Pay Now" on their invoices via the Portal (Module 16).
- **Customer (via Portal):** Payment Checkout, reached only from the Portal's own "Pay Now" action — this screen is never navigated to directly.

### 21.4 Screen Purpose
Platform Billing: manage tenant subscriptions. Tenant Payment Settings: configure customer payment collection for one's own business. Payment Checkout: complete a payment. Offline Payment Recording: log a manual payment. Refund Request: initiate a refund.

### 21.5 Layout Structure
Tenant Payment Settings: a clear enable/disable toggle (defaulting off, per BR-PAY-006) at the top, with provider configuration fields only appearing once enabled — nothing to configure for a feature that's off. Refund Request: original payment reference (fixed) + amount + reason, with a visible "requires approval" indication before submission, not a surprise afterward.

### 21.6 UI Components
Enable/disable toggle with contextual reveal (configuration fields appear only when enabled); provider-credential entry (masked, per BR-PAY-004 — credentials are never shown in full once saved); payment status badge (Pending/Processing/Success/Failed/Cancelled/Refunded/Partially Refunded, each visually distinct).

### 21.7 Form Fields
Offline Payment: amount (numeric, capped at outstanding), payment mode (selector), reference number (optional text), payment date (date, defaults today). Refund Request: amount (numeric, capped at original payment), reason (text).

### 21.8 Validation Behaviour
A refund amount exceeding the original payment (cumulative across prior partial refunds) is rejected inline before submission, with the remaining refundable amount shown. Offline payment amount is capped at the outstanding balance in the input itself.

### 21.9 Empty States
A Company Admin's first visit to Tenant Payment Settings (before enabling) shows a clear explanation of what enabling this does, not a blank configuration form.

### 21.10 Loading States
Payment Checkout (during the actual provider interaction) shows a clear "processing payment..." state — this is a moment where the user should not be left wondering if their action registered.

### 21.11 Error States
Payment failure → a clear, calm "payment didn't go through" state with a retry option, explicitly noting nothing else changed (no license/invoice impact) — never alarming, since payment failures are a routine, expected occurrence. Duplicate payment attempt on an already-paid invoice → prevented at the "Pay Now" action itself (it simply isn't offered once paid), not a failure after clicking.

### 21.12 Success Feedback
Payment successful → clear confirmation with the receipt/invoice reference immediately available. Refund processed → confirmation shown to whoever initiated it, with the new remaining-refundable amount reflected.

### 21.13 Role-Based Visibility
Platform Billing → Super Admin only. Tenant Payment Settings → Company Admin only. Payment Checkout/Pay Now → Customer, only where the tenant has enabled it (otherwise simply absent from the Portal, not shown-and-disabled). Refund processing → Accounts, gated by Module 15's approval flow.

### 21.14 Mobile Responsiveness
**Hybrid, by screen:** Payment Checkout (used by customers via the Portal) is mobile-first, consistent with Module 16's own classification. Platform Billing and Tenant Payment Settings are desktop-first administrative screens.

### 21.15 Accessibility Considerations
Payment status badges use text labels alongside color, never color alone — critical given the financial stakes of misreading a payment's actual state. Masked credential fields clearly indicate their masked state to assistive technology (not just visually obscured).

### 21.16 Offline Behaviour
**Not Applicable** — payment processing requires connectivity; not part of the Engineer App's offline scope.

### 21.17 Notification Behaviour
Payment successful → payer and Accounts. Payment failed → payer. Refund processed → payer and Accounts. Subscription grace period entered → Company Admin and Super Admin.

### 21.18 Traceability
SRS Module 18 Section 19.6 → API Design Section 22.3.

---

## 22. Module 19 — Reports & Dashboard

*(SRS Module 19, API Design Section 23 — a read-only terminus consuming every other module)*

### 22.1 Screen Inventory
Dashboard (role-based, default landing page), Report Catalog, Report Filter/Parameter form, Schedule Configuration, Dashboard Builder (Admin).

### 22.2 Navigation Flow
Dashboard is the default landing screen for every role on login (not a destination the user navigates to — it's where they arrive). Report Catalog is reached from a dedicated Reports menu; running a report stays within that flow rather than redirecting elsewhere.

### 22.3 User Journey
- **Branch Manager:** logs in → lands directly on their role's Dashboard, showing exactly the widgets relevant to their scope → navigates to the Report Catalog only when a specific, deeper report is needed beyond what the Dashboard summarizes.
- **Company Admin:** Dashboard Builder → composes what each role's Dashboard shows, from the available widget set — a role only ever sees widgets for data they actually have permission to view, since unavailable widgets simply don't appear in the builder's picker.

### 22.4 Screen Purpose
Dashboard: role-appropriate at-a-glance view on login. Report Catalog: browse and run available reports. Schedule Configuration: set up recurring report delivery. Dashboard Builder: compose per-role dashboards.

### 22.5 Layout Structure
Dashboard: a widget-grid layout, composition and content varying entirely by role (no fixed universal layout). Report Catalog: a searchable/filterable list of available reports, each offering Run/Export/Schedule actions directly.

### 22.6 UI Components
Configurable widget grid; report parameter form (date range, branch, other filters specific to each report); export-format selector (PDF/Excel/CSV); schedule configuration form (frequency + recipient picker, the picker itself only offering recipients who actually have permission for that report's data).

### 22.7 Form Fields
Schedule: report (selector), frequency (selector), recipients (multi-selector, permission-filtered), format (selector).

### 22.8 Validation Behaviour
The recipient picker for a schedule only offers people who already have permission for that report's underlying data — there's no way to even attempt adding an out-of-scope recipient, consistent with how role-based visibility is handled everywhere else in this document (hidden, not disabled-and-rejected).

### 22.9 Empty States
A newly-provisioned tenant's Dashboard shows sensible platform defaults immediately (not a blank grid waiting for configuration) — Company Admin customization is additive on top of a working baseline, per SRS's own framing that dashboards have defaults out of the box.

### 22.10 Loading States
A report expected to take longer than a brief synchronous wait automatically shows a "running in the background — we'll notify you" state rather than a long blocking spinner, consistent with the configurable async threshold established in API Design.

### 22.11 Error States
A report outside the user's permission scope simply doesn't appear in the Catalog — there's no error state for this case, since it's prevented from being reachable at all, the same "hidden not disabled" principle applied to reporting.

### 22.12 Success Feedback
Report run (small, synchronous) → results appear directly in place. Large export ready → a clear notification with a direct download link, since the user likely navigated away during processing.

### 22.13 Role-Based Visibility
Every widget and report is individually scoped to the viewing user's own permissions — this module never shows a "locked" report or widget; unavailable ones are absent entirely.

### 22.14 Mobile Responsiveness
**Hybrid** — the Dashboard (a quick at-a-glance check) should work reasonably on mobile for any role that might check it on the go; dense report generation/export is more naturally a desktop task.

### 22.15 Accessibility Considerations
Dashboard widgets convey their key figures in text, not only as charts/graphics — every visual data representation has a text-equivalent summary available.

### 22.16 Offline Behaviour
**Not Applicable** — reporting is an online, back-office/management function; the Engineer App has its own lightweight "My Jobs" view (Module 11), not this module's dashboard framework.

### 22.17 Notification Behaviour
Scheduled report delivered → configured recipients. Large export ready for download → the requesting user.

### 22.18 Traceability
SRS Module 19 Section 20.6 → API Design Section 23.3.

---

## 23. Full UI/UX Design Consistency Audit

Performed by direct inspection **and** automated parsing of the completed document, not by assertion.

| Check | Method | Result |
|---|---|---|
| All 19 modules present | Verified Modules 1–19 | **PASS** |
| All 18 template parts present in every module | Checked all 19 modules for all 18 numbered subsections | **PASS** — 19/19 modules, 0 missing parts |
| Offline Behaviour explicitly stated in every module | Checked all 19 modules for a Section .16 | **PASS** — including "Not Applicable" modules, none left silent |
| Mobile Responsiveness classification present and standardized | Checked all 19 modules' Section .14 for the approved terms (Desktop-first/Mobile-first/Hybrid) | **PASS after one correction** — Modules 1 and 2 (written during calibration, before the exact terminology was locked in your approval) used "desktop-primary"/"mobile-primary" instead of the approved "Desktop-first"/"Mobile-first" wording; corrected during this audit for consistency, since matching terminology across all 19 modules is itself part of the enterprise standard |
| Layout Structure / UI Components stay logical, not visual | Spot-checked for pixel values, color references, or framework-specific component names | **PASS** — none found |
| Dynamic Field Renderer reused, not redefined | Checked every module using dynamic/configurable fields (Modules 1, 2) | **PASS** — both cite the same shared concept explicitly rather than defining a new one |
| Every module traces to SRS and API Design | Checked all 19 modules' Traceability sections | **PASS** |
| BRS/SRS/Phase 4/Phase 5 unchanged | No edits made to any frozen document during this phase | **PASS** — confirmed by construction |

**Issues found: one terminology inconsistency, corrected in place. Zero Critical. Zero High.**

---

## 24. Phase 6 (UI/UX Design) Status Recommendation

All modules complete, fully traceable, behaviorally (not visually) specified, and consistent with your four frozen enterprise standards. The one finding (terminology drift in the two calibration modules, predating your formal approval of the exact wording) has been corrected in place, not left as an open item.

**Recommendation: UI/UX Design is ready to be declared Complete, Approved, and Frozen**, on your confirmation — same discipline as every phase before it.

**Standing item, unchanged from Phase 5:** the standalone ER Diagram remains deferred at your instruction, ready to produce whenever requested.
