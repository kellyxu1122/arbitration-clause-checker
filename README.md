# Arbitration Clause Checker

Many jurisdictional challenges in international arbitration trace back to flawed
drafting. A wrong word in an institution's name, "may" where "shall" was meant, or a
single "or" can tie up a cross-border transaction in years of jurisdictional fights.

**Live demo:** https://kellyxu1122.github.io/my-website/clause-checker/ (runs entirely
in the browser).

This tool systematizes the pattern recognition required to catch these flaws before
execution. It deploys two separate, hardcoded rule engines: one mapped to major
international institutional rules (ICC, AAA, LCIA, SIAC) and the other to PRC
Arbitration Law and the 2006 Supreme Court Judicial Interpretation. A bilingual ML
classifier identifies initial language patterns; the rule engines then process the
jurisdiction-specific legal outcomes.

Keeping these logic streams isolated is a deliberate architectural choice. A "hybrid"
clause permitting both arbitration and litigation is treated as an ambiguous, often
salvageable defect under many common-law frameworks. Under Article 7 of the PRC
Judicial Interpretation, it is strictly invalid. Conflating the two produces false
confidence, not coverage.

## Background

I worked as a case secretary at the Harbin Arbitration Commission, then as a legal
product engineer on CIETAC's case management system. A large share of the jurisdictional fights I administered started with a badly
drafted clause, not a hard legal question. This project turns that pattern recognition
into code.

## Why Two Separate Rule Engines

English-language checks are derived from transnational soft law, major institutional
rules (ICC, AAA, LCIA, SIAC), and leading treatises such as *Redfern & Hunter on
International Arbitration*. Chinese law, however, approaches arbitration agreements
through a strict statutory framework. `detector_cn.py` is grounded in the **PRC
Arbitration Law** and the **Supreme People's Court's 2006 Judicial Interpretation**
(法释〔2006〕7号), Articles 3–7. The recently revised PRC Arbitration Law softens some
of these rules; see the note under the statutory mapping table below.

The two systems reach opposite outcomes on structurally identical clauses. Take the
"hybrid" clause that lets either party choose between arbitration and litigation
("或裁或诉"):

- Under Chinese law (Art. 7, 2006 Interpretation), the clause is invalid *ab initio*,
  with one narrow subsequent-validation exception.
- Under ICC, AAA, or LCIA practice, the same wording is usually treated as ambiguous
  but salvageable. Courts read it down rather than strike it.

Translating one rule set into the other language would misclassify exactly these cases:
false negatives in one jurisdiction, false positives in the other. So `detector.py` and
`detector_cn.py` are written independently, each against its own jurisdiction's case
law and statute.

## Architecture

```
                    ┌─────────────────────┐
   English clause → │   detector.py        │ → 19 EN-specific checks
                    └─────────────────────┘   (ICC, AAA, LCIA, SIAC,
                                               JAMS institutional rules
                                               & Redfern & Hunter guidance)

                    ┌─────────────────────┐
   Chinese clause → │   detector_cn.py     │ → 10 CN-specific checks
                    └─────────────────────┘   (PRC Arbitration Law &
                                               2006 Judicial Interpretation,
                                               Arts. 3–7)

                    ┌──────────────────────────────────────┐
   Either language → │  Unified bilingual ML classifier      │ → single defect
                    │  (jieba segmentation for Chinese,      │   probability
                    │   TF-IDF + Logistic Regression over    │   score
                    │   a combined EN+CN vocabulary)         │
                    └──────────────────────────────────────┘
```

The Streamlit app (`app.py`) auto-detects the input language (presence of CJK
characters) and routes to the matching rule engine, while the ML classifier runs on
either language through one shared model. It is never told which language it is
processing.

## Chinese Rule Engine: Statutory Mapping

Each check in `detector_cn.py` is anchored to a specific provision of the PRC
statutory framework:

| Category | Legal Basis | Risk Level |
|:---|:---|:---|
| **或裁或诉** (Arbitration-or-litigation clause) | Art. 7, 2006 Interpretation | **High**: void under PRC law |
| **仅约定仲裁规则未约定机构** (Rules cited, no institution named) | Art. 4, 2006 Interpretation; *Zueblin* ([2003]民四他字第23号) | **High**; **Medium** where the chosen rules themselves designate the institution (CIETAC, BAC) |
| **条件性约定仲裁机构** (e.g. "违约方所在地仲裁委员会") | Art. 6 and reported cases | **High** |
| **约定两个以上仲裁机构** (Two or more institutions named) | Art. 5, 2006 Interpretation | **High** |
| **未约定仲裁机构** (Institution left to later agreement) | Arts. 27 and 29, Arbitration Law (2025 revision) | **High** |
| **违反一裁终局 / 裁决生效附加条件 / 行政机关指定仲裁员** | Arts. 9, 10, 70, 71, Arbitration Law (2025 revision) | **High** |
| **仲裁机构名称无法识别 / 不准确** | Art. 3, 2006 Interpretation | **Medium**: saved where the institution is identifiable |
| **争议范围过窄 / 部分争议排除 / 偶数仲裁庭 / 裁决期限过短** | Art. 42, Arbitration Law (2025 revision); drafting practice | **Medium** |
| **未约定仲裁地** (Missing seat) | New Arbitration Law art. 81 (in force 1 March 2026) | **Low** with a named institution; **Medium** otherwise |
| **争议范围表述模糊** (Informal scope wording) | Drafting practice | **Advisory** |

> **Note.** The engine applies the 2006 Judicial Interpretation together with the
> revised PRC Arbitration Law in force from 1 March 2026, which introduces the seat of
> arbitration for foreign-related cases and fills a missing seat from the chosen rules.

## English Rule Engine: Check Categories

`detector.py` covers 19 checks organized into five categories:

**Consent & Jurisdiction Conflict:** ambiguous "may" vs. "shall" language;
arbitration made conditional on a later agreement; arbitration and litigation both
permitted; disputes carved out to the courts; institution named but arbitration never
stated.

**Institutional Designation:** unrecognized institution name; named institution and
cited rules conflict (e.g. SIAC administering the ICC Rules, as in *Insigma v Alstom*;
the ICC asked to administer the UNCITRAL Rules); a mainland China seat with rules but
no institution (*Zueblin*).

**Defective Rule Selection:** institutional rules not specified; domestic rules
(JAMS Comprehensive, AAA Commercial) in a cross-border contract.

**Missing Procedural Elements:** seat, governing law, scope, number of arbitrators,
language. A missing seat is serious only in ad hoc clauses; under a named institution
its rules fill the gap, so the point is advisory.

**Structural Defects:** unilateral option clause; multi-tier clause without a defined
trigger; even-numbered tribunal; one party appointing the tribunal; appeal on the
merits; conditional finality; unanimity; unrealistic award deadline; contractual time
bar.

## Datasets and Results

Labels follow one written test, set out in [`LABELING.md`](LABELING.md): a clause is
defective if the defect can invalidate it or realistically lead to a jurisdictional
fight. Gaps that the chosen institution's rules fill (seat, language, tribunal size)
are advisory, not defects.

| Dataset | Size | ML Classifier |
|:---|:---|:---|
| English (`training_data_en.py`) | 237 clauses (119 sound / 118 defective) | 90.2% |
| Chinese (`training_data_cn.py`) | 123 clauses (51 sound / 72 defective) | 86.7% |
| **Combined** | **360 clauses** | **89.0%** (nested 5-fold CV, 5 repeats) |

**Held-out benchmark** (`benchmark_clauses.py`, 51 clauses: published model clauses and
fact patterns from reported cases, labelled before the rules were run on them):

| | Rule engine, first blind run | Rule engine, after fixing the gaps it exposed | ML classifier |
|:---|:---|:---|:---|
| English | 24/30 (80%) | 29/31 (94%) | 27/31 (87%) |
| Chinese | 17/21 (81%) | 20/20 (100%) | 18/20 (90%) |

The first blind run is the honest estimate of how the rules generalise. The rule
engines agree with every label in the training sets, but that is expected: the rules
were written while looking at those clauses, so it is not an accuracy figure. The two
remaining English misses need world knowledge (an "ICC of Zurich"; arbitrator
qualifications nobody could meet).

The classifier is a bag-of-words model. It is good at spotting wording that resembles
defective examples, but it cannot reliably see a one-word defect such as "may" in an
otherwise standard clause. The rule engines give the verdict; the classifier is a
second signal.

### Key Findings

**Feature convergence.** The classifier's strongest Chinese features (`可`, `可以`,
"may"/"can") and strongest English features (`may`, `either`, `either party`) point to
the same defect: permissive wording where mandatory wording is required. The model was
never told which language it was reading, so the convergence is not an artifact of
language-specific training.

**Iterative debugging.** Running the rule engines against the labeled data surfaced
real regex bugs. The English seat check missed `"the seat shall be Hong Kong"` because
it only matched `"seat of arbitration shall be..."`. The Chinese broad-scope check
missed the standard formula `"凡因本合同引起的或与本合同有关的任何争议"` because of a
character-distance limit that was too tight. Both fixes are locked in with regression
tests.

## Project Files

- `detector.py` / `detector_cn.py` — The two independent rule engines.
- `training_data_en.py` / `training_data_cn.py` — Labeled datasets for each language
  (hand-constructed from institutional model clauses and published judicial decisions).
- `sample_clauses.py` — Sample English clauses used by the tests.
- `train_classifier_bilingual.py` — Trains the unified EN+CN classifier; produces
  `clause_classifier_bilingual.joblib`.
- `app.py` — Bilingual Streamlit interface: language auto-detection, rule-engine
  routing, and side-by-side ML/rule-engine output.
- `benchmark_clauses.py` / `eval_benchmark.py` — Held-out benchmark and its scorer.
- `LABELING.md` — Labelling guideline and the December 2026 relabelling log.
- `export_model_json.py` — Exports the trained model for the browser version.
- `test_detector.py` / `test_detector_cn.py` / `test_model_clauses.py` — 27 unit and
  regression tests, including institutions' own model clauses (which must not be
  flagged as defective) and an accuracy floor on the held-out benchmark.

## Running the Tool

```bash
pip install -r requirements.txt

# Train the bilingual classifier (run once; produces clause_classifier_bilingual.joblib)
python3 train_classifier_bilingual.py

# Launch the interactive web app
streamlit run app.py
```

Run the test suite:

```bash
python3 -m pytest -v
python3 eval_benchmark.py   # score rules and classifier on the held-out benchmark
```

## Limitations and Next Steps

**Pattern rigidity.** Both rule engines are regex-based and miss anything their
hand-written patterns don't cover. The Chinese "unrecognized institution name" check is
tuned conservative on purpose: Article 3 gives a safe harbor for minor name errors, so
flagging every typo would contradict how courts actually rule.

**Dataset source.** The labeled data is hand-built from institutional model clauses
and defect patterns documented in published court decisions. Real commercial arbitration
clauses sit in confidential contracts and are not publicly scrapable. The accuracy figures
describe performance on this constructed dataset, not on production contracts. The held-out benchmark is a first
step; the next one is clauses quoted verbatim in published jurisdictional-challenge
decisions, since those were not written by me.

**Jurisdictional scope.** The Chinese rule set covers PRC mainland arbitration law
specifically. It has not been validated against Hong Kong, Taiwan, or Singapore
Chinese-language arbitration practice, which operate under different validity
standards.

**Code-switched clauses.** Neither rule engine has been tested on clauses mixing
Chinese and English in one sentence, which does happen in bilingual contracts. Both
engines assume single-language input.

## License

Released under the [MIT License](LICENSE).

## Disclaimer

Academic and portfolio project demonstrating rule-based NLP and ML text analysis
applied to international arbitration clause review. It does not constitute legal advice
and is not a substitute for review by qualified counsel in the relevant jurisdiction.
