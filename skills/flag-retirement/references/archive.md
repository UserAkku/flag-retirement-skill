# Archive handoff

Archive is a project-wide Flagsmith feature setting, not evidence that every application has stopped evaluating a flag. Flagsmith documents that archived features can still be returned by an endpoint; confirm actual behavior against the target version. [Basic flag management](https://docs.flagsmith.com/managing-flags/core-management)

Before requesting archive approval:

1. Verify that the selected cleanup change was merged and that every declared consumer and deployment has actually received the appropriate code revision. Identify the source and time for each deployment observation. A PR, successful CI run, a user expectation, or a single environment is not proof of all deployments. Unknown scope or verification blocks archive.
2. Reinspect current feature configuration and complete critical-environment coverage, dependencies, overrides, experiments, pending/scheduled changes, remaining known code references and usage evidence. Include the scope and limitations of each scan. Compare the fresh state to the approved cleanup plan. Any material change, missing permission, uninspected consumer or unresolved evaluation blocks archive until investigated. Optional or disabled analytics do not prove no use.
3. Show the exact Flagsmith instance, project, feature, project-wide effect, findings, unknowns and rollback limitations. Obtain explicit approval for archiving that feature at action time. The CLI documents `flagsmith feature update <feature> --archive`; verify exact version-specific syntax and context before issuing it. No permanent deletion.
4. Read the feature back and verify its archive status. If the action errors or its result is uncertain, inspect state before retrying. Report the real outcome. Unarchiving can restore the setting but does not revert a deployed code change; a code revert and rollout are separate operations.
