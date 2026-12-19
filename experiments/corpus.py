"""Immutable public fixtures, downloaded separately from Solenoid."""
import hashlib
import json
import random
import urllib.request
from pathlib import Path

DIR=Path(".solenoid/datasets")
DEEP="https://huggingface.co/datasets/cesare-montresor/DeepMind-Mathematics-Dataset/resolve/fa9a818bae3e5e5011af6bd7a9b71c4f8c9674ae/interpolate/"
URLS={
"svamp":"https://raw.githubusercontent.com/arkilpatel/SVAMP/78e727689e1c1bebfc4be39c446898e8e10b0518/SVAMP.json",
"gsm8k":"https://raw.githubusercontent.com/openai/grade-school-math/3101c7d5072418e28b9008a6636bde82a006892c/grade_school_math/data/test.jsonl",
}
HASHES={
"svamp.json":"5be77703a6d891ae476d7c082787ad361392aa02453b132516cdd5f4e7934e3e",
"gsm8k.jsonl":"3730d312f6e3440559ace48831e51066acaca737f6eabec99bccb9e4b3c39d14",
"algebra__linear_1d.txt":"38f82c72029378aa0f8980aefbacdbaf3fe207d79aabdbbb76b5c17b4717ca7d",
"algebra__linear_2d.txt":"3e0075465383db0cea778f582255ace6a870a85cd50d53fdaa02bb27d4dcff1b",
"arithmetic__mixed.txt":"22d39bbdc4053be4abf85c0b75074cd808cee1951e91c7d0f604ce76f0b0da7b",
"numbers__div_remainder.txt":"5b71219c90eec74b1cc4104b5424ea88aee3242a0e038574698e8b8958e9e179",
"numbers__gcd.txt":"0698e79c468791384d7d86dfb7c62b9fc15edd400c51893ed756c912f83ba328",
"numbers__is_prime.txt":"1b83945b5815a8468625bcc28bdd8925fb3bc2720230ab4bbcd6708c5868646e",
"numbers__lcm.txt":"4860dbbb2e0636b222ea207e0b890afa56a1e3a32159ef32b96f1f8bb438b17f",
"polynomials__evaluate.txt":"cd4b2019016f247806c205e94d4000122112a9329ee513d7e13758b3c4c24d6c",
}


def fetch(name):
    file=DIR/name
    if not file.exists():
        DIR.mkdir(exist_ok=True,parents=True)
        with urllib.request.urlopen(URLS.get(file.stem,DEEP+name),timeout=60) as response:
            raw=response.read(8_000_000)
        if hashlib.sha256(raw).hexdigest()!=HASHES[name]:
            raise ValueError("download checksum mismatch")
        file.write_bytes(raw)
    raw=file.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=HASHES[name]:
        raise ValueError(f"{name} checksum mismatch")
    return raw.decode()


def stories(corpus,dev=False,all_rows=False):
    if corpus=="svamp":
        data=json.loads(fetch("svamp.json"))
        rows=[(r["Body"]+" "+r["Question"],str(r["Answer"])) for r in data]
        count=160
    else:
        data=[json.loads(line) for line in fetch("gsm8k.jsonl").splitlines()]
        rows=[(r["question"],r["answer"].split("####")[-1].strip().replace(",","")) for r in data]
        count=64
    ids=range(100) if dev else random.Random(20261219).sample(range(100,len(rows)),count)
    if all_rows: ids=range(len(rows))
    return [(i,*rows[i]) for i in ids]

