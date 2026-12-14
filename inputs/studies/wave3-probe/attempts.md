# Attempts: wave3-probe

Step 1: machine check on genoa (`inputs/jobs/machine-check/tasks-824800a-wave3probe-genoa-c4.yaml`, submitted with `LOE_STUDY=wave3-probe`). Step 2: blocks for the tasks that pass, one Muse Ember 1.1 trial each on OpenCode 2.5.1.

| Job | Study commit | Result |
|---|---|---|
| 96322 (check) | a5f06a5 | genoa x3002c0s26b1m0, 2026-12-14 17:57–18:37, overall=0. All 16 wave-3 tasks oracle 1.0 and do-nothing 0.0, none listens on a port; control nginx-request-logging found its port 8080. Copied to `inputs/machine-check/tasks-824800a-wave3probe-genoa-c4.json` (receipt `receipts/check-machine-96322/`). Not recorded in the task repository's pins: a probe check, not a study input for wave 3. 16 blocks generated. |
