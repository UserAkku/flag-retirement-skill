# Feasibility of a controlled live happy-path test

This is a read-only investigation of the already-running disposable local Flagsmith instance on 28 November 2026. It does not demonstrate a successful skill-driven cleanup or establish production safety. No flag, user, application, PR, deployment or archive was modified during this investigation.

## Version and evidence boundary

The local container reported image ID `sha256:48905c664152d8ae2c843ec9cee72ff197e7caff6e91b959bb851a235915ea35` and `/app/CI_COMMIT_SHA` value `5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6`. The administrative test account authenticated as a superuser. A database check found one target feature named `new_checkout` in its project and one environment in that project. These facts describe this test instance at inspection time; they do not prove that a production account has complete visibility, that external clients or queued operations cannot exist, or that another build implements the same semantics.

## Dependency endpoints

Authenticated reads of both the local `dependencies/` and `dependents/` endpoints for the selected flag returned HTTP 200 and an object with exactly `results: []`. Source inspection of the running image shows the views call `list_flag_dependencies` and `list_flag_dependents` directly through an APIView. Those functions return a `results` list, not a paginated response, and the shared helper uses live overrides. See the image's source revision in [dependency views](https://github.com/Flagsmith/flagsmith/blob/5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6/api/features/dependencies/views.py) and [dependency services](https://github.com/Flagsmith/flagsmith/blob/5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6/api/features/dependencies/services.py).

This supports a **version-specific, current live-edge observation** rather than assuming missing pagination always means a partial response. A future adapter could accept this exact response for an explicitly verified image/source contract, with regression tests including known non-empty inbound and outbound edges. Neither direction establishes scheduled or draft dependencies, access granted to other operators, or correctness of an unknown hosted deployment. This investigation did not create known positive edges; positive endpoint behavior remains unverified against this instance. The existing portable collector correctly keeps its broader coverage unknown.

## Scheduling, identity and scope

Using privileged, read-only Django ORM aggregate queries scoped to the selected feature and its project environments at the time of inspection, we observed:

| Observation | Count |
| --- | ---: |
| Identity feature-state rows | 0 |
| Segment feature-state rows | 0 |
| Future feature-state rows | 0 |
| Future environment feature-version rows | 0 |
| Unpublished version change-set rows | 0 |
| Change requests in the project | 0 |

The queries use database access unavailable to a normal CLI-only workflow, represent separate point-in-time reads, and were not an atomic snapshot with subsequent edits. They do not prove the absence of queued jobs, external automation, eventual-consistency delays, untracked consumers or future changes. The count of identity or segment rows describes only these database models; it is not a universal SDK-evaluation proof.

Source inspection also showed that the environment feature-state view uses `get_environment_flags_queryset`, whose documented purpose is to return latest live feature states; the view therefore cannot be assumed to expose all future states. See the same source revision in [feature-state views](https://github.com/Flagsmith/flagsmith/blob/5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6/api/features/views.py) and [versioning service](https://github.com/Flagsmith/flagsmith/blob/5369ece3ff3aefbd021d2496f82a7ce0e9cd04d6/api/features/versioning/versioning_service.py).

## Smallest feasible next step

A credible **test-only** positive-path exercise could use a newly controlled disposable deployment and repository, the exact checked image and superuser permissions, the scoped CLI/API observations, and separately identified database evidence for the features and environment above. The operator must explicitly declare the flag's test purpose, intended behavior and consumer inventory; these declarations must not be described as independent discovery. Inspect the complete scoped repository, present the exact plan, recheck its evidence just before editing, then run tests and produce a PR-ready diff. Record the lack of atomicity and all unverified consumers or queued work. The demo must stop if its own declared scope or any required condition cannot be established.

Such a run would show a real-Flagsmith, version-specific **code cleanup** under controlled assumptions. It would not prove a portable CLI-only implementation, real customer coverage, a real PR, or archival after deployment. Those require their own separately verified evidence and an explicit approval for archival. No such positive-path run is claimed by this document.
