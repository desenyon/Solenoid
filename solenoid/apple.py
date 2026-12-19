"""Optional Apple Silicon inference. Imported only by an explicit local model run."""

import json
import sys
from copy import deepcopy
from pathlib import Path

from .prompts import EXPRESSION, PLAN, equation


class EquationModel:
    def __init__(self, path, repair=False):
        self.repair = repair
        import mlx.core as mx
        import mlx_lm as lm
        from mlx_lm.models.cache import make_prompt_cache

        folder = Path(path).resolve(strict=True)
        if not folder.is_dir():
            raise ValueError("expected local MLX model directory")
        self.model, self.tokenizer = lm.load(folder)
        # Derive the fixed prefix only from the template, never from an evaluation item.
        a, b = self.format("alpha"), self.format("beta")
        n = 0
        while n < min(len(a), len(b)) and a[n] == b[n]:
            n += 1
        self.prefix = a[:n]
        if not n or n >= min(len(a), len(b)):
            raise ValueError("unsupported chat template")
        self.cache = make_prompt_cache(self.model)
        self.model(mx.array([self.prefix]), cache=self.cache)
        mx.eval([c.state for c in self.cache])

    def format(self, text):
        return self.tokenizer.apply_chat_template(
            [
                {"role": "system", "content": PLAN if self.repair else EXPRESSION},
                {"role": "user", "content": text},
            ],
            tokenize=True,
            add_generation_prompt=True,
        )

    def batch(self, texts):
        if not texts:
            return []
        import mlx_lm as lm

        n = len(self.prefix)
        rows = [self.format(s) for s in texts]
        if not all(row[:n] == self.prefix and len(row) > n for row in rows):
            raise ValueError("chat template prefix changed")
        tails = [r[n:] for r in rows]
        out = lm.batch_generate(
            self.model,
            self.tokenizer,
            tails,
            prompt_caches=[deepcopy(self.cache) for _ in tails],
            max_tokens=128 if self.repair else 64,
            return_token_ids=True,
        )
        return [
            (text, len(prompt), len(ids))
            for text, prompt, ids in zip(out.texts, tails, out.token_ids, strict=True)
        ]


if __name__ == "__main__":
    params = json.load(sys.stdin)
    model = EquationModel(params["path"], params["repair"])
    raw, p, g = model.batch([params["question"]])[0]
    print(
        json.dumps(
            [
                {"plan": raw} if model.repair else equation(raw),
                {"prompt_tokens": p + len(model.prefix), "completion_tokens": g},
            ]
        )
    )
