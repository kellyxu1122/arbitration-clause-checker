# Labelling guideline

Every clause in `training_data_en.py`, `training_data_cn.py` and
`benchmark_clauses.py` carries one label. The rule engines and the classifier are
judged against these labels, so the labels have to follow one consistent test.

## The test

**Label 1 (defective)** if the clause has a defect that can

- make the arbitration agreement invalid or inoperable, or
- realistically lead to a jurisdictional objection, a fight over which forum or
  institution was chosen, or a challenge to the award.

**Label 0 (sound)** if the clause is valid and workable, even if it is not
best practice. Points the tool reports as *advisory* (low severity) do not make
a clause defective.

## How common omissions are labelled

| Situation | Label | Why |
|:---|:---|:---|
| Named institution, no seat | 0 | The institution's rules fix the seat (e.g. ICC Rules art. 18, LCIA Rules art. 16, AAA Commercial Rules R-11, HKIAC Rules art. 14). PRC: new Arbitration Law art. 81 (in force 1 March 2026) refers to the chosen rules; domestic practice uses the institution's location. |
| No institution and no seat (ad hoc) | 1 | Nothing fills the gap; a court may have to be asked. |
| Named institution, no language / number of arbitrators / governing law | 0 | The rules supply a default; governing law usually sits in a separate clause. |
| JAMS or AAA named, no rule set, US domestic contract | 0 | The institution applies its default domestic rules. |
| JAMS or AAA domestic rules in a cross-border contract | 1 | Rule set designed for US domestic cases. |
| Broad but informal scope ("any matter in dispute") | 0 | Courts read arbitration clauses widely (e.g. *Fiona Trust*). |
| Scope limited to one subject (price, quality, delivery) | 1 | Other disputes go to court; proceedings split. |
| Institution A administering institution B's rules (e.g. SIAC + ICC Rules) | 1 | *Insigma v Alstom*; ICC Rules art. 1(2). |
| Institution + UNCITRAL Rules, no reference to the institution's procedures | 1 | Room to argue whether the case is institutional or ad hoc. ICC + UNCITRAL is the clearest case. |
| PRC: rules only, no institution ("ICC Rules, Shanghai shall apply") | 1 | *Zueblin*, SPC reply [2003] Min Si Ta Zi No. 23. |
| PRC: "X市仲裁机构" where X has only one commission | 0 | 2006 Interpretation art. 6. |
| PRC: name slightly wrong but identifiable ("成都市仲裁委员会") | 0 | 2006 Interpretation art. 3. |
| Multi-tier clause with a time limit (e.g. 60 days) | 0 | Objective trigger. |
| Multi-tier clause with no trigger ("if mediation fails") | 1 | Condition-precedent objections. |
| Carve-out of some disputes to the courts | 1 | Lawful, but invites forum fights over mixed claims. |
| Parties exclude the tribunal's interim powers | 0 | A permissible choice; flagged as advisory. |

## Relabelling log (December 2026)

47 labels were changed from 1 to 0 to apply this test consistently. Each changed
line carries a comment starting `# relabelled 0:` with the reason. The largest
groups:

- 20 clauses (12 English, 8 Chinese) whose only "defect" was a missing seat (or seat plus governing law)
  under a named institution, including institutions' own short model clauses.
- 6 clauses with broad but informal scope wording.
- 5 clauses whose only "defect" was a missing language under a named institution.
- 4 JAMS clauses with no rule set in a US domestic contract.
- 12 individual corrections (see comments in the data files), e.g. "武汉市仲裁机构"
  (Wuhan has one commission) and a negotiation clause with a 60-day trigger.

No label was changed from 0 to 1.

## Data added (December 2026)

16 English and 10 Chinese clauses were added as minimal pairs: a short, valid
institutional clause, and the same clause with exactly one defect. Before this, almost
every valid example was a long, fully specified clause, so the classifier had learned
"short = defective" and scored institutions' own short model clauses as risky.

## Held-out benchmark

`benchmark_clauses.py` holds 51 clauses that were written and labelled before the
rules were run on them: published model clauses (several checked against the
institution's website) and fact patterns from reported cases. Run
`python3 eval_benchmark.py` to score both the rules and the classifier on it.

The benchmark was used once to find rule gaps, and those gaps were then fixed, so it
is no longer fully blind. The honest generalisation estimate is the first run:
24/30 English and 17/21 Chinese clauses correct. A new blind set is the next step.
