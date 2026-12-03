"""Structured Responses API transport for the live presentation planner."""

import json
import sys
import time
import urllib.request


def respond(key, stage, model, context, instructions, schema, effort, max_output_tokens, timeout, logprobs=False):
    """Make one strict structured Responses call and return (parsed JSON, output logprobs)."""
    if not key:
        raise RuntimeError("OpenAI API key is unavailable")
    body = {"model": model, "store": False, "reasoning": {"effort": effort},
            "max_output_tokens": max_output_tokens,
            # The shared context comes first so the router and planner calls share a cacheable prefix.
            "input": [{"role": "user", "content": context}, {"role": "developer", "content": instructions}],
            "text": {"format": {"type": "json_schema", "name": stage, "strict": True, "schema": schema}}}
    if logprobs:
        body.update(include=["message.output_text.logprobs"], top_logprobs=5)
    request = urllib.request.Request("https://api.openai.com/v1/responses", data=json.dumps(body).encode(),
                                     headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.load(response)
    except Exception as exc:
        raise RuntimeError(f"{stage} call failed") from exc
    usage = result.get("usage") or {}
    metrics = {
        "stage": stage,
        "model": model,
        "seconds": round(time.monotonic() - started, 2),
        "input_tokens": usage.get("input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "cached_tokens": (usage.get("input_tokens_details") or {}).get("cached_tokens"),
    }
    print("presentation_stage " + json.dumps(metrics), file=sys.stderr, flush=True)
    if result.get("status") != "completed":
        raise ValueError(f"{stage} call did not complete")
    outputs = [content for item in result.get("output", []) for content in item.get("content", [])
               if content.get("type") == "output_text"]
    if len(outputs) != 1:
        raise ValueError(f"{stage} call returned no unique output")
    return json.loads(outputs[0]["text"]), outputs[0].get("logprobs") or []
