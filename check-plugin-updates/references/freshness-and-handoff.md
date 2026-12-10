# Review freshness and handoff

In a supplied local findings directory, resolve `Latest.md`, its linked `review-manifest.json` and `checklist.json`, and the `Plugin Checklist/Current.md` pointer. The manifest and checklist must have the same review ID. A project must have a unique checklist row with an existing `report_path`. A checklist may list optional `aliases` for each project.

Calculate age from the timezone-aware manifest `checked_at` to current UTC. If the findings are older than 24 hours, show the review ID, observation time, endpoint, and age. Confirm whether to use that review or gather current evidence before relying on its conclusions. Independent source collection and baseline inventory can continue. Treat missing or future timestamps and conflicting pointers as unresolved evidence.

Read the selected report and decisive evidence before using the conclusions. Record the review version in the handoff, distinguish source from build and runtime verification, and preserve existing historical findings.
