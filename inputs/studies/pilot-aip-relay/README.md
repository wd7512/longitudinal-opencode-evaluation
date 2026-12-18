# pilot-aip-relay

Pilot of the route for a local DeepSeek V4.1 Flash 1214 arm: block 01-02 (log-summary-date-ranges, with
HRR's say-hello canary) of `deepseek-1214-oc-2.4.3`, with only the model card changed. Harbor, images,
OpenCode 2.4.3, HRR v0.1.10, pins and limits are those of that study; the model is vLLM 0.33 on
Isambard-AI GH200 (1M context), reached from the milan node through `tools/relay`.

Not scored and not part of any comparison. `key-file.txt` names an empty key file, so no Go key is loaded.
Run with `LOE_STUDY=pilot-aip-relay sbatch --mem=49152 slurm/run-study-relay.sbatch`.

Ran 2026-12-18 as job 97057 (vLLM serve job 9582067) from a local branch of the Isambard 3 clone,
commit e4df6f7, with these files; both trials passed. Results: docs/how-to/how-to-run-with-the-model-on-isambard-ai.md.
