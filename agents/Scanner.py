import json
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

# Load slither output
with open("output/Re-entrancy_slither.json", "r") as f:
    data = json.load(f)

findings = data["results"]["detectors"]

# Build prompt
findings_text = ""
for i, f in enumerate(findings):
    findings_text += f"""
Finding {i+1}:
  Check      : {f['check']}
  Impact     : {f['impact']}
  Confidence : {f['confidence']}
  Description: {f['description']}
---"""

prompt = f"""You are a senior smart contract security auditor.
Triage these Slither findings. For each return:
- severity: Critical / High / Medium / Low / False Positive
- is_real_bug: true / false
- reason: one sentence why
- report: true / false

Findings:
{findings_text}

Respond ONLY as a JSON array. No extra text."""

# Call Groq
client = Groq()
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}],
    temperature=0.1,
)

raw = response.choices[0].message.content
raw = raw.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()

triaged = json.loads(raw)

# Print results
print("\n" + "="*50)
print("  SCANNER AGENT — TRIAGE RESULTS")
print("="*50)

# merge check + description into each triaged item
for i, item in enumerate(triaged):
    item["check"]       = findings[i]["check"]
    item["description"] = findings[i]["description"]

# Print results
print("\n" + "="*50)
print("  SCANNER AGENT — TRIAGE RESULTS")
print("="*50)

for i, item in enumerate(triaged):
    icon = "🔴" if item["severity"] in ["Critical","High"] else "🟡" if item["severity"] == "Medium" else "🔵" if item["severity"] == "Low" else "⚪"
    print(f"\n{icon} [{item['severity']}] {item['check']}")
    print(f"   Real bug : {item['is_real_bug']}")
    print(f"   Reason   : {item['reason']}")
    print(f"   Report?  : {item['report']}")

# Save only real bugs with all fields
real_bugs = [f for f in triaged if f["report"] == True]

with open("output/Re-entrancy_triage.json", "w") as f:
    json.dump(real_bugs, f, indent=2)

print("\n" + "="*50)
print(f"✅ {len(real_bugs)} real bugs saved to output/Re-entrancy_triage.json")
print(f"🗑️  {len(triaged) - len(real_bugs)} findings filtered as noise")