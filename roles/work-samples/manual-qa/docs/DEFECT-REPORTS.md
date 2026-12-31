# Defect reports — confirmed independent synthetic UI findings

Both findings were reproduced twice in isolated OrderFlow Chromium browser runs with a fresh synthetic DB. Baseline `95d1256d3ef45ee3d9cd69887957814257dc9a73`. No company/customer data or production vulnerability is asserted. Source app was not modified by this work sample.

## MQ-BUG-001 — Delayed prior-tenant list response overwrites new tenant's view

**Trace:** MQ-034 / AUTH-02 / RES-01. **Severity:** critical privacy boundary in the synthetic app; **Priority:** P0. **Status on baseline:** reproduced / open. **Classification:** UI stale-session data rendering; separate API authorization enforcement remains intact.

**Preconditions:** start local OrderFlow with clean DB; open Chromium; controlled local network delay available. Accounts alpha-manager and beta-manager are fictional test accounts.

1. Intercept the alpha-manager GET `/api/orders?status=all&search=&page=1&limit=5`. Let the request reach the real local service and hold its actual successful response; do not fabricate data.
2. Sign in as alpha-manager. Wait until the real response is captured but withheld from the browser.
3. Sign out before releasing it. Sign in as beta-manager. Allow beta list response to render; confirm beta identity and beta rows.
4. Release the earlier alpha response. Observe table, identity, status and pagination.
5. Independently GET any stale alpha order ID as beta-manager; observe 404 from the API.

**Expected:** beta identity continues to display only beta data; late alpha responses must not update the signed-in session's UI.  
**Actual:** identity remains beta-manager but page renders alpha order IDs/customer names/totals. Independent beta request for one stale alpha order returns 404. No unauthorized mutation was attempted. This confirms a client-side context race, not a server-side permission bypass.

**Evidence:** [before release](../evidence/MQ-034-before-release.png) · [after release](../evidence/MQ-034-after-release.png) · [actual raw response/row observation](../evidence/observations.json).

**Likely source cause:** `app/app.js` → asynchronous `load()` obtains data from an earlier auth context, then unconditionally calls `body.replaceChildren(...data.items.map(rowFor))`, updates total/page and reads current global token. Logout and new login do not invalidate the previous request's eventual completion. This is code-level inference; reproduction is actual.

**Proposed fix verification:** invalidate stale loads on session change; compare captured session/request generation before rendering or setting errors. Retest same controlled ordering, same-tenant and different-tenant login, logout while pending, empty list, viewer switch, and successful newest request. Re-run core role, auth and API deny checks. Preserve source-run failure and report corrected build separately.

## MQ-BUG-002 — Out-of-order filter requests leave control and data inconsistent

**Trace:** MQ-035 / LIST-01 / RES-02. **Severity:** major functional correctness; **Priority:** P1. **Status on baseline:** reproduced / open.

1. Sign in alpha-manager; seed includes shipped and processing orders.
2. Select processing and Apply filter. Capture and hold the actual successful processing GET response.
3. Choose shipped and Apply; allow its real response to render. Confirm shipped filter and shipped row(s).
4. Release the earlier processing response.

**Expected:** the selected shipped filter continues to display only shipped records.  
**Actual:** the selected filter remains shipped, yet processing rows overwrite the list. The stale rows expose processing-specific actions and could cause confusion. No mutation was attempted.

**Evidence:** [before release](../evidence/MQ-035-before-release.png) · [after release](../evidence/MQ-035-after-release.png) · [actual timing trace](../evidence/observations.json).

**Likely source cause:** `app/app.js` `load()` has no latest-request sequence check; late completion can overwrite newer control/data state. Discard outdated results, including stale error messages. Retest query changes, clear filter, pagination, empty results and failed requests in varying completion order.

## Additional follow-up (not counted as confirmed failure)

MQ-036: local 503 fixture displayed a clear error and later successful retry restored correct shipped rows, meeting this case's declared outcome. The previous error text remained visible after the successful retry. This may be a misleading status UX issue; clarify desired behavior before assigning a definitive defect. Actual value recorded in the raw observation. Do not inflate defect count.

## Original accessibility locator blocker

Initial MQ-039 tool observation used exact label locator which failed on the select, while the actual accessibility snapshot showed correctly named Product/Quantity/Customer/Status/Search controls. Retained [initial raw result](../evidence/initial-attempt/observations.json) and [locator diagnostic](../evidence/initial-attempt/MQ-039-locator-diagnostic.png). Corrected observation queried actual roles and accessible names (not the product code); final MQ-039 passed with [accessibility tree](../evidence/MQ-039-accessible-tree.txt). No product defect was fabricated.
