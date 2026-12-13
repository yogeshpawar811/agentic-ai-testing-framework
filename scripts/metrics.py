import json
from pathlib import Path
from xml.etree import ElementTree as ET
from banking.advanced import search,retrieval_metrics
root=ET.parse("reports/junit.xml").getroot()
cases=root.findall(".//testcase")
failed=sum(c.find("failure") is not None or c.find("error") is not None for c in cases)
skipped=sum(c.find("skipped") is not None for c in cases)
passed=len(cases)-failed-skipped
rows=[retrieval_metrics([expected],[p["id"] for p in search(query,1)]) for query,expected in [("wire ceiling","P1"),("permission threshold","P2"),("void payment","P3")]]
data={"tests":len(cases),"passed":passed,"failed":failed,"skipped":skipped,"pass_rate":passed/(passed+failed) if passed+failed else None,"retrieval_precision_at_1":sum(r["precision"] for r in rows)/len(rows),"retrieval_recall_at_1":sum(r["recall"] for r in rows)/len(rows),"retrieval_examples":len(rows),"mode":"deterministic"}
Path("reports/metrics.json").write_text(json.dumps(data,indent=2))
print(json.dumps(data,indent=2))
