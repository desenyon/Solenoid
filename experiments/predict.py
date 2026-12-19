"""Paired, label-blind generation with the optional local MLX backend."""
import argparse
import json
import sys
import time
from pathlib import Path

from corpus import stories

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import mlx_lm as lm

from solenoid.prompts import DIRECT, EXPRESSION


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--dev",action="store_true")
    parser.add_argument("--model",default=".solenoid/qwen")
    args=parser.parse_args()
    model,tok=lm.load(args.model)
    for corpus in ("svamp","gsm8k"):
        examples=[(i,q) for i,q,_ in stories(corpus,args.dev)]
        for mode,prompt in [("direct",DIRECT),("equation",EXPRESSION)]:
            label=f"{corpus}-{'dev' if args.dev else 'test'}-{mode}"
            start=time.monotonic()
            with Path(".solenoid",label+".jsonl").open("w") as output:
                for offset in range(0,len(examples),24):
                    batch=examples[offset:offset+24]
                    inputs=[tok.apply_chat_template([{"role":"system","content":prompt},{"role":"user","content":q}],
                        tokenize=True,add_generation_prompt=True) for _,q in batch]
                    b=lm.batch_generate(model,tok,inputs,max_tokens=64,return_token_ids=True)
                    for (i,_),seq,text,ids in zip(batch,inputs,b.texts,b.token_ids,strict=True):
                        print(json.dumps([i,text,len(seq),len(ids)]),file=output,flush=True)
            print(label,round(time.monotonic()-start,2),flush=True)


if __name__=="__main__":
    main()

