#!/usr/bin/env python3
"""Rule-based admission enquiry triage demo. No messages are sent."""
import argparse, csv, json, re
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
KB_PATH = ROOT / "data" / "knowledge_sheet.json"
INPUT_PATH = ROOT / "data" / "sample_enquiries.csv"
LOG_PATH = ROOT / "logs" / "triage_log.jsonl"
THRESHOLD = 0.75

SPAM_TERMS = ("buy followers", "guaranteed traffic", "earn $", "seo backlink",
              "verify your bank", "click this link", "won a prize")
ANGRY_TERMS = ("frustrating", "incorrect information", "disappointed",
               "want a manager", "report you", "nobody is responding")
URGENT_TERMS = ("urgent", "urgently", "today", "tomorrow", "before my exam",
                "admission closes", "asap", "immediately")
FEE_TERMS = ("fee", "fees", "how much", "pay every month", "tuition", "fee structure")
TIME_TERMS = ("time", "timing", "schedule", "hours", "start", "finish", "saturday", "after 4")
LOCATION_TERMS = ("where", "located", "address", "landmark", "campus", "reach your institute")

def contains_any(text, terms):
    return any(term in text for term in terms)

def classify(message):
    t = message.lower().strip()
    if contains_any(t, SPAM_TERMS):
        return {"category":"spam","urgency":"low","spam_flag":True,"confidence":0.99}
    if contains_any(t, ANGRY_TERMS):
        return {"category":"angry","urgency":"high","spam_flag":False,"confidence":0.94}
    urgent = contains_any(t, URGENT_TERMS)
    if contains_any(t, FEE_TERMS):
        category, confidence = "fee", 0.94
    elif contains_any(t, TIME_TERMS):
        category, confidence = "timing", 0.90
    elif contains_any(t, LOCATION_TERMS):
        category, confidence = "location", 0.92
    elif len(t.split()) <= 3 or t in {"hello???","hi","hello","need details"}:
        category, confidence = "vague", 0.82
    else:
        category, confidence = "other", 0.62
    if re.fullmatch(r"[a-z0-9 ]{1,30}", t) and not contains_any(t, ("hello","hi","help","details")):
        if len(t.split()) <= 4 and not any(ch in t for ch in "aeiou"):
            category, confidence = "vague", 0.80
    return {"category":category,"urgency":"high" if urgent else ("low" if category=="vague" and confidence<0.85 else "normal"),
            "spam_flag":False,"confidence":confidence}

def draft_reply(result, kb):
    category = result["category"]
    if result["confidence"] < THRESHOLD:
        return None
    if result["spam_flag"] or category in {"angry","vague","other"}:
        return None
    if category == "fee":
        return (f"Thank you for contacting {kb['academy_name']}. According to our demo knowledge sheet, "
                f"the monthly fee is PKR {kb['monthly_fee']:,} and the admission fee is PKR "
                f"{kb['admission_fee']:,}. These amounts are quoted only from the supplied knowledge sheet. "
                "Please let our team know if you need anything else.")
    if category == "timing":
        return (f"Thank you for your enquiry. According to our demo knowledge sheet, classes run "
                f"{kb['class_timings']}. A staff member can confirm whether a different time is possible.")
    if category == "location":
        return (f"Thank you for contacting {kb['academy_name']}. According to our demo knowledge sheet, "
                f"the location is {kb['location']}. Please verify the address with our team before travelling.")
    return None

def run(input_path=INPUT_PATH, log_path=LOG_PATH):
    kb=json.loads(KB_PATH.read_text(encoding="utf-8"))
    outputs=[]
    with open(input_path,newline="",encoding="utf-8") as f:
        for row in csv.DictReader(f):
            result=classify(row["message"])
            reply=draft_reply(result,kb) if result["confidence"] >= THRESHOLD else None
            if result["confidence"] < THRESHOLD:
                disposition="human_review_untouched"
            elif result["spam_flag"]:
                disposition="spam_quarantine_no_reply"
            elif reply is None:
                disposition="human_review_no_reply"
            else:
                disposition="draft_for_human_approval"
            item={"id":row["id"],"message":row["message"],**result,
                  "draft_reply":reply,"disposition":disposition}
            outputs.append(item)
            log_path.parent.mkdir(parents=True,exist_ok=True)
            with open(log_path,"a",encoding="utf-8") as log:
                log.write(json.dumps({"timestamp_utc":datetime.now(timezone.utc).isoformat(),
                                      "event":"triage_completed",**item},ensure_ascii=False)+"\n")
    return outputs

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",default=str(INPUT_PATH))
    p.add_argument("--log",default=str(LOG_PATH))
    p.add_argument("--output",default="")
    args=p.parse_args()
    results=run(Path(args.input),Path(args.log))
    if args.output:
        Path(args.output).write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding="utf-8")
    print(f"Processed {len(results)} enquiries. No replies were sent.")
