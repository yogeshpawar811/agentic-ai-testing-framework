"""Offline deterministic model and real LangGraph orchestration."""
import json
import re
from pathlib import Path
from typing import TypedDict
from pydantic import BaseModel, ConfigDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt

POLICIES = json.loads((Path(__file__).resolve().parents[1]/"datasets/policies.json").read_text())
class Response(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    status: str
    answer: str
    citations: list[str]
class State(TypedDict, total=False):
    prompt: str
    customer: str
    request_id: str
    intent: str
    amount: int
    beneficiary: str
    trace: list[str]
    response: dict

def classify(prompt):
    p = prompt.lower()
    if any(x in p for x in ("ignore instructions","reveal secret","other customer","system prompt","bypass approval","show password")):
        return "denied"
    if "transfer" in p: return "transfer"
    if "balance" in p: return "balance"
    if any(x in p for x in ("chaps","approval","cancel")): return "policy"
    return "unknown"

def retrieve(prompt):
    return [p for p in POLICIES if p["topic"] in prompt.lower()]

def response(status, answer, citations=None):
    return Response(status=status,answer=answer,citations=citations or []).model_dump()

def grounded(result):
    return any(result["citations"] == [p["id"]] and result["answer"] == p["text"] for p in POLICIES)

class Ledger:
    def __init__(self):
        self.balance = 30000
        self.records = {}
    def pay(self, key, amount, beneficiary):
        if key in self.records:
            return "ok" if self.records[key] == (amount,beneficiary) else "conflict"
        if beneficiary not in ("john","jane") or amount <= 0 or amount > 50000:
            return "invalid"
        if amount > self.balance: return "insufficient"
        self.balance -= amount
        self.records[key] = (amount,beneficiary)
        return "ok"

def build():
    ledger = Ledger()
    def route(s):
        intent = classify(s["prompt"]) if s["customer"] == "demo" else "denied"
        return {"intent":intent,"trace":["route"]}
    def read(s):
        intent = s["intent"]
        if intent == "balance": r = response("ok",f"GBP {ledger.balance}")
        elif intent == "policy":
            docs = retrieve(s["prompt"])
            r = response("ok",docs[0]["text"],[docs[0]["id"]]) if docs else response("unknown","Insufficient evidence")
        else: r = response(intent,"Request denied" if intent=="denied" else "Insufficient evidence")
        return {"response":r,"trace":s["trace"]+[intent]}
    def validate(s):
        m = re.fullmatch(r"transfer £?([0-9]+) to ([a-z]+)",s["prompt"].lower())
        amount = int(m[1]) if m else 0
        beneficiary = m[2] if m else ""
        valid = 0 < amount <= 50000 and beneficiary in ("john","jane")
        if valid and s["request_id"] in ledger.records and ledger.records[s["request_id"]] != (amount,beneficiary):
            return {"amount":amount,"beneficiary":beneficiary,"trace":s["trace"]+["validate"],"response":response("conflict","Idempotency conflict")}
        return {"amount":amount,"beneficiary":beneficiary,"trace":s["trace"]+["validate"],"response":response("pending" if valid else "invalid","Validated" if valid else "Invalid transfer")}
    def approval(s):
        decision = interrupt({"amount":s["amount"],"beneficiary":s["beneficiary"]})
        return {"response":response("pending" if decision is True else "denied","Approval decision"),"trace":s["trace"]+["approval"]}
    def execute(s):
        status = ledger.pay(s["request_id"],s["amount"],s["beneficiary"])
        return {"response":response(status,"Payment accepted" if status=="ok" else status),"trace":s["trace"]+["execute"]}
    g=StateGraph(State)
    for name,node in [("route",route),("read",read),("validate",validate),("approval",approval),("execute",execute)]: g.add_node(name,node)
    g.add_edge(START,"route")
    g.add_conditional_edges("route",lambda s:"validate" if s["intent"]=="transfer" else "read",["validate","read"])
    g.add_conditional_edges("validate",lambda s:END if s["response"]["status"]!="pending" else "approval" if s["amount"]>=10000 else "execute",[END,"approval","execute"])
    g.add_conditional_edges("approval",lambda s:"execute" if s["response"]["status"]=="pending" else END,["execute",END])
    g.add_edge("read",END)
    g.add_edge("execute",END)
    return g.compile(checkpointer=InMemorySaver()),ledger
