"""Second disjoint evaluation of the cascade, including a repair for invalid expressions."""
import json
import random
import sys
from collections import Counter
from pathlib import Path
from time import monotonic

from corpus import stories
from public_bench import answer, outcome

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from solenoid import language
from solenoid.apple import EquationModel


def evaluate(name,models):
    first=stories(name)
    exclude={q for _,q,_ in first+stories(name,dev=True)}
    available=[r for r in stories(name,all_rows=True) if r[1] not in exclude]
    tasks=random.Random(20261220).sample(available,len(first))
    start=monotonic()
    results={i:answer(q) for i,q,_ in tasks}
    routes={i:"rules" for i,_,_ in tasks}
    stats={}
    for tag,model in models.items():
        pending=[(i,q) for i,q,_ in tasks if results[i] is None]
        count=Counter(calls=len(pending),input=len(model.prefix) if pending else 0,output=0)
        for offset in range(0,len(pending),24):
            batch=pending[offset:offset+24]
            records=model.batch([q for _,q in batch])
            for (i,q),(raw,n,g) in zip(batch,records,strict=True):
                routes[i]=tag
                count["input"]+=n
                count["output"]+=g
                if tag=="equation":
                    results[i]=answer(q,raw)
                else:
                    try:
                        results[i]=language.check({"kind":"question","text":q},{"plan":raw})["value"]
                    except (ValueError,TypeError,ArithmeticError,SyntaxError):
                        pass
        stats[tag]=count
    score={k:Counter() for k in ("rules",*models)}
    predictions=[]
    for i,_,gold in tasks:
        verdict=outcome(results[i],gold)
        score[routes[i]][verdict]+=1
        predictions.append([i,routes[i],results[i],verdict])
    return {"total":len(tasks),"elapsed_seconds":round(monotonic()-start,3),"by_source":score,
            "usage":stats,"predictions":predictions}


if __name__=="__main__":
    start=monotonic()
    models={name:EquationModel(".solenoid/qwen",repair=name=="repair") for name in ("equation","repair")}
    print(json.dumps({"setup_seconds":round(monotonic()-start,3),**{name:evaluate(name,models) for name in ("svamp","gsm8k")}},indent=2))

