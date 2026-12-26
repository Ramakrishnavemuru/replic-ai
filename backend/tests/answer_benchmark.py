"""Optional local generation pass over the same fixed synthetic questions and retrieved passages."""

import statistics
import time
import re
import httpx

MODEL = "qwen2.5:0.5b"
TARGETS = [
    ["example set"],
    ["27"],
    ["94%", "89%"],
    ["synthetic diagram"],
    ["=example"],
    ["synthetic trial 94", "synthetic trial 89"],
]


def compare(tasks, methods):
    with httpx.Client(
        base_url="http://127.0.0.1:11654/api/", trust_env=False, timeout=90
    ) as client:
        model = next(m for m in client.get("tags").json()["models"] if m["name"] == MODEL)
        options = dict(temperature=0, seed=42, num_predict=80, num_ctx=2048)
        template = "Answer the question briefly. Give all applicable answers. If unknown, say unknown.\\nEvidence\\n{evidence}\\nQuestion\\n{question}".replace(
            "\\n", "\n"
        )

        def ask(q, passages):
            prompt = template.format(question=q, evidence="\n".join(passages))
            return (
                client.post(
                    "generate", json=dict(model=MODEL, prompt=prompt, stream=False, options=options)
                )
                .raise_for_status()
                .json()
            )

        ask("Ready?", [])
        result = {}
        for key, body in {"no_retrieval": {}, **methods}.items():
            if "unavailable" in body:
                continue
            records = []
            for i, (q, _, _) in enumerate(tasks):
                prior = body["runs"][i] if body else {}
                before = time.perf_counter()
                response = ask(q, prior.get("context", []))
                answer = response["response"]

                def match(target):
                    return bool(
                        re.search(r"(?<!\w)" + re.escape(target) + r"(?!\w)", answer.casefold())
                    )

                records.append(
                    dict(
                        question=q,
                        answer=answer,
                        targets=TARGETS[i],
                        target_recall=sum(map(match, TARGETS[i])) / len(TARGETS[i]),
                        tokens=response["prompt_eval_count"] + response["eval_count"],
                        response_ms=prior.get("total_ms", 0)
                        + 1000 * (time.perf_counter() - before),
                    )
                )
            result[key] = dict(
                runs=records,
                averages={
                    k: round(statistics.mean(x[k] for x in records), 4)
                    for k in ("target_recall", "tokens", "response_ms")
                },
            )
        return dict(
            model=MODEL, digest=model["digest"], options=options, prompt=template, methods=result
        )
