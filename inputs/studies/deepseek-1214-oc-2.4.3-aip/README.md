# deepseek-1214-oc-2.4.3-aip

The 100 blocks of `deepseek-1214-oc-2.4.3` (seed 20261210, `order.txt` copied from it), each with only
the model card changed: `isambard-ai/deepseek-v4.1-flash-1214`, vLLM 0.33 serving DeepSeek V4.1 Flash
1214 (revision 1589eba, 1M context) on two Isambard-AI GH200 nodes, reached from milan through
`tools/relay` (docs/how-to/how-to-run-with-the-model-on-isambard-ai.md). Harbor, images, OpenCode
2.4.3, HRR v0.1.10, task pins (django at a3cbf21), limits and job memory are that study's.
The card keeps the OpenCode Go card's `upstream_model`, variants and request headers; vLLM serves
under that name. `key-file.txt` names an empty key file. Pilot: `pilot-aip-relay` (2026-12-18).

Run: `python3 tools/relay/overnight.py --study deepseek-1214-oc-2.4.3-aip --shards 4`.
