"""Export the trained classifier to model.json for the browser version.
Run after train_classifier_bilingual.py: python3 export_model_json.py <out.json>"""
import json, sys, joblib
from train_classifier_bilingual import build_dataset

b = joblib.load("clause_classifier_bilingual.joblib")
v, c = b["vectorizer"], b["classifier"]
terms = sorted(v.vocabulary_, key=v.vocabulary_.get)
json.dump({
    "terms": terms,
    "idf": [float(x) for x in v.idf_],
    "coef": [float(x) for x in c.coef_[0]],
    "intercept": float(c.intercept_[0]),
    "ngram": 2, "sublinear_tf": True, "norm": "l2",
    "n_train": len(build_dataset()),
}, open(sys.argv[1] if len(sys.argv) > 1 else "model.json", "w"), ensure_ascii=False)
print("exported", len(terms), "terms")
