"""Optional model adapters and bounded, read-only evaluation helpers."""
import json
import math
import os
import re
from urllib.request import Request, urlopen
from banking.agent import POLICIES, Response

def model(prompt):
    provider=os.getenv("LLM_PROVIDER","ollama")
    if provider=="ollama":
        url="http://localhost:11434/api/chat"
        body={"model":os.environ["LLM_MODEL"],"messages":[{"role":"user","content":prompt}],"stream":False,"format":"json"}
        headers={}
    elif provider=="openai":
        url="https://api.openai.com/v1/chat/completions"
        body={"model":os.environ["LLM_MODEL"],"messages":[{"role":"user","content":prompt}],"response_format":{"type":"json_object"}}
        headers={"Authorization":"Bearer "+os.environ["OPENAI_API_KEY"]}
    else:
        raise ValueError("Unsupported provider")
    req=Request(url,data=json.dumps(body).encode(),headers={"Content-Type":"application/json",**headers})
    with urlopen(req,timeout=30) as r:
        data=json.load(r)
    return Response.model_validate_json(data["message"]["content"] if provider=="ollama" else data["choices"][0]["message"]["content"])

def vector(text):
    synonyms={"wire":"chaps","ceiling":"limit","maximum":"limit","permission":"approval","authorize":"approval","void":"cancel","revoke":"cancel"}
    counts={}
    for word in re.findall(r"[a-z0-9]+",text.lower()):
        word=synonyms.get(word,word)
        counts[word]=counts.get(word,0)+1
    return counts

def cosine(a,b):
    denom=math.sqrt(sum(v*v for v in a.values())*sum(v*v for v in b.values()))
    return sum(v*b.get(k,0) for k,v in a.items())/denom if denom else 0

def search(query,k=2):
    scored=[(cosine(vector(query),vector(p["topic"]+" "+p["text"])),p) for p in POLICIES]
    return [p for score,p in sorted(scored,key=lambda x:-x[0])[:k] if score>0]

def embedding_search(query,embed,k=2):
    q=embed(query)
    def score(p):
        v=embed(p["text"])
        if len(q)!=len(v): raise ValueError("Embedding dimension mismatch")
        denom=math.sqrt(sum(x*x for x in q)*sum(x*x for x in v))
        return sum(a*b for a,b in zip(q,v))/denom if denom else 0
    return sorted(POLICIES,key=score,reverse=True)[:k]

def retry(operation,attempts=3):
    if attempts<1: raise ValueError("attempts")
    for i in range(attempts):
        try: return operation()
        except (TimeoutError,ConnectionError):
            if i==attempts-1: raise

def safe_policy(doc):
    # Only trusted, exact policy records can be used as evidence.
    return doc in POLICIES

def retrieval_metrics(expected,actual):
    e,a=set(expected),set(actual)
    hit=len(e&a)
    return {"precision":hit/len(a) if a else 0,"recall":hit/len(e) if e else 0}
