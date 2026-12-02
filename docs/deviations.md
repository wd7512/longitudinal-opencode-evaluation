# Deviations

Every place the study runs a task or a harness differently from how it is published, with the
reason and what it may change. Add a row before any run that uses the deviation.

| # | Date | What | Affects | Why | Possible effect |
| --- | --- | --- | --- | --- | --- |
| 1 | 2026-12-02 | Tasks that allow the internet run on the host's network, not an isolated bridge network. | Every task that declares no network restriction (all Terminal-Bench tasks in the panel). | Isambard's rootless Docker has no iptables NAT or nftables, so there is no bridge network (probe job 91271). | Besides the internet, the agent can reach services on the node, including ones bound to 127.0.0.1 (the model proxy, other jobs' services). Same for every version, so comparisons stay fair. Trajectories are kept and can be checked for such access. |

Tasks that declare `no-network` are not run until HRR enforces it on this host (proxy-only networking); they are not run with the restriction lifted.
