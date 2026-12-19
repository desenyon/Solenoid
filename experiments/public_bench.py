"""Public task evaluation. Score after solving, retain failed cases in every denominator."""
import argparse
import json
import re
import sys
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from time import monotonic

from corpus import DIR, HASHES, fetch, stories

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from solenoid import language
from solenoid.prompts import equation


def answer(text,proposal=None):
    t={"kind":"question","text":text}
    try:
        p=language.propose(t) if proposal is None else equation(proposal)
        if p is not None:
            return language.check(t,p)["value"]
    except (TypeError,ValueError,ArithmeticError,SyntaxError,RecursionError):
        pass
    return None


def outcome(predicted,expected):
    if predicted is None:
        return "unknown"
    if expected in ("True","False"):
        same=str(predicted)==expected
    else:
        same=Q(predicted)==Q(expected)
    return "correct" if same else "wrong"


def deepmind(dev):
    results={}
    for name in HASHES:
        if not name.endswith(".txt"):
            continue
        lines=fetch(name).splitlines()
        if len(lines)!=20000:
            raise ValueError("unexpected split length")
        n=Counter()
        start=monotonic()
        misses=[]
        for i in (range(100) if dev else range(100,10000)):
            prediction=answer(lines[2*i])
            result=outcome(prediction,lines[2*i+1])
            n[result]+=1
            if result!="correct" and len(misses)<5:
                misses.append(i)
        results[name]=dict(n,total=n.total(),seconds=round(monotonic()-start,3),sample_miss_indices=misses)
        print(name,results[name],file=sys.stderr,flush=True)
    return results


def direct_value(text):
    numbers=re.findall(r"-?\d+(?:\.\d+)?(?:/\d+)?",text.replace(",",""))
    if numbers:
        try:
            return Q(numbers[-1])
        except (ValueError,ArithmeticError):
            pass
    return None


def word_scores(corpus,dev):
    cases=stories(corpus,dev)
    source=f"{corpus}-{'dev' if dev else 'test'}"
    def outputs(tag):
        path=DIR.parent/(source+"-"+tag+".jsonl")
        rows=[json.loads(line) for line in path.read_text().splitlines()]
        if [r[0] for r in rows]!=[i for i,_,_ in cases]:
            raise ValueError(f"mismatched IDs for {tag}")
        return {i:(text,prompt,completion) for i,text,prompt,completion in rows}
    direct=outputs("direct")
    expr=outputs("equation")
    summaries={k:Counter() for k in ("rules","direct","equation","hybrid")}
    paired=Counter()
    for i,text,expected in cases:
        rule=answer(text)
        proposal=answer(text,expr[i][0])
        predictions={"direct":direct_value(direct[i][0]),"rules":rule,"equation":proposal,
                     "hybrid":rule if rule is not None else proposal}
        scores={k:outcome(v,expected) for k,v in predictions.items()}
        for k,summary in summaries.items():
            summary[scores[k]]+=1
            summary["total"]+=1
            if k=="rules" or (k=="hybrid" and rule is not None):
                continue
            _,prompt,generated=(direct if k=="direct" else expr)[i]
            summary["calls"]+=1
            summary["input"]+=prompt
            summary["output"]+=generated
        paired["direct_"+scores["direct"]+"_hybrid_"+scores["hybrid"]]+=1
    return dict(summaries,paired=paired)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus",choices=["deepmind","svamp","gsm8k"])
    parser.add_argument("--dev",action="store_true")
    args=parser.parse_args()
    result=deepmind(args.dev) if args.corpus=="deepmind" else word_scores(args.corpus,args.dev)
    print(json.dumps(result,indent=2))

