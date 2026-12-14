"""Evaluate rules and classifier on the held-out benchmark. Run: python3 eval_benchmark.py"""
import re, joblib, jieba
from detector import analyze_clause
from detector_cn import analyze_clause_cn
from benchmark_clauses import BENCHMARK_EN, BENCHMARK_CN
jieba.setLogLevel(60)

def tok(t):
    if re.search(r"[一-龥]", t):
        return " ".join(x.strip() for x in jieba.lcut(t) if x.strip() and not re.match(r"^[\s\W]+$", x)).lower()
    return t.lower()

def main(verbose=True):
    b = joblib.load("clause_classifier_bilingual.joblib")
    v, c = b["vectorizer"], b["classifier"]
    for name, data in (("EN", BENCHMARK_EN), ("CN", BENCHMARK_CN)):
        rule_ok = ml_ok = 0
        fp = fn_ = 0
        for text, y, note in data:
            r = analyze_clause_cn(text) if re.search(r"[\u4e00-\u9fa5]", text) else analyze_clause(text)
            pr = int(any(f.severity in ("high", "medium") for f in r.flags))
            p = c.predict_proba(v.transform([tok(text)]))[0][1]
            pm = int(p >= 0.5)
            rule_ok += pr == y; ml_ok += pm == y
            fp += pr == 1 and y == 0
            fn_ += pr == 0 and y == 1
            if verbose and (pr != y or pm != y):
                print(f"  [{name}] label={y} rules={pr} ml={p:.0%}  {note}")
                print("        ", [(f.severity, f.category) for f in r.flags if f.severity != "low"])
        n = len(data)
        print(f"{name}: n={n}  rules {rule_ok}/{n} = {rule_ok/n:.0%} (missed defects {fn_}, false alarms {fp})  ML {ml_ok}/{n} = {ml_ok/n:.0%}")

if __name__ == "__main__":
    main()
