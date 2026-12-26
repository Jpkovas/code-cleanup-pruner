# Safe Removal Checklist

Use this checklist before finalizing duplicate/dead-code cleanup.

## Scope Control

1. Confirm each change removes one clear thing: duplicate logic, dead branch, or unused symbol/file.
2. Keep behavioral changes out of cleanup commits unless explicitly requested.
3. Preserve public APIs unless change request explicitly includes breaking changes.

## Evidence for Removal

1. Show at least one concrete signal for each removal:
   - no references/imports
   - static analysis warning
   - duplicate block match
   - unreachable condition proof
2. Record file paths and rationale for significant removals.

## Validation Gate

Select checks for affected behavior and consumers. Use tests, lint, build/typecheck, and domain smoke checks where they verify the change; broaden for shared contracts, packaging, or observed failures. Complete required project gates. For prose-only cleanup, verify content and references without requiring application builds.

State exactly which relevant checks ran, which could not run, and why.

## Regression Guard

1. Re-check exports/public entrypoints after removals.
2. Watch for runtime-only references (dynamic imports, reflection, framework conventions).
3. If runtime reachability is uncertain, investigate callers and dynamic references before removal. Leave the candidate unchanged and report the unresolved evidence if it cannot be established; do not add a speculative deprecation path.
