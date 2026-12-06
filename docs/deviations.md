# Deviations

Every place the study runs a task or a harness differently from how it is published, with the
reason and what it may change. Add a row before any run that uses the deviation.

| # | Date | What | Affects | Why | Possible effect |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-02 | Tasks that allow the internet run on the host's network, not an isolated bridge network. | Every task that declares no network restriction (all Terminal-Bench tasks in the panel). | Isambard's rootless Docker has no iptables NAT or nftables, so there is no bridge network (probe job 91271). | Besides the internet, the agent can reach services on the node, including ones bound to 127.0.0.1 (the model proxy, other jobs' services). Same for every version, so comparisons stay fair. Trajectories are kept and can be checked for such access. |
| 2 | 2026-12-03 (recorded 2026-12-06) | Tasks that allowed the internet are run offline (`no-network`, model proxy only), with package sources baked into the image; instructions change only from "install X" to "install X from <local place>". | Every wave-1 task (tasks commit `824800a`; Django at `a3cbf21`). | Agents looked answers up online (fix-ocaml-gc, count-dataset-tokens). See `inputs/studies/wave-1/attempts.md`. | Removes web lookup and live package installs for every version alike. Versions that relied on the internet (searching, installing other packages) may score lower than on the published task. Deviation 1 no longer applies to wave 1. |

HRR enforces `no-network` on this host through a proxy-only relay (probe job `probe-relay`; resume of such runs fixed in HRR 0.1.10).
