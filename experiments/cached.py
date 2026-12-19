"""Run the actual rule-first cascade. Only unresolved questions reach MLX."""
import json
import sys
from pathlib import Path
from time import monotonic

from corpus import stories

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from public_bench import answer, outcome

from solenoid.apple import EquationModel


def run(model,name):
    start=monotonic()
    tasks=stories(name)
    answers={i:answer(q) for i,q,_ in tasks}
    pending=[(i,q) for i,q,_ in tasks if answers[i] is None]
    prefix=len(model.prefix)
    fresh,generated=(prefix if pending else 0),0
    with Path(".solenoid",name+"-cached.jsonl").open("w") as f:
        for offset in range(0,len(pending),24):
            batch=pending[offset:offset+24]
            outputs=model.batch([q for _,q in batch])
            for (i,q),(raw,n,g) in zip(batch,outputs,strict=True):
                answers[i]=answer(q,raw)
                fresh+=n
                generated+=g
                print(json.dumps([i,raw,n,g]),file=f,flush=True)
    scores=[outcome(answers[i],gold) for i,_,gold in tasks]
    report={"assigned":len(tasks),"correct":scores.count("correct"),"unknown":scores.count("unknown"),
            "wrong":scores.count("wrong"),"model_calls":len(pending),"prefix":prefix,
            "fresh_prompt_tokens":fresh,"output_tokens":generated,"elapsed_s":round(monotonic()-start,3)}
    return report


if __name__=="__main__":
    start=monotonic()
    model=EquationModel(".solenoid/qwen")
    print(json.dumps({"setup_seconds":round(monotonic()-start,3),**{name:run(model,name) for name in ("svamp","gsm8k")}},indent=2))

