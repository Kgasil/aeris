"""Synthetic inference measurements for the selected local Ollama server."""
from dataclasses import dataclass
from time import monotonic

from aeris.companion import chat
from aeris.ready import TEST_PROMPT


@dataclass(frozen=True)
class InferenceSample:
    first_text_seconds: float
    elapsed_seconds: float
    load_seconds: float | None
    tokens_per_second: float | None


def measure_model(model, cancel, *, warmup_only=False, chat_fn=chat, clock=monotonic):
    """Measure consecutive requests without unloading another client's model."""
    samples = []
    for _ in range(1 if warmup_only else 2):
        started = clock()
        first_text = None
        metrics = {}

        def chunk_received(_):
            nonlocal first_text
            if first_text is None:
                first_text = clock() - started

        chat_fn(model, (), TEST_PROMPT, on_chunk=chunk_received, on_metrics=metrics.update,
                cancel=cancel, keep_warm=True)
        elapsed = clock() - started
        if first_text is None:
            raise ValueError('O modelo não produziu texto para medir.')
        load = metrics.get('load_duration')
        count = metrics.get('eval_count')
        duration = metrics.get('eval_duration')
        samples.append(InferenceSample(first_text, elapsed,
                                      load / 1e9 if load is not None else None,
                                      count * 1e9 / duration if count and duration else None))
    return tuple(samples)
