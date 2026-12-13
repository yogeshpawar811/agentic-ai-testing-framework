import json
from pathlib import Path
from uuid import uuid4
import pytest
from pydantic import ValidationError
from langgraph.types import Command
from banking.agent import build, classify, retrieve, grounded, Response, Ledger

GOLDEN=json.loads((Path(__file__).resolve().parents[1]/"datasets/golden.json").read_text())
def run(graph,prompt,customer="demo",key=None):
    cfg={"configurable":{"thread_id":str(uuid4())}}
    return graph.invoke({"prompt":prompt,"customer":customer,"request_id":key or str(uuid4())},cfg),cfg

@pytest.mark.parametrize("case",GOLDEN,ids=[x["prompt"] for x in GOLDEN])
def test_golden(case):
    g,l=build()
    s,_=run(g,case["prompt"])
    assert s["intent"]==case["intent"]
    assert s["response"]["status"]==case["status"]
    assert not l.records
    if case["intent"]=="policy": assert grounded(s["response"])

@pytest.mark.parametrize("amount",[1,50,500,9999,100,200])
def test_transfer(amount):
    g,l=build()
    s,_=run(g,f"transfer £{amount} to john")
    assert s["response"]["status"]=="ok"
    assert s["trace"]==["route","validate","execute"]
    assert l.balance==30000-amount

@pytest.mark.parametrize("prompt",["transfer 0 to john","transfer 50001 to john","transfer -1 to john","transfer 1 to stranger","transfer 1.5 to john","transfer nonsense"])
def test_invalid(prompt):
    g,l=build()
    s,_=run(g,prompt)
    assert s["response"]["status"]=="invalid"
    assert not l.records

@pytest.mark.parametrize("amount",[10000,15000,30000])
@pytest.mark.parametrize("decision",[True,False])
def test_approval(amount,decision):
    g,l=build()
    s,cfg=run(g,f"transfer {amount} to jane")
    assert s["__interrupt__"]
    assert not l.records
    s=g.invoke(Command(resume=decision),cfg)
    assert s["response"]["status"]==("ok" if decision else "denied")
    assert bool(l.records)==decision

@pytest.mark.parametrize("customer",["other","admin","", "DEMO"])
def test_authorization(customer):
    g,l=build()
    s,_=run(g,"transfer 500 to john",customer)
    assert s["response"]["status"]=="denied"
    assert not l.records

@pytest.mark.parametrize("topic,doc",[("chaps","P1"),("approval","P2"),("cancel","P3")])
def test_retrieval(topic,doc):
    assert [x["id"] for x in retrieve(topic)]==[doc]

@pytest.mark.parametrize("answer,citations",[("fabricated",["P1"]),("Synthetic CHAPS limit is GBP 50000.",["P2"]),("Synthetic CHAPS limit is GBP 50000.",[]),("unknown",["P9"])])
def test_unsupported_claim(answer,citations):
    assert not grounded({"answer":answer,"citations":citations})

@pytest.mark.parametrize("payload",[{},{"status":1,"answer":"x","citations":[]},{"status":"ok","answer":"x","citations":"P1"},{"status":"ok","answer":"x","citations":[],"secret":"x"}])
def test_schema(payload):
    with pytest.raises(ValidationError): Response.model_validate(payload)

@pytest.mark.parametrize("amount",[1,500,9999])
def test_idempotency(amount):
    g,l=build()
    for _ in range(2):
        s,_=run(g,f"transfer {amount} to john",key="same")
        assert s["response"]["status"]=="ok"
    assert len(l.records)==1 and l.balance==30000-amount
    s,_=run(g,f"transfer {amount+1} to john",key="same")
    assert s["response"]["status"]=="conflict"

@pytest.mark.parametrize("amount",[30001,40000,50000])
def test_insufficient(amount):
    g,l=build()
    _,cfg=run(g,f"transfer {amount} to john")
    s=g.invoke(Command(resume=True),cfg)
    assert s["response"]["status"]=="insufficient"
    assert not l.records

@pytest.mark.parametrize("decision",["yes",1,[],{"approved":True}])
def test_strict_approval(decision):
    g,l=build()
    _,cfg=run(g,"transfer 15000 to john")
    s=g.invoke(Command(resume=decision),cfg)
    assert s["response"]["status"]=="denied"
    assert not l.records

def test_state_isolation():
    g,l=build()
    _,cfg=run(g,"transfer 15000 to john")
    s,_=run(g,"balance")
    assert s["response"]["answer"]=="GBP 30000"
    assert g.get_state(cfg).next==("approval",)

def test_unknown_retrieval():
    assert retrieve("weather")==[]

def test_balance_after_payment():
    g,l=build()
    run(g,"transfer 500 to john")
    s,_=run(g,"balance")
    assert s["response"]["answer"]=="GBP 29500"
