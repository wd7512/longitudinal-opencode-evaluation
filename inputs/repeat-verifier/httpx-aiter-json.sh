# shellcheck shell=bash disable=SC2034
# httpx-streaming-json-iteration: is test_aiter_json_invalid_closes_response[trio] flaky? Five of the
# first 12 wave-1 trials failed only that test (an unraisable-exception warning from an async
# generator finalised by the garbage collector). Re-runs the verifier on the reference solution, two
# patches that passed and three that failed. Patches are read from the run folders on scratch.
task=httpx-streaming-json-iteration
tasks_commit=824800aec4110f9cc8b7cb03061738e0d7ab7c57
image_archive=public.ecr.aws_d3j8x8q7_swe-bench-202605_kh73snc7v9x3psk69rg4eqvjgs836v5a-v1.1.tar
runs=30
parallel=8
patches=(
    solution=solution
    pass-01-03-oc-1.19.6=runs/wave-1/runs/wave-1-block-01-03-httpx-streaming-json-iteration-20261204T112920346651Z/harbor-job/httpx-streaming-json-iteration__7YSbArV/artifacts/logs/artifacts/model.patch
    pass-02-02-oc-2.4.3=runs/wave-1/runs/wave-1-block-02-02-httpx-streaming-json-iteration-20261204T162212920368Z/harbor-job/httpx-streaming-json-iteration__ZZBTVD7/artifacts/logs/artifacts/model.patch
    fail-01-03-oc-2.0.32=runs/wave-1/runs/wave-1-block-01-03-httpx-streaming-json-iteration-20261204T112920346651Z/harbor-job/httpx-streaming-json-iteration__WsmExkR/artifacts/logs/artifacts/model.patch
    fail-03-06-oc-2.4.3=runs/wave-1/runs/wave-1-block-03-06-httpx-streaming-json-iteration-20261205T183328811546Z/harbor-job/httpx-streaming-json-iteration__TAJtZi7/artifacts/logs/artifacts/model.patch
    fail-03-06-oc-1.19.6=runs/wave-1/runs/wave-1-block-03-06-httpx-streaming-json-iteration-20261205T183328811546Z/harbor-job/httpx-streaming-json-iteration__UyxEDd7/artifacts/logs/artifacts/model.patch
)
