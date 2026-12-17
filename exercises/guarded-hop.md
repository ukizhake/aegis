# Guarded hop

Turn the control plane on. Export `JANUS_GATEWAY_URL` and `JANUS_API_KEY` for a local gateway that was started with `LLM_ORCHESTRATION_ENABLED=false`.

1. Run `python -m aegis clean` and save the log, including `trace_id` and `disposition`.
2. Run `python -m aegis blocked` and `python -m aegis injection`. Confirm `ran=false` and that each log prints a disposition and a trace id.
3. Diff the unguarded Chapter 1 log against the clean allow. The lookup text can match. The allow log adds the disposition and the gateway trace id.
