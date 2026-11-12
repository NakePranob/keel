# ADR practice and API style-guide decision checklists (HTTP/JSON), compared with our decision list

Our list being compared: workload; architecture style; data across modules; data ownership; response and error contract; permissions; audit; removing data; concurrent edits; identifiers; migrations; pagination; who is calling; shared values (money/time/versioning); API spec; testing; conditional: events, personal data, tenants, integrations, files, reports, operations.

## ADR formats and practice: which fields matter, and how teams link ADRs to enforcement

### Takeaway
Every mainstream format keeps the same core: context, decision, status, consequences, plus a supersede link. MADR 4 adds optional "Considered Options", "Decision Drivers", and a **Confirmation** section that says how compliance is checked (review, ArchUnit-style tests). That section is the explicit hook from "decision" to "automated check". The fitness-function literature (Building Evolutionary Architectures, Thoughtworks Radar) supplies the enforcement idea. The specific "one ADR → at least one fitness function" mapping comes from practitioner blogs, not from a canonical standard.

### Cited Findings
- **Nygard (2011), the original:** Title, Context, Decision, Status, Consequences.
  - Context states the forces "in value-neutral terms". The Decision is in active voice ("We will ...").
  - Consequences list positive, negative and neutral effects.
  - Statuses: proposed, accepted, deprecated, superseded. A superseded ADR is kept and points to its replacement ("keep the old one around, but mark it as superseded").
  - Numbering is sequential and numbers are never reused.
  - Length is "one or two pages". Files live in the repo at `doc/arch/adr-NNN.md`.
  - [Nygard, Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions)
- **MADR 4.0.0, released 2024-09-17:** [MADR](https://adr.github.io/madr/)
  - Sections: Context and Problem Statement, Decision Drivers (optional), Considered Options, Decision Outcome, Consequences (optional), **Confirmation** (optional), Pros and Cons of the Options (optional), More Information (optional).
  - YAML front matter, all fields optional: `status`, `date`, `decision-makers`, `consulted`, `informed`.
  - Status values: proposed, rejected, accepted, deprecated, plus a "superseded by ADR-XXXX" form.
  - MADR 3.0 merged the separate positive and negative consequences sections into one "Consequences" section.
- **MADR Confirmation section:** It describes how compliance with the ADR is or will be checked. Examples given are design or code reviews and automated tests such as ArchUnit. The template notes that many ADRs include it, even though it is optional. [MADR](https://adr.github.io/madr/)
- **MADR tooling notes:** MADR recommends markdownlint for the ADR files themselves and borrows adr-tools' lowercase-dashed file naming. [MADR](https://adr.github.io/madr/)
- **Y-statements (Olaf Zimmermann, SATURN 2012):** One sentence with six slots: context/use case, facing a concern, decided for an option, neglected alternatives, to achieve a goal, accepting a downside. It draws on Fairbanks' Architecture Haikus. Zimmermann concedes the long sentence can be split into two or three. [Zimmermann, Y-statements](https://medium.com/olzzio/y-statements-10eb07b5a177); [Design Practice Repository, ADR Y-Form](https://socadk.github.io/design-practice-repository/artifact-templates/DPR-ArchitecturalDecisionRecordYForm)
- **Fowler's ADR bliki:** Same status lifecycle: proposed while under discussion, accepted once active, superseded "with a link to the superseding ADR". [Fowler, Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html)
- **adr-tools:** Supersession happens when the new record is created (`adr new -s 3`). `adr link` records other relations such as amends. [hascode, Managing ADRs with adr-tools](https://www.hascode.com/managing-architecture-decision-records-with-adr-tools/)
- **log4brains:** Uses date-prefixed file names (YYYYMMDD-name) rather than sequence numbers, to avoid merge conflicts. Superseding is done by editing the old record's status and linking it from the new one. These details are secondhand. [log4brains issue #107](https://www.github.com/thomvaill/log4brains/issues/107); [v-sekai ADR using log4brains](https://v-sekai.github.io/manuals/decisions/20210212-use-log4brains-to-manage-the-adrs.html)
- **Fitness functions:**
  - Definition, quoting Building Evolutionary Architectures: "an objective integrity assessment of some architectural characteristics". They are used to preserve those characteristics in an "automated, continual manner".
  - They can be built from unit tests, metrics and monitors.
  - On the Thoughtworks Radar the technique was in **Trial** (Nov 2017 / May 2018) and is no longer on the current edition.
  - [Thoughtworks Radar, Architectural fitness function](https://www.thoughtworks.com/radar/techniques/architectural-fitness-function)
- **Linking ADRs to checks (secondary sources):** [dsebastien](https://concepts.dsebastien.net/concept/architectural-fitness-functions/); [DEV, Operationalizing ADRs with fitness functions](https://dev.to/alexandreamadocastro/stop-architecture-drift-operationalizing-adrs-with-automated-fitness-functions-22oi); [InfoQ, Fitness functions](https://www.infoq.com/articles/fitness-functions-architecture/); [DEV, continuous arch testing](https://dev.to/kamilbaczek/architecture-governance-keeping-your-systems-design-on-track-with-continuous-arch-testing-4k4k)
  - Practitioner write-ups recommend recording the fitness function inside the ADR and wiring it into CI.
  - One suggests mapping every active ADR to at least one fitness function.
  - ArchUnit, NetArchTest and ArchUnitNET rules run as ordinary unit tests. Examples: a domain package must not import infrastructure, slices must be free of cycles, a module integrates only through events.

### Inferences
- The minimal useful field set for an API-convention ADR:
  - Context, Decision, Consequences, Status with supersedes/superseded-by (Nygard's core).
  - Considered Options (MADR).
  - Confirmation, naming the concrete check: linter rule, archtest, contract test.
- Confirmation is the field that makes a decision list enforceable. Each item on our list could carry a "checked by" line that points at a Spectral/Redocly rule, a Go archtest, or a test, or that states "review only".
- Y-statements suit a checklist where many small decisions need one line each. MADR suits the few contested ones (error status codes, pagination style).

### Gaps
- I did not read the log4brains or adr-tools READMEs directly. The supersede mechanics above come from secondary pages and an issue thread.
- I found no primary, canonical source (book chapter text) that prescribes an "ADR → fitness function" mapping. The book defines fitness functions. The pairing with ADRs is practitioner convention.
- I did not verify whether MADR 4.0.0's released template differs from the development template shown on the site; the site itself flags this.

## API style guides: what they recommend on each convention topic

### Takeaway
The guides agree on:
- RFC 3339 timestamps.
- Opaque string ids.
- A decimal-string-or-object money type, never a float.
- Cursor/token pagination with no (or optional, estimated) totals, designed in from day one.
- Machine-readable, stable error codes separate from human messages.
- Idempotency keys for POST.
- ETag/If-Match for optimistic concurrency.
- "No breaking changes" as the default.

They split on:
- JSON field case: Zalando uses snake_case, Azure uses camelCase.
- Error envelope: RFC 9457 Problem Details (Zalando, adidas) versus a vendor `error` object (Azure, Google, Stripe, PayPal).
- 400 versus 422: Zalando bans 422.
- The status for an ETag mismatch: 412 (Zalando, HTTP semantics) versus 409/ABORTED (Google).
- Versioning: media type (Zalando) versus `api-version` date query parameter (Azure) versus account-pinned dated header (Stripe).

### Cited Findings

#### Error format
- **RFC 9457 (July 2023, obsoletes RFC 7807):** [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457.html)
  - Media type `application/problem+json`. Members: `type` (URI, defaults to `about:blank`), `status` (advisory only), `title` (stable per type), `detail` (occurrence-specific; clients should not parse it), `instance`.
  - Extension members are allowed, and clients must ignore ones they don't know.
  - For several validation failures, a type can define an extension such as an `errors` array. Generic batch types that mix unrelated problems are discouraged.
  - It is "not a debugging tool": don't leak stack traces.
  - If an API already has a suitable error format it can keep it.
- **Zalando:** #176 "MUST support problem JSON", #177 "MUST not expose stack traces", #151 "MUST specify success and error responses". [Zalando RESTful API Guidelines](https://opensource.zalando.com/restful-api-guidelines/)
- **Azure:**
  - Error body is an `error` object (`code`, `message`, optional `target`, `details`, `innererror`).
  - "DO return an `x-ms-error-code` response header", and the body's top-level `code` must be identical to it.
  - [Azure REST API Guidelines](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Google AIP-193:** [AIP-193](https://google.aip.dev/193)
  - Errors are `google.rpc.Status` with a canonical code, and every error must include `ErrorInfo`.
  - `ErrorInfo.reason` is UPPER_SNAKE_CASE, at most 63 characters, unique within its `domain`. The (reason, domain) pair must stay consistent over time and must not be reused for a different error.
  - `metadata` keys may be added but never removed, and any request-specific detail in the message must also appear in metadata.
  - `LocalizedMessage` carries a translated message.
  - If an RPC never returned ErrorInfo, `Status.message` must stay stable.
- **Stripe:** [Stripe Errors](https://docs.stripe.com/api/errors)
  - Error object fields: `type` (`api_error`, `card_error`, `idempotency_error`, `invalid_request_error`), `code`, `decline_code`, `message`, `param` (the field that failed), `doc_url`, `request_log_url`.
  - Status codes: 400 for a missing parameter, 402 when "the parameters were valid but the request failed", 409 for a conflict with another request such as the same idempotency key, 424 for an external dependency failure, 429.
- **PayPal:**
  - Error body: `name`, `message`, `debug_id` (internal id used for correlation and support), `details[]` (field, value, location, `issue` code, description) and `links[]`.
  - The description "can change over the lifetime of an API", so clients must branch on issue codes.
  - [PayPal REST responses](https://developer.paypal.com/api/rest/responses/); [PayPal errors overview](https://developer.paypal.com/api/errors/overview)

#### 400 vs 422, and 409 vs 422 for business rules
- **Zalando:**
  - 400 also covers business and semantic validation. **422: "We do not recommend this code to be used as 400 already covers most use-cases."**
  - 409 is used for "conflict with the current state of the target resource" and must be documented. Robust (idempotent) creation should return 200/204 rather than 409.
  - Conflicts from `If-*` headers use 412. 428 means a conditional request is required.
  - #220 "MUST use most specific HTTP status codes", #150 "SHOULD only use most common".
  - [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Azure:**
  - 400 for invalid query parameters or headers.
  - 409 when an `Operation-Id` matches an existing operation (unless it is an identical retry).
  - 412 when a precondition fails.
  - 422 does not appear in the portion read.
  - [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Stripe:** Uses 402 rather than 422 for "valid parameters, but the request failed". [Stripe Errors](https://docs.stripe.com/api/errors)
- **RFC 9110:**
  - 422 Unprocessable Content means the content type and syntax are understood but the instructions can't be processed (§15.5.21).
  - 409 Conflict means a conflict with the current state of the target resource (§15.5.10).
  - I could not quote the exact wording because the fetched page was truncated.
  - [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html#name-422-unprocessable-content)

#### Pagination
- **Zalando:** #159 MUST support pagination, #160 "SHOULD prefer cursor-based pagination, avoid offset-based pagination", #254 "SHOULD avoid a total result count", #248 response page object, #161 pagination links. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Google AIP-158:** [AIP-158](https://google.aip.dev/158)
  - `page_size` is optional: 0 means the server default, values above the maximum are coerced down, and a negative value is INVALID_ARGUMENT.
  - `page_token` and `next_page_token` must be opaque and URL-safe. Base64 of a readable token "does not count" as obfuscation, and tokens grant no access.
  - An empty `next_page_token` is the only end signal. A page can be short, even empty, while more results exist.
  - `total_size` is optional and may be an estimate.
  - Changing other parameters mid-pagination is INVALID_ARGUMENT. Tokens may expire (about 3 days).
  - **Adding pagination later is a breaking change**, so ship it from the start with a finite default.
  - An optional `skip` field is allowed.
- **Azure:** [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
  - A list is an object with a top-level `value` array and `nextLink` (an absolute URL), and `nextLink` is omitted on the last page.
  - "YOU SHOULD NOT return a `count`", because it may be expensive.
  - Adding paging later is breaking.
  - Filtering and ordering must stay the same across pages.

#### Idempotency
- **Stripe:** [Stripe Idempotent requests](https://docs.stripe.com/api/idempotent_requests)
  - The `Idempotency-Key` header is accepted on all v1 POSTs, and sending it on GET/DELETE has no effect.
  - Use a V4 UUID or similar, up to 255 characters, with no PII.
  - The first response (status and body, **including 500s**) is saved once execution begins.
  - Reusing a key with different parameters is an error (`idempotency_error`, 409).
  - Validation failures and concurrent conflicts are not saved, so they can be retried.
  - Keys may be pruned after at least 24 hours.
  - In API v2, retries drive failed work to completion instead of replaying a saved 500.
- **Zalando:** #229 SHOULD design POST/PATCH idempotent, #231 SHOULD use a secondary (natural/business) key for idempotent POST, #230 MAY support the `Idempotency-Key` header. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Azure:** [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
  - "_all_ service operations (including POST) **must** be idempotent".
  - Prefer PUT/PATCH for create. POST create is allowed but must be idempotent.
  - Support OASIS Repeatable Requests (`Repeatability-Request-ID`) on POST, with a tracking window of at least 5 minutes.

#### Optimistic concurrency
- **Zalando:** #182 "MAY consider to support ETag together with If-Match/If-None-Match". The ETag may be a body hash, a hash of a last-modified field, or an entity version number. A failed `If-Match` returns 412. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Azure:**
  - "DO honor any precondition headers", "YOU SHOULD return an ETag" on operations that return the resource, and support `If-Match`/`If-None-Match` (304 on a matching GET).
  - Prefer ETags over Last-Modified because last-modified "cannot distinguish updates made less than a second apart".
  - [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Google AIP-154:** [AIP-154](https://google.aip.dev/154)
  - An `etag` string field sits on the resource. Values should be quoted per RFC 7232, and weak etags use `W/`.
  - On mismatch the service must return **ABORTED (HTTP 409)**. A 2021 changelog entry changed this from FAILED_PRECONDITION (HTTP 400).
  - Etags are optional by default. A service may require them and reject a request without one as INVALID_ARGUMENT.
  - For Delete, the etag goes on the request message.

#### Versioning and breaking changes
- **Zalando:** #106 MUST not break backward compatibility, #107 SHOULD prefer compatible extensions, #113 SHOULD avoid versioning, #114 MUST use media-type versioning, #115 MUST not use URL versioning, #116 MUST use semantic versioning. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Azure:** [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
  - A required `api-version` query parameter in `YYYY-MM-DD` format (with a `-preview` suffix for previews). A missing version is 400 `MissingApiVersionParameter`.
  - No version segment in the path. "DO NOT introduce any breaking changes". Changes are reviewed by the API Stewardship Board.
  - Preview lasts at most 1 year.
  - Adding a required field after v1 is breaking.
  - Unrecognized headers must not fail the request.
- **Stripe:** [Stripe Upgrades](https://docs.stripe.com/upgrades); [Stripe API versions](https://docs.stripe.com/api-versions)
  - Each account has a default API version, overridable per request with the `Stripe-Version` header. Stripe recommends pinning the version in code.
  - Webhook endpoints carry their own `api_version`.
  - Versions are dated with a codename, e.g. `2026-10-28.endive`.
  - The documented compatible changes include new resources and new optional request parameters. Clients should ignore unknown fields and event types.
  - Since 2024-09-30.acacia, Stripe ships monthly non-breaking releases plus twice-yearly breaking ones. This last claim comes from search snippets of Stripe's own docs; I did not open that page directly.

#### Ids, money, time, field case, nulls, deletion
- **Ids:**
  - Azure: ids are opaque strings, compared case-sensitively. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
  - Zalando: #144 "SHOULD only use UUIDs if necessary", #174 common field names. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Money:** Zalando #173 "MUST use the common money object". The amount is a decimal, never a float/double ("precision can be lost"). The currency field (ISO 4217) wasn't in the section I read. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Time:**
  - Azure: RFC 3339 in bodies, `YYYY-MM-DDTHH:mm:ss.sssZ` in query strings, IMF-fixdate in headers. Durations carry their unit in the name (`ttlSeconds`). [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
  - Zalando: #169 standard formats, #255 appropriate formats, #235 naming convention for date/time properties. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Field case:**
  - Zalando #118: "property names must be snake_case (and never camelCase)", and #130 the same for query parameters. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
  - Azure: "DO use camel case for all JSON field names", without upper-casing acronyms. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Nulls (Azure):** Don't send null fields in responses, because absent and null mean the same. Null in a request is accepted only in a merge-patch, where it means delete the field. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Soft delete (Google AIP-164):** [AIP-164](https://google.aip.dev/164)
  - It is optional. Delete returns the resource with `delete_time` and `purge_time`. `expire_time` was renamed to `purge_time` in 2023.
  - `POST :undelete` restores a resource. Undeleting one that is not deleted returns ALREADY_EXISTS (409).
  - An optional `:expunge` method needs its own permission.
  - List hides deleted resources unless `show_deleted` is set. Get still returns a soft-deleted resource.
  - The purge window should be documented (e.g. 30 days).
  - PERMISSION_DENIED is checked before existence.
- **DELETE in Zalando and Azure:**
  - Zalando: DELETE returns 200/204/202. Afterwards a GET gives 404 or 410 (410 for "traceably deleted"). The resource must not be reachable at its endpoint after deletion. There is no soft-delete rule. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
  - Azure: DELETE returns 204 with no body and should avoid 404, since methods are idempotent. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Permissions vs existence (Google AIP-193):** PERMISSION_DENIED must be checked before resource existence, and NOT_FOUND applies only when the caller has permission. [AIP-193](https://google.aip.dev/193)

### Inferences
- **Error contract:** Our list needs these explicit sub-decisions:
  - The envelope: RFC 9457 or our own.
  - A stable machine code: Google `reason`, PayPal `issue`, Stripe `code`.
  - Per-field errors: Stripe `param`, PayPal `details[].field`, an RFC 9457 `errors` extension.
  - A correlation id: PayPal `debug_id`, RFC 9457 `instance`.
  - A localized human message, kept separate from the code.
  - A status-code table, including a one-line 400-vs-422 and 409-vs-412 ruling. The guides genuinely disagree here, so it is a decision, not a fact.
- **Concurrent edits:** The guides choose ETag/If-Match, not a version field in the body. Zalando allows the ETag value to *be* a version number, so a DB `version` column can back an ETag. The status code to pick is 412 (HTTP-native, Zalando/Azure) or 409 (Google ABORTED).
- **Pagination:** Google and Azure both say adding pagination later is breaking. That makes "every list endpoint paginates from day one" a defensible lint rule.
- **Removing data:** Google's AIP-164 is the only guide with a full soft-delete contract (delete_time/purge_time, undelete, show_deleted). Zalando and Azure assume hard delete with 404/410.

### Gaps
- **Google field-case rule:** I did not read AIP-140, so it is unverified that Google uses lower_snake_case in proto, mapped to lowerCamelCase in JSON.
- **Other AIPs not opened:** AIP-155 request_id idempotency, AIP-151 long-running operations, AIP-161 field masks, AIP-180 backwards compatibility.
- **adidas:** I read only the landing page. Confirmed: Spectral ruleset `adidas-spectral.yaml`, RFC 2119 wording, last reviewed February 2025. Not confirmed: its error format, field case and pagination positions.
- **PayPal:** I found no public PayPal API *style guide* page, only API reference error docs.
- **JSON:API:** I did not fetch the spec. Its error object, `page[...]` pagination family, sparse fieldsets, and camelCase/kebab recommendations are not cited here.
- **Zalando, not read:** the full compatible/incompatible change definition (#108, `x-extensible-enum`), currency/RFC 3339 detail, and the optimistic-locking appendix comparison. These are past offset 200000 of the page.
- **RFC 9110:** exact wording for 400/409/422 is not quoted (the fetch was truncated).
- **Azure throttling:** 429 / Retry-After guidance falls in the unread final ~9k characters.

## Which guide topics are missing from our decision list

### Takeaway
Our list covers the large architecture-level choices well. The guides also make many interface-level conventions explicit decisions, and our list only implies them under "response and error contract" or "shared values". The clearest omissions:
- JSON field case and null/absent handling
- idempotency and retries
- rate limiting
- conditional requests/ETag (wire format, not just "concurrent edits")
- long-running/async operations
- filtering, sorting and partial responses
- compatibility rules and deprecation (separate from "versioning")
- API identity/audience metadata
- status-code catalogue
- enum extensibility
- request correlation id

### Cited Findings
- **JSON/query-parameter case:** Zalando #118/#130 (snake_case) vs Azure (camelCase). [Zalando](https://opensource.zalando.com/restful-api-guidelines/); [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Null vs absent, and required fields only in v1:** Azure. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Idempotency:** Zalando #229/#230/#231, Azure repeatable requests, Stripe `Idempotency-Key`. [Zalando](https://opensource.zalando.com/restful-api-guidelines/); [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md); [Stripe](https://docs.stripe.com/api/idempotent_requests)
- **Rate limiting:**
  - Zalando #153: "MUST use code 429 with headers". `Retry-After` is in seconds, and `X-RateLimit-Limit/Remaining/Reset` (Reset is relative seconds) are returned on every response. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
  - Stripe recommends exponential backoff on 429. [Stripe Errors](https://docs.stripe.com/api/errors)
- **Long-running operations (Azure):** [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
  - Use an LRO when p99 latency exceeds 1 second.
  - Return `202` plus an `operation-location` status monitor, with `retry-after` while running.
  - Statuses: NotStarted, Running, Succeeded, Failed, Canceled. Keep the monitor for at least 24h.
  - PATCH must never be an LRO.
- **Long-running operations (Google):** Partial failures should go through LROs. [AIP-193](https://google.aip.dev/193)
- **Filtering, sorting, partial responses:**
  - Zalando: #137 conventional query parameters, #236/#237 query languages, #226 document implicit filtering, #157 "SHOULD support partial responses via filtering". [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
  - Azure: `filter`/`orderby`/`select`/`expand` without a `$` prefix, an error on unsupported parameters, and the same filter and order on every page. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Compatibility as its own decision:**
  - Zalando #106/#107 (prefer compatible extensions). [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
  - Azure: "DO NOT introduce any breaking changes", and unknown headers must not fail requests. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
  - Stripe: clients should ignore unknown fields and event types. [Stripe API versions](https://docs.stripe.com/api-versions)
- **API metadata (Zalando):** #215 "MUST provide API identifiers", #219 "MUST provide API audience", #218 "MUST contain API meta information". [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Events as part of the interface (Zalando):** #194, #197 register event types, #209 backward-compatible events, #246 semver event schemas, #214 "MUST be robust against duplicates", #212 idempotent out-of-order processing. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **Correlation id:** PayPal `debug_id`; Stripe `request_log_url`. [PayPal](https://developer.paypal.com/api/rest/responses/); [Stripe Errors](https://docs.stripe.com/api/errors)
- **Localized messages:** Google `LocalizedMessage` (BCP 47 locale). [AIP-193](https://google.aip.dev/193)

### Inferences
- **"Who is calling":** This is close to Zalando's "API audience" (#219). The guides treat it as metadata on the spec, not only as a design input.
- **"Shared values":** This could absorb field case, null handling, enums, durations-with-units, and money/time formats. Versioning is better split into versioning *mechanism* versus *compatibility rules and deprecation*.
- **"Workload":** This maps onto Azure's measurable LRO trigger (p99 > 1s). It is a good example of a decision that can carry a concrete threshold.
- **Coverage of "conditional: events":** It matches Zalando's event rules well. Duplicate-robust consumers and schema versioning are the parts to name explicitly.
- **Low-cost additions for an internal modular monolith:**
  - field case
  - null/absent
  - idempotency for money-moving POSTs
  - a status-code table
  - filtering/sorting parameter names
  - correlation id
  - compatibility rules (since web is the only client, "breaking" can be defined against the web app)
- **Probably YAGNI for one first-party web client:** rate limiting, media-type versioning, and LRO status monitors, unless external integrations call the API.

### Gaps
- I did not check whether any guide treats "audit", "tenants" or "personal data" as an API-convention topic. None of the pages I read surfaced such rules, apart from Stripe's "no PII in idempotency keys" note.

## Spec-first vs code-first OpenAPI, and spec linting as enforcement

### Takeaway
Zalando and adidas are explicitly API-first: Zalando makes the spec a MUST and enforces its guide with its linter Zally, and adidas ships a Spectral ruleset. Spectral (style rules) on top of structural validation (spectral:oas or Redocly) is the common CI pattern. The style ruleset applies to the spec file whichever way it was produced, so linting is the enforcement point for "API spec" decisions in either workflow.

### Cited Findings
- **Zalando:** #100 "MUST follow API first principle", #101 "MUST provide API Specifications using OpenAPI", #192 "MUST publish OpenAPI specification", #102 SHOULD provide a user manual. The guide points to the Zally API linter for checking conformance. [Zalando](https://opensource.zalando.com/restful-api-guidelines/)
- **adidas:** [adidas API Guidelines](https://adidas.gitbook.io/api-guidelines)
  - The guidelines aim at "API First adoption" and use RFC 2119 keywords.
  - They ship `adidas-spectral.yaml`, run with `spectral lint <spec> --ruleset adidas-spectral.yaml`.
  - Last reviewed February 2025.
- **Azure:** Changes are reviewed by the API Stewardship Board, a human governance gate. [Azure](https://raw.githubusercontent.com/microsoft/api-guidelines/vNext/azure/Guidelines.md)
- **Spectral:** [Stoplight, automated API design checks in CI](https://blog.stoplight.io/style-guides-rulebook-series-automated-api-design-checks-in-ci); [Lorna Jane, custom Spectral rules](https://lornajane.net/posts/2020/custom-openapi-style-rules-with-spectral); [Apidog, Spectral linting](https://apidog.com/blog/spectral-openapi-linting/)
  - A generic JSON/YAML linter with built-in OAS 2/3.0/3.1 and AsyncAPI rulesets. It runs in GitHub/GitLab/CircleCI/Bitbucket/Azure DevOps and emits JUnit output.
  - `spectral:oas` answers "is this legal OpenAPI?", and custom rules answer "does it follow our style guide?".
  - Warnings pass CI unless `--fail-severity=warn` is set.
- **Redocly and Vacuum:** Redocly CLI combines lint, bundle and docs, and its tooling also accepts Spectral rulesets. Vacuum is a faster Go linter. These are secondary comparisons. [Apidog, OpenAPI linter 2026](https://apidog.com/blog/openapi-linter/)

### Inferences
- **Our repo:** It already runs `redocly lint` in CI (per the project memory). The cheapest enforcement path is to add custom rules for the conventions we decide, such as field case, an error response referencing a shared problem schema, paginated list shape, and `operationId` naming. Those rules would go in the existing Redocly config, or in a Spectral ruleset Redocly can load, rather than a new tool.
- **MADR Confirmation section:** Each API-convention ADR's Confirmation section can name the exact lint rule id. That is the "decision → automated check" link the fitness-function material describes.
- **Code-first drift:** Code-first is less of a problem when a contract test checks handlers against the bundled spec. Without that test, the spec only describes intent.

### Gaps
- I found no primary source comparing spec-first and code-first OpenAPI workflows. The search returned nothing authoritative, so any recommendation here is inference.
- **Zally:** I did not verify its maintenance status in 2026. Search returned no results.
- **Redocly:** I did not verify the custom-rule syntax ("configurable rules" / assertions) or how it loads Spectral rulesets against Redocly's own docs.
