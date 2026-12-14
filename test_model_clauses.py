"""
Regression tests: institutions' own model clauses must not be flagged as
defective. Clause texts follow the model clauses published by each
institution, with drafting placeholders filled in.
Run with: python3 -m pytest test_model_clauses.py -v
"""

import pytest

from detector import analyze_clause
from detector_cn import analyze_clause_cn

# Short model clauses of US-domestic institutions: only advisory notes allowed.
DOMESTIC_MODEL_CLAUSES = {
    "AAA standard commercial clause": (
        "Any controversy or claim arising out of or relating to this contract, or the breach thereof, "
        "shall be settled by arbitration administered by the American Arbitration Association in "
        "accordance with its Commercial Arbitration Rules, and judgment on the award rendered by the "
        "arbitrator(s) may be entered in any court having jurisdiction thereof."
    ),
    "JAMS standard clause": (
        "Any dispute, claim or controversy arising out of or relating to this Agreement or the breach, "
        "termination, enforcement, interpretation or validity thereof, including the determination of "
        "the scope or applicability of this agreement to arbitrate, shall be determined by arbitration "
        "in New York, New York before one arbitrator. The arbitration shall be administered by JAMS "
        "pursuant to its Comprehensive Arbitration Rules and Procedures. Judgment on the Award may be "
        "entered in any court having jurisdiction."
    ),
}

# International model clauses: may carry warnings (e.g. state the seat), never a critical defect.
INTERNATIONAL_MODEL_CLAUSES = {
    "ICDR standard international clause": (
        "Any controversy or claim arising out of or relating to this contract, or the breach thereof, "
        "shall be determined by arbitration administered by the International Centre for Dispute "
        "Resolution in accordance with its International Arbitration Rules."
    ),
    "ICC standard clause": (
        "All disputes arising out of or in connection with the present contract shall be finally "
        "settled under the Rules of Arbitration of the International Chamber of Commerce by one or "
        "more arbitrators appointed in accordance with the said Rules."
    ),
    "SIAC model clause (completed)": (
        "Any dispute arising out of or in connection with this contract, including any question "
        "regarding its existence, validity or termination, shall be referred to and finally resolved "
        "by arbitration administered by the Singapore International Arbitration Centre in accordance "
        "with the Arbitration Rules of the Singapore International Arbitration Centre for the time "
        "being in force. The seat of the arbitration shall be Singapore. The tribunal shall consist of "
        "three arbitrators. The language of the arbitration shall be English. This contract is "
        "governed by the laws of Singapore."
    ),
    "LCIA recommended clause (completed)": (
        "Any dispute arising out of or in connection with this contract, including any question "
        "regarding its existence, validity or termination, shall be referred to and finally resolved "
        "by arbitration under the LCIA Rules, which Rules are deemed to be incorporated by reference "
        "into this clause. The number of arbitrators shall be three. The seat, or legal place, of "
        "arbitration shall be London. The language to be used in the arbitral proceedings shall be "
        "English. The governing law of the contract shall be the substantive law of England."
    ),
}

CN_MODEL_CLAUSES = {
    "贸仲示范条款": (
        "凡因本合同引起的或与本合同有关的任何争议，均应提交中国国际经济贸易仲裁委员会，"
        "按照申请仲裁时该会现行有效的仲裁规则进行仲裁。仲裁裁决是终局的，对双方均有约束力。"
    ),
    "北仲示范条款": (
        "因本合同引起的或与本合同有关的一切争议，均应提交北京仲裁委员会，"
        "按照申请仲裁时该会现行有效的仲裁规则进行仲裁。仲裁裁决是终局的，对双方均有约束力。"
    ),
}


@pytest.mark.parametrize("name", DOMESTIC_MODEL_CLAUSES)
def test_domestic_model_clause_is_low_risk(name):
    result = analyze_clause(DOMESTIC_MODEL_CLAUSES[name])
    assert result.risk_level == "Low risk", [(f.severity, f.category) for f in result.flags]


@pytest.mark.parametrize("name", INTERNATIONAL_MODEL_CLAUSES)
def test_international_model_clause_has_no_critical_flag(name):
    result = analyze_clause(INTERNATIONAL_MODEL_CLAUSES[name])
    assert all(f.severity != "high" for f in result.flags), [(f.severity, f.category) for f in result.flags]


@pytest.mark.parametrize("name", CN_MODEL_CLAUSES)
def test_cn_model_clause_is_low_risk(name):
    result = analyze_clause_cn(CN_MODEL_CLAUSES[name])
    assert result.risk_level == "低风险", [(f.severity, f.category) for f in result.flags]


def test_ad_hoc_clause_without_seat_is_still_critical():
    """The recalibration must not soften clauses with no institution."""
    clause = (
        "Any dispute arising out of or in connection with this Agreement shall be finally resolved "
        "by arbitration. The tribunal shall consist of three arbitrators."
    )
    result = analyze_clause(clause)
    seat = [f for f in result.flags if "no seat" in f.category]
    assert seat and seat[0].severity == "high"


def test_held_out_benchmark_rule_accuracy():
    """The held-out benchmark (benchmark_clauses.py) must stay at or above
    90% for the rule engine in each language. Two English clauses are known
    misses that need world knowledge (an 'ICC of Zurich' and unworkable
    arbitrator qualifications)."""
    import re
    from benchmark_clauses import BENCHMARK_EN, BENCHMARK_CN
    for data in (BENCHMARK_EN, BENCHMARK_CN):
        correct = 0
        for text, label, _ in data:
            r = analyze_clause_cn(text) if re.search(r"[一-龥]", text) else analyze_clause(text)
            pred = int(any(f.severity in ("high", "medium") for f in r.flags))
            correct += pred == label
        assert correct / len(data) >= 0.90
