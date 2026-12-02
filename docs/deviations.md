# Deviations

Every place the study runs a task or a harness differently from how it is published, with the
reason and what it may change. Add a row before any run that uses the deviation.

| # | Date | What | Affects | Why | Possible effect |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-02 | Tasks run with `tasks.network: public`: the task's declared network restriction (`no-network`, or a verifier allowlist) is not enforced, for the agent or the verifier. | The 9 DeepSWE tasks (agent and verifier declare `no-network`); the 30 Harbor Index tasks (verifier environments declare a restriction). Terminal-Bench tasks declare none, so they are unaffected. | Isambard's rootless Docker has no bridge network, so containers share the host network and Harbor's egress sidecar cannot start. Without this, the tasks cannot run on the study host at all (machine checks 91233 and 91235). | The agent could reach the internet, for example to look up an upstream fix. It affects every version equally, so version comparisons stay fair, but absolute pass rates may be higher than published. Agent trajectories are kept and can be checked for outside lookups. |
