# Disposable Flagsmith Cloud evaluation

29 November 2026. Fresh live observations using Flagsmith Cloud, official CLI
v2.0.0 and the pinned `@flagsmith/flagsmith` 12.5.0 SDK. This is a live integration
and blocked/planning demonstration, not a completed retirement lifecycle.

## Boundary

A new free account and disposable organisation/project were created with the
owner's account-creation permission. Only test flags and a synthetic identity
were used. The dashboard displayed version 2.295.2. It automatically created
Development and Production environments. This is hosted SaaS, not the earlier
pinned Docker image or a closed-network test. No paid trial, payment information,
production data or external communications were used. The free plan refused a
second project; no upgrade was attempted.

The CLI archive was checked against the release's published SHA-256 checksum
list before use. A temporary organisation management credential is kept outside
Git and expires on 30 November at 00:00 UTC. Credentials, SDK keys, raw identity
responses and activation links are omitted from this report.

## Real observations

| Check | Observed result | Limit |
| --- | --- | --- |
| CLI project/environment reads | Selected project and two environments read successfully | Not proof of every external consumer |
| Onboarding `new_checkout` | Multivariate, disabled, non-null control value and one variant | Unsupported for automatic boolean cleanup |
| `targeted_pricing` | Default on; one synthetic identity override was created off; fresh collector reports count 1 | Known targeting blocker, not a complete inventory |
| `payments_enabled` | Boolean on; declared operational kill switch | Preserve both operational branches |
| `checkout_release_demo` | Separate standard feature, null default value, enabled | Candidate shape only, not approved or verified eligible |
| Real SDK integration | 1/1 passed, no skip, reading all three application demo flags | One environment/default evaluation, not every identity |
| Change requests | Both environment lists returned count 0, empty results and null next | Does not prove every scheduling/queue mechanism absent |
| Versions for candidate-shaped feature | One published/live version per environment | Separate point-in-time reads, not an atomic lock |
| Experiments | Both lists returned count 0, empty results and null next | Scoped to returned permissions/time |
| Live dependencies and dependents | Each returned an empty `results` list | No pagination metadata; portable collector keeps completeness unknown |
| Scheduling dashboard | Shows a paid-plan trial prompt | No trial started; missing visibility remains unknown |

The first collector invocation could not find the newly downloaded CLI because
its executable path was not configured. The invocation failed closed. After
setting the explicit executable path, the collector returned partial live data.
This setup failure was not reported as a successful integration.

## Product changes prompted by the live check

The collector now retains explicit multivariate and non-null-value warnings,
including when a later environment read fails. It never prints the remote values.
Regression tests cover variants, false/zero values, failed later reads and the
fact that a standard type does not certify completeness.

## Actual skill outcome

Read the actual skill and evidence requirements. The identity override is a
hard blocker. The onboarding flag is multivariate, so it is also blocked. The
separate boolean's purpose and sole intended fixture consumer are test-operator
declarations, not independently discovered coverage. Pending/scheduled state,
complete dependency coverage, SDK side effects and an exact approved plan are
not established sufficiently for automatic editing. Therefore the real workflow
stops at a read-only handoff. No cleanup source edit, actual PR, merge, deployment,
archive or deletion was performed. Broad permission to finish a demo does not
make unknown evidence complete or manufacture the later exact archive decision.

This live check strengthens the working blocked-case demonstration. It does not
replace a separately invoked autonomous coding-agent positive run, repeated token
measurement or a verified post-deployment archive. Earlier synthetic positives
remain synthetic and earlier reviewer-applied cleanup remains historical.

## Reproduce without credentials

Follow the repository's normal setup and configure a disposable host/project
with the official CLI privately. Use a known identity override for the unsafe
case, then run `python3 scripts/collect_flagsmith.py targeted_pricing --extended`.
The expected nonzero override warning is a positive blocker. Never turn failed
reads or missing scheduling access into zero counts. For the real SDK test use
`npm run test:live` with that test environment's SDK key and endpoint, outside
source control. Existing local-only CLI smoke tests remain skipped on Cloud;
their local-host restriction was not removed to manufacture passes.

Sources: [official CLI release](https://github.com/Flagsmith/flagsmith-cli/releases/tag/v2.0.0),
[live API schema](https://api.flagsmith.com/api/v1/swagger.json),
[pricing](https://flagsmith.com/pricing). Account-specific links are deliberately
not published in this public report.


## Follow-up at 10:21 IST: free API completeness checks

The earlier missing-pagination concern can be narrowed for this exact API
contract. The current official OpenAPI schema defines DependencyList as an
object with a required results array and no pagination fields or page parameter.
Fresh official-CLI reads for the candidate feature returned zero dependencies
and zero dependents in each test environment, matching that contract. This is
version-specific live-edge coverage, not a reason to weaken the portable
collector or infer that draft dependencies are absent.

Fresh environment change-request lists and the project change-request list
returned count 0, empty results and null next. The official scheduling guide
states that both direct schedules and scheduled change requests are listed in
the pending change-request area. Thus the scheduling trial prompt alone was
not proof that API coverage was impossible. These current lists provide real
coverage of documented pending changes; unknown external automation, future
concurrent changes and undocumented queues are not disproved.

The temporary credential was matched against owner-visible credential metadata
as an organisation admin key with the expected expiry. No credential value or
prefix is published. The my-permissions endpoints failed for this master-key
identity; they are not reported as passed. Successful scoped reads and admin
credential metadata support the stated read scope, not a universal permission
or future-state guarantee.

Additional fresh reads observed one enabled/null-value boolean default and one
published/live version per test environment, zero candidate identity-override
rows with complete pagination, zero project segments and zero experiments.
The feature remains unarchived. No edit or archive followed these reads.

A new localhost-only application in evaluations/cloud-controlled was prepared
for a reviewer-applied real-Cloud exercise. Three offline checks passed. An
initial direct import selected the CommonJS entry incorrectly and failed before
startup; switching to the package's isomorphic.mjs entry fixed it. Real SDK
startup then succeeded in both environments, and each local HTTP response
returned Fast checkout. Both processes were stopped after this baseline test.
This is a working baseline, not a deployment, cleanup, merge or archive.

Sources: https://api.flagsmith.com/api/v1/swagger.json and
https://docs.flagsmith.com/managing-flags/scheduled-flags . Reads are separate
point-in-time observations and are not an atomic lock. A constructed sole-
consumer sandbox can establish its own test scope, not discover every real
consumer of another flag. The exact Cloud cleanup decision remains required.


## Real reviewer-applied cleanup, PR, merge and local release verification

At 13:45 IST the owner explicitly delegated the disposable sandbox's product
choice. We selected Fast checkout unconditionally, including failure/offline
cases, with Classic fallback and flag-based rollback removed. This decision is
specific to checkout_release_demo, not customer applications or other flags.
The proposed sandbox source at baseline 1fa1950 was compared against current
main 49054a8; only the unrelated README differed. Fresh reads of every scoped
category above were repeated immediately before the edit and matched the plan.
No atomic lock against later Cloud changes is claimed.

The reviewer followed the actual skill and changed only the sandbox application
and related tests. It removed the target evaluation and now-unused SDK startup.
The app no longer imports the SDK, requires an SDK key, or initializes a network
client. Tests require Fast without accessing an SDK and explicitly check the
accepted removal of Classic fallback. This was reviewer-applied, not a separately
invoked autonomous coding-agent run.

A real PR was created, reviewed against the exact two-file diff, and merged:
https://github.com/UserAkku/flag-retirement-skill/pull/1 . The exact merge revision
is 9cfb1b0249c545549a28749acfac2ca2ae4e1bbf. Both push and PR CI passed; the merge
revision's CI also passed:
https://github.com/UserAkku/flag-retirement-skill/actions/runs/46241976639 .
The first immediate PR API response was stale and still said open; a subsequent
fresh read confirmed merged/closed and the fetched merge commit matched.

The exact merge was checked out into a separate clean local release directory.
Sandbox tests passed 3/3; existing demo tests 9/9; Python 42 ran, 40 passed and
2 opt-in live checks skipped. Both declared localhost test consumers were then
started from that release: Development on 127.0.0.1:4281 and Production on
127.0.0.1:4282. Each actual HTTP response returned Fast checkout and the exact
merge SHA. Both loaded the same application SHA-256:
ac275a49b393e554830068403c3134fff27a4165c7101bdb1a503349f68bcd8a.
Both processes were stopped after observation; the old baseline processes were
already stopped. The HTTP harness itself makes no Flagsmith evaluation.

A scoped exact-key search found no checkout_release_demo reference in the
executable sandbox app or its tests. Names in documentation and Git history are
retained as evidence, not running consumers. The generic hasFeature property in
a negative test is a fake trap, not a Flagsmith SDK invocation. This positive
scope is constructed and trusts the local operator; it is not a claim that all
internet clients were discovered. Analytics absence was not used as zero-usage
proof. Direct code inspection, process lifecycle and observed release revision
are the evidence for these declared consumers.

Fresh post-release management reads again found the original unarchived feature
and no configuration drift in the categories above. A separate exact archive
decision has been requested but is not yet granted. No archive or deletion has
occurred. This now demonstrates a real reviewer-applied code cleanup, actual PR
and merge, and bounded local test deployment. It still does not establish a
portable autonomous live-agent workflow or production consumer safety.


## Separate archive completed at 14:50 IST

After the owner delegated the remaining disposable-demo decision, the exact
project-wide archive was selected for checkout_release_demo, feature 308864 in
project 57029. All relevant configuration reads were repeated immediately
before action and matched the prior unarchived snapshot without drift. The
credential was still matched to admin metadata; the my-permissions endpoints
remained unavailable for that master-key identity and were not claimed passed.
The two declared consumers were freshly recreated at the exact merged revision,
returned Fast checkout over HTTP and were stopped. No executable target
references remained in the sandbox app/tests. This is bounded constructed scope,
not discovery of unknown internet consumers or a production rollout.

The official CLI command feature update checkout_release_demo --archive
succeeded. Feature-get CLI output omits the archive property, so verification
used the exact project-feature management API: is_archived was false before and
true after. Readback timestamp: 2026-11-29T09:20:15.591438Z. No permanent deletion
was performed. Archive remains distinct from stopping SDK evaluation and does
not restore removed fallback/rollback behavior.

This closes the reviewer-applied controlled Cloud lifecycle through archive.
It does not establish a separately invoked autonomous live coding-agent run,
general token efficiency, customer production safety or hackathon submission.
