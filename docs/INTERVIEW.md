# 50 interview questions

## 1. What is an agent?
A workflow that selects actions based on input and state.

## 2. Why LangGraph?
Explicit nodes, conditional edges and checkpointed execution.

## 3. What is state?
Typed data passed between nodes.

## 4. What is a node?
A function returning state updates.

## 5. What is an edge?
A transition between nodes.

## 6. What is conditional routing?
Selecting the next node from state.

## 7. What is START?
Graph entry marker.

## 8. What is END?
Graph termination marker.

## 9. What is a checkpoint?
Saved graph state for a thread.

## 10. What is a thread ID?
Identifier for checkpoint isolation.

## 11. What is interrupt?
Pause execution for external input.

## 12. How resume?
Command(resume=decision) with same thread.

## 13. Why strict approval?
Only literal True authorizes execution.

## 14. What is a side effect?
A change outside the response, such as ledger debit.

## 15. How test rejection?
Assert no ledger record and unchanged balance.

## 16. What is idempotency?
Same key and payload do not debit twice.

## 17. What is conflict?
Same key with different payload.

## 18. Why synthetic data?
Avoid exposing customer or client information.

## 19. What is RAG?
Retrieve evidence before generating an answer.

## 20. How retrieve here?
Keyword matching against local policies.

## 21. What is grounding?
Answer supported by cited evidence.

## 22. How measure here?
Exact policy text and citation match.

## 23. What is hallucination?
Unsupported generated claim.

## 24. Why exact match limited?
Valid paraphrases may fail.

## 25. What is golden data?
Inputs with independently specified expected outcomes.

## 26. Why parameterize?
Execute many cases using shared assertions.

## 27. What is intent accuracy?
Correct intents divided by evaluated examples.

## 28. What is tool accuracy?
Correct tool choices divided by evaluated examples.

## 29. How inspect trajectory?
Assert recorded node sequence.

## 30. How validate arguments?
Check amount and beneficiary before execution.

## 31. Why Pydantic?
Enforce structured response types.

## 32. Why forbid extra fields?
Reject unexpected response properties.

## 33. What is prompt injection?
Input attempting to override intended behavior.

## 34. How test it here?
Known adversarial phrases must route to denial.

## 35. Why not sufficient?
Keyword rules do not generalize to arbitrary attacks.

## 36. What is authorization?
Checking permission to perform an action.

## 37. Is demo identity authenticated?
No; caller identity is synthetic.

## 38. How improve authorization?
Use verified identity and server-side access policy.

## 39. How test isolation?
Use distinct thread IDs and inspect pending state.

## 40. Why mock model?
Reproducible offline regression.

## 41. What does mock not prove?
Real model reasoning or adversarial robustness.

## 42. How evaluate real models?
Separate repeated runs with labeled datasets and thresholds.

## 43. What is pytest coverage?
Executed code measured by coverage instrumentation.

## 44. What is JUnit XML?
Machine-readable test outcomes.

## 45. What is Allure?
Test reporting with raw results and optional HTML generation.

## 46. Why CI?
Repeat validation on code changes.

## 47. How test insufficient funds?
Approve a transfer exceeding balance and assert no debit.

## 48. How improve persistence?
Transactional database and durable checkpoint store.

## 49. How test retries?
Inject transient failures and verify bounded retry and no duplicate effects; not implemented here.

## 50. How explain project honestly?
A deterministic LangGraph banking test demonstration, not a deployed bank or real LLM benchmark.
