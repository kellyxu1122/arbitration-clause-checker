"""
Pathological Arbitration Clause Detector
==========================================
A rule-based engine that scans an English arbitration clause and flags
common drafting defects known in international arbitration practice as
"pathological clauses" -- defects that can render a clause unenforceable
or trigger jurisdictional challenges.

Reference categories (based on established international arbitration
literature, e.g. ICC guidance, Redfern & Hunter on International
Arbitration):
  1. Institution name / reference errors
  2. Rules-institution mismatch
  3. Optional / non-mandatory language ("may" vs "shall")
  4. Multi-tier / conflicting dispute resolution mechanisms
  5. Missing or contradictory seat of arbitration
  6. Vague or missing governing law
  7. Ambiguous scope of arbitrable disputes
"""

import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class Flag:
    category: str
    severity: str          # "high" | "medium" | "low"
    message: str
    matched_text: str = ""
    start: int = -1
    end: int = -1


@dataclass
class AnalysisResult:
    clause: str
    flags: List[Flag] = field(default_factory=list)

    @property
    def risk_score(self) -> int:
        """Simple weighted score: high=3, medium=2, low=1."""
        weights = {"high": 3, "medium": 2, "low": 1}
        return sum(weights[f.severity] for f in self.flags)

    @property
    def risk_level(self) -> str:
        """Overall level follows the most serious issue found, so a clause
        with only advisory notes (e.g. a short model clause) reads as low
        risk."""
        severities = {f.severity for f in self.flags}
        if "high" in severities:
            return "High risk"
        elif "medium" in severities:
            return "Moderate risk"
        else:
            return "Low risk"


# Common known institutions, used to detect garbled / non-existent names.
KNOWN_INSTITUTIONS = [
    "international chamber of commerce", "icc",
    "london court of international arbitration", "lcia",
    "singapore international arbitration centre", "siac",
    "hong kong international arbitration centre", "hkiac",
    "china international economic and trade arbitration commission", "cietac",
    "stockholm chamber of commerce", "scc",
    "international centre for settlement of investment disputes", "icsid",
    "american arbitration association", "aaa",
    "international centre for dispute resolution", "icdr",
    "jams", "jams international",
    "uncitral",
    # AFA -- Association Française d'Arbitrage (France's primary domestic
    # arbitration institution; Paris is a leading international seat)
    "association française d'arbitrage", "afa",
    "association francaise d'arbitrage",
    # additional institutions represented in the extended dataset
    "german arbitration institute", "dis",
    "japan commercial arbitration association", "jcaa",
    "korean commercial arbitration board", "kcab",
    "dubai international arbitration centre", "diac",
    "vienna international arbitral centre", "viac",
    "australian centre for international commercial arbitration", "acica",
    "milan chamber of arbitration",
    "cairo regional centre for international commercial arbitration", "crcica",
    "beijing arbitration commission", "bac",
    "shanghai international arbitration centre", "shiac",
    "permanent court of arbitration", "pca",
    "icc international court of arbitration", "international court of arbitration",
    "singapore international commercial court",
    "swiss chambers' arbitration institution", "swiss arbitration centre",
    "arbitration institute of the stockholm chamber of commerce",
]


INSTITUTION_ALIASES = {
    "international chamber of commerce": "icc",
    "london court of international arbitration": "lcia",
    "singapore international arbitration centre": "siac",
    "hong kong international arbitration centre": "hkiac",
    "china international economic and trade arbitration commission": "cietac",
    "stockholm chamber of commerce": "scc",
    "american arbitration association": "aaa",
    "international centre for dispute resolution": "icdr",
    "german arbitration institute": "dis",
    "japan commercial arbitration association": "jcaa",
    "korean commercial arbitration board": "kcab",
    "dubai international arbitration centre": "diac",
    "vienna international arbitral centre": "viac",
    "beijing arbitration commission": "bac",
    "shanghai international arbitration centre": "shiac",
    "association française d'arbitrage": "afa",
    "association francaise d'arbitrage": "afa",
}

# A clause that names a recognised institution has a rule book behind it:
# every major institution's rules fix the seat, language and tribunal size
# when the clause is silent (e.g. ICC Rules arts 12, 18, 20; LCIA Rules
# arts 5, 16, 17; AAA Commercial Rules R-11, R-16). Silence on those points
# is therefore advisory for institutional clauses and serious only for
# ad hoc clauses, where nothing fills the gap.

# Used to tell a US governing law (domestic) from a foreign one.
US_JURISDICTIONS = [
    "alabama", "alaska", "arizona", "arkansas", "california", "colorado",
    "connecticut", "delaware", "district of columbia", "florida", "georgia",
    "hawaii", "idaho", "illinois", "indiana", "iowa", "kansas", "kentucky",
    "louisiana", "maine", "maryland", "massachusetts", "michigan", "minnesota",
    "mississippi", "missouri", "montana", "nebraska", "nevada", "new hampshire",
    "new jersey", "new mexico", "new york", "north carolina", "north dakota",
    "ohio", "oklahoma", "oregon", "pennsylvania", "rhode island",
    "south carolina", "south dakota", "tennessee", "texas", "utah", "vermont",
    "virginia", "washington", "west virginia", "wisconsin", "wyoming",
    "the united states", "united states",
]


def _named_institutions(lower: str) -> List[str]:
    return [
        inst for inst in KNOWN_INSTITUTIONS
        if inst != "uncitral" and re.search(r"\b" + re.escape(inst) + r"\b", lower)
    ]


def is_institutional_clause(text: str) -> bool:
    """True when the clause names a recognised arbitral institution
    ('uncitral' is a rule set, not an institution)."""
    return bool(_named_institutions(text.lower()))


def governing_law_jurisdiction(lower: str):
    """Return the jurisdiction named as governing law, or None."""
    m = re.search(
        r"(?:governed by|governing law[^.]{0,40}?|construed in accordance with)\s+"
        r"(?:the\s+)?(?:substantive\s+)?(?:laws?\s+of\s+)?(?:the\s+state\s+of\s+)?"
        r"([a-z][a-z .']{1,40}?)(?:\s+law)?(?:[.,;]|$)",
        lower,
    )
    return m.group(1).strip() if m else None


def is_us_jurisdiction(name: str) -> bool:
    name = re.sub(r"^the\s+", "", name.lower().strip())
    return any(name == j or name.startswith(j + " ") or name.startswith(j + ",") for j in US_JURISDICTIONS)


def has_international_signal(text: str) -> bool:
    """Cross-border signals: explicit words, the ICDR, or a non-US
    governing law."""
    lower = text.lower()
    if re.search(r"\b(international|cross.border|foreign)\b|\bicdr\b", lower):
        return True
    law = governing_law_jurisdiction(lower)
    return bool(law and not is_us_jurisdiction(law))


def _find_all(pattern, text, flags=re.IGNORECASE):
    return list(re.finditer(pattern, text, flags))


def check_optional_language(text: str) -> List[Flag]:
    """Category 3: 'may' instead of 'shall' creates ambiguity about whether
    arbitration is mandatory or merely an option."""
    flags = []
    pattern = (
        r"\b(may|might|could)(?:,?\s+(?:in|at)\s+(?:its|their|his|her)\s+(?:sole\s+|own\s+)?"
        r"(?:discretion|option|election),?)?(?:,?\s+but\s+(?:is|are)\s+not\s+(?:obligated|obliged|required)\s+to,?)?\s+"
        r"(submit|refer|commence|elect to (?:refer|submit|commence)|choose to (?:submit|refer)|agree to (?:refer|submit)|be referred|be submitted)\b"
    )
    for m in _find_all(pattern, text):
        # "No party may commence ..." / "no claim may be submitted ..." restrict
        # arbitration rather than make it optional.
        if re.search(r"\b(no|neither|nor)\s+(\w+\s+){0,2}$", text[:m.start()], re.IGNORECASE):
            continue
        flags.append(Flag(
            category="Consent & Jurisdiction Conflict — ambiguous 'may' instead of 'shall'",
            severity="high",
            message=(
                "Use of '%s' instead of 'shall'/'will' creates ambiguity about "
                "whether arbitration is mandatory. Courts in several jurisdictions "
                "have held such clauses to be a mere option to arbitrate rather than "
                "a binding agreement, undermining enforceability." % m.group(1)
            ),
            matched_text=m.group(0),
            start=m.start(), end=m.end(),
        ))
        break
    return flags



def check_agreement_to_agree(text: str) -> List[Flag]:
    """Arbitration only if the parties agree again later: no present
    consent to arbitrate."""
    m = re.search(
        r"\b(?:only if|provided that|subject to)\b[^.]{0,30}\b(?:both|the|all) parties\b[^.]{0,20}\b(?:consent|agree)\b",
        text, re.IGNORECASE,
    )
    if not (m and re.search(r"\barbitrat", text, re.IGNORECASE)):
        return []
    return [Flag(
        category="Consent & Jurisdiction Conflict — no present agreement to arbitrate",
        severity="high",
        message=(
            "Arbitration depends on both parties agreeing again once a dispute "
            "arises. That is an agreement to agree, not a binding arbitration "
            "agreement: either party can refuse and go to court."
        ),
        matched_text=m.group(0),
    )]


MAINLAND_CHINA_PLACES = [
    "shanghai", "beijing", "shenzhen", "guangzhou", "tianjin", "wuhan", "chengdu", "chongqing",
    "hangzhou", "nanjing", "xiamen", "qingdao", "dalian", "suzhou", "harbin", "xi'an",
    "mainland china", "the prc", "people's republic of china",
]


def check_prc_seat_without_institution(text: str) -> List[Flag]:
    """A clause seated in mainland China must name an arbitration
    institution (PRC Arbitration Law art. 27, 2025 revision). Choosing only a rule set
    ('ICC Rules, Shanghai shall apply') was held invalid in Zueblin v Wuxi
    Woke (SPC reply [2003] Min Si Ta Zi No. 23)."""
    lower = text.lower()
    if not re.search(r"\barbitrat", lower):
        return []
    place = next((p for p in MAINLAND_CHINA_PLACES if re.search(r"\b" + re.escape(p) + r"\b", lower)), None)
    if not place or "hong kong" in lower:
        return []
    names_institution = re.search(
        r"(administered by|before|submitted to|referred to|by) (the )?"
        r"(icc|international chamber of commerce|icc international court of arbitration|siac|singapore international|hkiac|hong kong international|cietac|china international economic|beijing arbitration|bac|shiac|shanghai international|shenzhen court|scia|[a-z ]+arbitration commission)",
        lower,
    )
    if names_institution or not re.search(r"\brules\b", lower):
        return []
    return [Flag(
        category="Institutional Designation — PRC seat but no institution named",
        severity="high",
        message=(
            "The clause appears to place the arbitration in mainland China (%s) "
            "but only adopts a set of rules without naming an institution. "
            "Article 27 of the PRC Arbitration Law requires a chosen arbitration "
            "commission, and the Supreme People's Court held a clause reading "
            "'Arbitration: ICC Rules, Shanghai shall apply' invalid (Zueblin, "
            "[2003] Min Si Ta Zi No. 23). Name the institution expressly, e.g. "
            "'administered by the ICC International Court of Arbitration'." % place
        ),
    )]


def check_multi_tier_conflict(text: str) -> List[Flag]:
    """Category 4: clause references both arbitration and litigation/courts
    without a clear, exclusive hierarchy."""
    flags = []
    has_arbitration = re.search(r"\barbitrat", text, re.IGNORECASE)
    has_litigation = re.search(
        r"\b(litigation|litigated|court of competent jurisdiction|sue|lawsuit|civil action"
        r"|(?:bring|commence|initiate|institute|file|pursue)\s+(?:legal\s+|any\s+)?(?:proceedings|an action|a claim|any claim|claims|suit|a lawsuit)\s+(?:before|in)\s+(?:the\s+|any\s+)?courts?)\b",
        text, re.IGNORECASE,
    )
    has_exclusivity = re.search(r"\b(exclusively|solely|finally|exclusive jurisdiction)\b", text, re.IGNORECASE)
    either_party_may_sue = re.search(
        r"\b(either|any) party may (also |instead )?(bring|commence|initiate|institute|pursue|file)\b.{0,60}\bcourts?\b"
        r"|\breserves? the right to (bring|commence|initiate|pursue|file)\b.{0,40}\bcourts?\b",
        text, re.IGNORECASE,
    )
    if has_arbitration and has_litigation and (not has_exclusivity or either_party_may_sue):
        m = has_litigation
        flags.append(Flag(
            category="Consent & Jurisdiction Conflict — arbitration and litigation both permitted",
            severity="high",
            message=(
                "The clause references both arbitration and court litigation without "
                "clearly establishing which mechanism is exclusive or which takes "
                "precedence. This is a classic 'multi-tier' pathology that can lead to "
                "parallel proceedings or a party arguing arbitration was never "
                "mandatory."
            ),
            matched_text=m.group(0),
            start=m.start(), end=m.end(),
        ))
    return flags



def check_institution_rules_mismatch(text: str) -> List[Flag]:
    """Category 2: named institution does not match the named rules.

    - Another institution's rules (e.g. 'administered by the AFA in
      accordance with the ICC Rules'): ICC Rules art. 1(2) reserves ICC
      Rules arbitrations to the ICC Court, so the clause points two ways.
    - UNCITRAL Rules with an institution: many institutions (HKIAC, SIAC,
      CIETAC, LCIA, SCC, PCA ...) do administer UNCITRAL cases, so this is a
      warning to confirm, unless the clause cites the institution's own
      UNCITRAL procedures or its role as appointing authority. The ICC does
      not administer UNCITRAL arbitrations, so that pairing is serious."""
    flags = []
    lower = text.lower()

    icc_rules = re.search(
        r"\bicc rules\b|\bicc rules of arbitration\b|rules of arbitration of the international chamber of commerce",
        lower,
    )
    icc_administers = re.search(
        r"(administered by|before|submitted to|referred to) (the )?(icc|international chamber of commerce)\b", lower
    )
    others = [
        i for i in _named_institutions(lower)
        if INSTITUTION_ALIASES.get(i, i) not in ("icc", "icc international court of arbitration", "international court of arbitration")
    ]
    if icc_rules and others and not icc_administers:
        admin = others[0]
        flags.append(Flag(
            category="Institutional Designation — named institution and cited rules conflict",
            severity="high",
            message=(
                "The clause names '%s' but adopts the ICC Rules. Under article 1(2) "
                "of the ICC Rules, only the ICC International Court of Arbitration "
                "administers arbitrations under those Rules, so the clause points to "
                "two institutions at once. Courts have had to decide which one the "
                "parties meant (e.g. Insigma v Alstom, Singapore). Pair the "
                "institution with its own rules." % admin
            ),
            matched_text=icc_rules.group(0),
        ))
        return flags

    if "uncitral" not in lower:
        return flags
    cites_procedures = re.search(
        r"appointing authority|procedures for the administration|guidelines on administering|"
        r"administration of arbitration under the uncitral|as modified by",
        lower,
    )
    if cites_procedures:
        return flags
    named = [i for i in _named_institutions(lower) if i not in ("pca", "permanent court of arbitration")]
    if any(i in ("pca", "permanent court of arbitration") for i in _named_institutions(lower)):
        return flags  # the PCA routinely administers UNCITRAL cases
    # report each institution once (full name and acronym count as one)
    seen = set()
    for inst in named:
        canon = INSTITUTION_ALIASES.get(inst, inst)
        if canon in seen:
            continue
        seen.add(canon)
        inst_match = re.search(r"\b" + re.escape(inst) + r"\b", lower)
        inst = canon
        if inst == "icc":
            severity = "high"
            message = (
                "The clause names the ICC as administering institution but adopts "
                "the UNCITRAL Arbitration Rules. The ICC Court administers "
                "arbitrations only under the ICC Rules (it can act as appointing "
                "authority in UNCITRAL cases, but not as administrator), so it is "
                "unclear what the parties agreed. Choose either the ICC Rules or an "
                "ad hoc UNCITRAL arbitration with the ICC as appointing authority."
            )
        else:
            severity = "medium"
            message = (
                "The clause pairs '%s' with the UNCITRAL Arbitration Rules. Several "
                "institutions administer UNCITRAL cases under their own procedures, "
                "but the clause does not say so, which leaves room to argue whether "
                "the arbitration is institutional or ad hoc. Confirm that %s offers "
                "this service and refer to its procedures, e.g. '... under the "
                "UNCITRAL Arbitration Rules as administered by %s.'"
                % (inst.upper(), inst.upper(), inst.upper())
            )
        flags.append(Flag(
            category="Institutional Designation — named institution and cited rules conflict",
            severity=severity,
            message=message,
            matched_text=inst_match.group(0),
        ))
    return flags



def check_garbled_institution_name(text: str) -> List[Flag]:
    """Category 1: references an arbitration institution but the name does
    not match any commonly recognized institution -- may indicate a typo
    or a non-existent body."""
    flags = []
    candidates = _find_all(
        r"\b(?:administered by|under the auspices of|submitted to|referred to|before)\s+(the\s+)?"
        r"((?:[A-Z][a-zA-Z&']*\s+|&\s+){0,5}(?:Arbitration|Arbitral|Dispute(?:\s+Resolution)?|Mediation)\s+"
        r"(?:&\s+[A-Z][a-z]+\s+)?"
        r"(?:Commission|Centre|Center|Court|Association|Institute|Chamber|Bureau|Tribunal|Authority|Office|Council|Board|Services|Organi[sz]ation|Federation|Panel|Institution|Society|Union|League|Agency|Forum))",
        text, 0,
    )
    for m in candidates:
        name = re.sub(r"\s+", " ", m.group(2).strip().lower())
        recognized = name in KNOWN_INSTITUTIONS or any(
            len(known) > 5 and (name == known or name in known or known in name and len(name) - len(known) <= 4)
            for known in KNOWN_INSTITUTIONS
        )
        if not recognized:
            flags.append(Flag(
                category="Institutional Designation — unrecognized institution name",
                severity="medium",
                message=(
                    "The referenced institution '%s' does not match any widely "
                    "recognized arbitration institution. Verify the exact legal name "
                    "and registered seat of the institution -- misnamed or "
                    "non-existent institutions are a leading cause of pathological "
                    "clauses and can render the arbitration agreement inoperable."
                    % m.group(2).strip()
                ),
                matched_text=m.group(2).strip(),
                start=m.start(2), end=m.end(2),
            ))
    return flags


def check_missing_seat(text: str) -> List[Flag]:
    """Category 5: no seat/place of arbitration specified.

    Every major institution's rules fix the seat when the clause is silent,
    so for an institutional clause this is advisory. In an ad hoc clause
    nothing fills the gap, so it stays serious."""
    flags = []
    has_arbitration = re.search(r"\barbitrat", text, re.IGNORECASE)
    has_seat = re.search(
        r"\b(seat of (the )?arbitration|place of arbitration|arbitration shall (be )?(held|take place|be seated) in|seated in|the seat shall be|seat, or legal place|legal place of arbitration)\b",
        text, re.IGNORECASE,
    )
    if not has_seat:
        has_seat = re.search(r"\barbitration (?:shall be conducted |held )?in (?:[A-Z][a-z]+)(?:\s+[A-Z][a-z]+)?\b", text)
    if not (has_arbitration and not has_seat):
        return flags
    if is_institutional_clause(text):
        severity = "low"
        message = (
            "No seat (legal place) of arbitration is specified. Because the "
            "clause names an arbitral institution, its rules let the institution "
            "or the tribunal fix the seat, so the clause remains workable. "
            "Stating it expressly is still best practice, especially in a "
            "cross-border contract: the seat determines the procedural law and "
            "which courts supervise the arbitration."
        )
    else:
        severity = "high"
        message = (
            "No seat (legal place) of arbitration is specified and no institution "
            "is named whose rules could fix one. The seat determines the "
            "procedural (lex arbitri) law governing the arbitration and which "
            "national courts have supervisory jurisdiction; without it, a court "
            "may have to be asked to supply one, adding cost, delay and "
            "uncertainty."
        )
    flags.append(Flag(
        category="Missing Procedural Elements — no seat of arbitration specified",
        severity=severity,
        message=message,
    ))
    return flags



def check_missing_governing_law(text: str) -> List[Flag]:
    """Category 6: no governing law of the contract specified. The
    governing law of the contract normally sits in its own clause, so its
    absence from the dispute resolution clause is advisory."""
    flags = []
    has_law = re.search(
        r"\b(governed by|governing law|laws of|substantive law|construed in accordance with)\b",
        text, re.IGNORECASE,
    )
    if not has_law:
        flags.append(Flag(
            category="Missing Procedural Elements — governing law not specified",
            severity="low",
            message=(
                "No governing law of the underlying contract is specified in this "
                "clause. Contracts usually state it in a separate governing law "
                "clause; check that the contract has one. Without it, the tribunal "
                "must decide which substantive law applies, which is a separate "
                "question from the law governing the arbitration agreement itself."
            ),
        ))
    return flags



def check_vague_scope(text: str) -> List[Flag]:
    """Category 7: scope of arbitrable disputes is vague or unreasonably narrow."""
    flags = []
    broad_scope = re.search(
        r"\b(any dispute|all disputes|any controversy|any claim).{0,40}(arising (out of|from)|in connection with|relating to)",
        text, re.IGNORECASE,
    )
    if not broad_scope:
        flags.append(Flag(
            category="Missing Procedural Elements — vague or narrow scope of disputes",
            severity="low",
            message=(
                "The clause does not use a standard broad-scope formulation (e.g. "
                "'any dispute arising out of or in connection with this Agreement'). "
                "Narrowly or vaguely drafted scope language can allow a party to "
                "argue that a particular claim falls outside the arbitration "
                "agreement, fragmenting proceedings between arbitration and "
                "litigation."
            ),
        ))
    return flags


def check_number_of_arbitrators(text: str) -> List[Flag]:
    """Bonus check: missing specification of tribunal size, a common
    source of delay/dispute at the outset of proceedings."""
    flags = []
    has_arbitration = re.search(r"\barbitrat", text, re.IGNORECASE)
    has_number = re.search(r"\b(one|two|three|sole|single|panel of \d+|\d+\s+arbitrators?)\b", text, re.IGNORECASE)
    if has_arbitration and not has_number:
        flags.append(Flag(
            category="Missing Procedural Elements — number of arbitrators not specified",
            severity="low",
            message=(
                "The clause does not specify the number of arbitrators. Most "
                "institutional rules provide a default (often one, sometimes "
                "three), but leaving this unspecified can still generate "
                "disagreement between the parties at the outset of a dispute."
            ),
        ))
    return flags


def check_jams_international_rule_set(text: str) -> List[Flag]:
    """JAMS-specific check: JAMS operates two distinct rule sets:
      - JAMS Comprehensive Arbitration Rules & Procedures (domestic US default,
        applies by default to claims over $250,000 when no rules are specified)
      - JAMS International Arbitration Rules (designed for cross-border disputes)
    A clause that names JAMS without specifying which rule set applies -- or that
    is in an international contract but specifies the Comprehensive Rules without
    noting their domestic default scope -- creates ambiguity about procedure,
    discovery scope, and arbitrator appointment. This check flags such clauses
    as a medium-severity concern warranting explicit rule-set specification."""
    flags = []
    lower = text.lower()
    has_jams = "jams" in lower
    if not has_jams:
        return flags
    # Check if the clause specifies any rule set at all
    has_explicit_rules = re.search(
        r"\b(jams\s+comprehensive|jams\s+international|comprehensive\s+arbitration\s+rules|"
        r"jams\s+arbitration\s+rules|jams\s+rules|international\s+arbitration\s+rules)\b",
        lower,
    )
    international = has_international_signal(text)
    if not has_explicit_rules:
        flags.append(Flag(
            category="Defective Rule Selection — institutional rules not specified",
            # For a US domestic contract JAMS applies its default rules, so this
            # is advisory; in a cross-border contract the default is a poor fit.
            severity="medium" if international else "low",
            message=(
                "The clause names JAMS as the administering institution but does "
                "not specify which JAMS rule set applies. JAMS operates two "
                "distinct rule sets: the JAMS Comprehensive Arbitration Rules & "
                "Procedures (US domestic default, applies automatically to claims "
                "over $250,000 when no rules are specified) and the JAMS "
                "International Arbitration Rules (designed for cross-border "
                "disputes). For international contracts, specify explicitly: "
                "'...administered by JAMS in accordance with the JAMS "
                "International Arbitration Rules.' Relying on the Comprehensive "
                "Rules default in a cross-border context can produce unexpected "
                "procedural results, particularly on discovery scope and "
                "arbitrator appointment process."
            ),
        ))
    elif has_explicit_rules and international:
        # Check whether they've specified Comprehensive Rules in an
        # apparently international contract
        uses_comprehensive = re.search(r"jams\s+comprehensive|comprehensive\s+arbitration\s+rules", lower)
        if uses_comprehensive:
            flags.append(Flag(
                category="Defective Rule Selection — domestic rules incorrectly applied",
                severity="medium",
                message=(
                    "The clause specifies the JAMS Comprehensive Arbitration Rules "
                    "in what appears to be an international contract. The JAMS "
                    "Comprehensive Rules were designed primarily for US domestic "
                    "disputes. For cross-border contracts, JAMS recommends its "
                    "International Arbitration Rules, which follow international "
                    "norms on discovery, confidentiality, and arbitrator appointment. "
                    "Consider substituting 'JAMS International Arbitration Rules' "
                    "unless the Comprehensive Rules are intentionally preferred."
                ),
            ))
    return flags


def check_aaa_rule_set(text: str) -> List[Flag]:
    """AAA-specific check: the American Arbitration Association operates
    separate rule sets for domestic and international disputes:
      - AAA Commercial Arbitration Rules (domestic US)
      - AAA International Arbitration Rules / ICDR Rules (international)
    Cross-border contracts that specify AAA Commercial Rules rather than
    AAA International Rules (administered through AAA's international arm,
    ICDR) may find themselves in procedurally inappropriate proceedings."""
    flags = []
    lower = text.lower()
    has_aaa = "american arbitration association" in lower or (
        re.search(r"\baaa\b", lower) and "arbitrat" in lower
    )
    if not has_aaa:
        return flags
    international = has_international_signal(text)
    uses_commercial_rules = re.search(
        r"\b(commercial arbitration rules|aaa commercial)\b", lower
    )
    uses_international_rules = re.search(
        r"\b(international arbitration rules|icdr rules|aaa international)\b", lower
    )
    if international and uses_commercial_rules and not uses_international_rules:
        flags.append(Flag(
            category="Defective Rule Selection — domestic rules incorrectly applied",
            severity="medium",
            message=(
                "The clause specifies the AAA Commercial Arbitration Rules in "
                "what appears to be an international contract. For cross-border "
                "disputes, the AAA's international arm (ICDR -- International "
                "Centre for Dispute Resolution) administers proceedings under the "
                "ICDR International Arbitration Rules, which are better suited to "
                "multinational disputes. Consider replacing 'AAA Commercial "
                "Arbitration Rules' with 'ICDR International Arbitration Rules' "
                "or 'AAA International Arbitration Rules' for cross-border "
                "contracts."
            ),
        ))
    return flags


def check_missing_language(text: str) -> List[Flag]:
    """Missing language of arbitration in international contracts.
    Absent an express language clause, the institution or tribunal must
    decide — a process that can take months and generate substantial
    translation costs, particularly in cross-border disputes."""
    flags = []
    lower = text.lower()
    has_arbitration = re.search(r"\barbitrat", lower)
    if not has_arbitration:
        return flags
    has_language = re.search(
        r"language of (the )?(arbitration|proceedings)"
        r"|(the )?language (of .{0,25})?shall be (english|french|chinese|spanish|german|arabic|japanese|korean)"
        r"|(arbitration|proceedings?) shall be (conducted|held) in (english|french|chinese|spanish|german|arabic|japanese|korean)"
        r"|conducted in (english|french|chinese|spanish|german|arabic|japanese|korean)"
        r"|proceedings shall be in (english|french|chinese|spanish|german|arabic|japanese|korean)",
        lower,
    )
    if has_international_signal(text) and not has_language:
        flags.append(Flag(
            category="Missing Procedural Elements — language of arbitration not specified",
            severity="low",
            message=(
                "The clause does not specify the language of arbitration. In "
                "international contracts this omission is a common source of "
                "procedural delay: the tribunal must determine the language "
                "before substantive proceedings can begin, generating translation "
                "costs and potentially months of preliminary dispute. Best "
                "practice is to state explicitly, e.g. 'The language of the "
                "arbitration shall be English.'"
            ),
        ))
    return flags


def check_unilateral_option_clause(text: str) -> List[Flag]:
    """Asymmetric/unilateral option clauses — one party retains the right
    to choose between arbitration and litigation while the other is bound
    exclusively to one forum. These clauses are void or challengeable in
    several jurisdictions (including PRC, France post-2012, and others)
    on grounds of inequality or lack of mutuality."""
    flags = []
    lower = text.lower()
    # Detect patterns where only one named party (lender, bank, company)
    # has the option to elect forum
    patterns = [
        r"\bonly (the )?(lender|bank|company|seller|licensor|franchisor)\b.{0,60}"
        r"\b(may elect|may submit|may choose|may opt|at (its|their) option)\b",
        r"\b(lender|bank|company|seller|licensor|franchisor).{0,40}"
        r"\b(may elect|at (its|their) (sole )?option|may choose)\b.{0,60}"
        r"\b(arbitrat|litigat|court)",
        r"\b(borrower|customer|counterparty|buyer|licensee).{0,60}"
        r"\b(exclusive(ly)?|sole(ly)?|only|shall not have the right)\b.{0,40}"
        r"\b(arbitrat|court|litigat)",
        # "the Bank alone shall have the right to elect court proceedings"
        r"\b(lender|bank|company|seller|licensor|franchisor|supplier)\b.{0,10}"
        r"\balone shall have the right\b.{0,40}\b(court|litigat|elect)",
        # "the Licensor reserves the right to seek relief in the courts"
        r"\b(lender|bank|company|seller|licensor|franchisor|supplier)\b.{0,15}"
        r"\breserves? the right\b.{0,40}\b(court|litigat|relief|proceedings)",
        # "the Supplier may at its sole discretion commence proceedings in any court"
        r"\b(lender|bank|company|seller|licensor|franchisor|supplier)\b.{0,15}"
        r"\bmay at (its|their) sole discretion\b.{0,40}\b(court|proceedings|litigat)",
    ]
    for p in patterns:
        m = re.search(p, lower)
        if m:
            flags.append(Flag(
                category="Structural Defects — unilateral option clause",
                severity="medium",
                message=(
                    "The clause appears to grant only one party the right to "
                    "elect between arbitration and litigation, while the other "
                    "party is bound to a single forum. Such asymmetric clauses "
                    "are void or voidable in several jurisdictions (including "
                    "France post-Rothschild 2012, PRC, and certain EU member "
                    "states) on grounds of inequality or lack of mutuality. "
                    "Even where enforceable, they create a strategic imbalance "
                    "that may be challenged at the enforcement stage."
                ),
                matched_text=m.group(0)[:80],
            ))
            break
    return flags


def check_multi_tier_no_trigger(text: str) -> List[Flag]:
    """Multi-tiered dispute resolution clauses (negotiation/mediation
    before arbitration) without a clear, objective trigger for when the
    pre-arbitral stage has failed. Absent a defined failure point, the
    respondent can object to jurisdiction on the grounds that the condition
    precedent to arbitration has not been satisfied."""
    flags = []
    lower = re.sub(r"arbitration rules and mediation procedures|mediation procedures", "", text.lower())
    # Detect pre-arbitral steps
    has_pre_step = re.search(
        r"\b(amicable(ly)?|friendly negotiation|good faith|senior management|"
        r"negotiat\w*|mediat\w*|conciliat\w*)\b.{0,200}\barbitrat",
        lower,
    )
    if not has_pre_step:
        has_pre_step = re.search(
            r"\b(shall first|first be referred|first attempt"
            r"|prior to (initiating |commencing )?arbitrat)\b",
            lower,
        )
    if not has_pre_step:
        return flags
    # Check for a defined time period or objective failure criterion
    has_trigger = re.search(
        r"\b\d+\s+(?:calendar\s+|business\s+)?(?:days?|weeks?|months?)\b"
        r"|\b(?:thirty|sixty|ninety|fourteen|twenty|one|two|three|six)\s+(?:\(\d+\)\s+)?(?:days?|weeks?|months?)\b"
        r"|such (longer )?period.{0,20}agree.{0,20}writing"
        r"|failing (resolution|agreement|settlement)"
        r"|no agreement is reached"
        r"|upon (expiry|expiration)"
        r"|written notice.{0,30}(fail|unsuccess)"
        r"|within\s+\d+\s+days?"
        r"|mediator.{0,20}certif",
        lower,
    )
    if not has_trigger:
        flags.append(Flag(
            category="Structural Defects — multi-tier clause without defined trigger",
            severity="medium",
            message=(
                "The clause requires a pre-arbitral step (negotiation or "
                "mediation) before arbitration may be commenced, but does not "
                "define an objective trigger for when that step has failed — "
                "e.g. a specific number of days, a written declaration of "
                "impasse, or a mediator's certificate. Without a defined failure "
                "point, a respondent can object to jurisdiction on the basis "
                "that the condition precedent to arbitration has not been "
                "satisfied, potentially generating a preliminary jurisdictional "
                "challenge before substantive proceedings even begin."
            ),
        ))
    return flags


def check_unworkable_tribunal_size(text: str) -> List[Flag]:
    """Even-numbered tribunals (2 or 4 arbitrators) create deadlock risk
    because there is no casting vote. Two-arbitrator tribunals are not
    recognised by any major institutional rules and will require the
    appointment of a third (chair) arbitrator, defeating the clause's
    intent. Four-arbitrator clauses are similarly inoperable."""
    flags = []
    lower = text.lower()
    has_arbitration = re.search(r"\barbitrat", lower)
    if not has_arbitration:
        return flags
    even_number = re.search(
        r"\b(two|2)\s+arbitrators?\b"
        r"|\btribunal shall (be composed of|consist of)\s+(two|2)\b"
        r"|\b(four|4)\s+arbitrators?\b"
        r"|\beach party shall appoint (one|1).{0,30}two arbitrators\b",
        lower,
    )
    if even_number:
        flags.append(Flag(
            category="Missing Procedural Elements — unworkable tribunal composition (even number)",
            severity="medium",
            message=(
                "The clause specifies an even number of arbitrators. "
                "Even-numbered tribunals create deadlock risk because there "
                "is no casting vote: if the two (or four) arbitrators cannot "
                "agree, no award can be rendered. No major institutional rules "
                "recognise two-arbitrator tribunals — under ICC, LCIA, SIAC and "
                "HKIAC rules, an even-numbered panel triggers automatic "
                "appointment of a presiding arbitrator, which may not reflect "
                "the parties' intentions and adds cost. Specify one or three "
                "arbitrators."
            ),
            matched_text=even_number.group(0),
        ))
    return flags


def check_arbitration_not_stated(text: str) -> List[Flag]:
    """An institution is named but the clause never says the dispute goes to
    arbitration. JAMS, the AAA and most centres also run mediation, so
    'resolved by JAMS' does not show an agreement to arbitrate."""
    lower = text.lower()
    if re.search(r"\barbitra", lower) or not is_institutional_clause(text):
        return []
    return [Flag(
        category="Consent & Jurisdiction Conflict — arbitration not expressly agreed",
        severity="medium",
        message=(
            "The clause names an institution but never states that disputes will "
            "be resolved by arbitration. Most institutions also administer "
            "mediation, so a party could argue there is no agreement to arbitrate. "
            "Say expressly: '... shall be finally resolved by arbitration "
            "administered by ...'."
        ),
    )]


def check_carve_outs(text: str) -> List[Flag]:
    """Disputes carved out to the courts, or related agreements sent to
    different fora. Valid in principle, but they invite arguments about
    which forum a mixed claim belongs to and can produce parallel
    proceedings."""
    lower = text.lower()
    if not re.search(r"\barbitrat", lower):
        return []
    m = re.search(
        r"\b(?:except|excluding|other than|save for)\b[^.]{0,120}\bcourts?\b"
        r"|\bshall be (?:resolved|determined|heard|decided|submitted) (?:in|by|before|to) (?:the )?courts?\b",
        lower,
    )
    if not m:
        return []
    return [Flag(
        category="Consent & Jurisdiction Conflict — disputes carved out to the courts",
        severity="medium",
        message=(
            "Some disputes are sent to the courts rather than to arbitration. "
            "Carve-outs are lawful, but when a claim touches both categories the "
            "parties can end up arguing about the forum first, or litigating in "
            "parallel. Define the carve-out narrowly and say which forum decides "
            "a mixed dispute."
        ),
        matched_text=m.group(0)[:80],
    )]


def check_procedural_constraints(text: str) -> List[Flag]:
    """Terms that interfere with the tribunal's independence or with the
    finality of the award and can be used to resist enforcement."""
    lower = text.lower()
    flags = []
    if not re.search(r"\barbitrat", lower):
        return flags
    m = re.search(
        r"\b(?:the\s+)?(respondent|claimant|buyer|seller|lender|borrower|company|licensor|licensee|supplier|employer|contractor|one party)\s+"
        r"shall\s+(?:alone\s+)?(?:appoint|nominate|select)\s+(?:all|each|both|the\s+(?:sole|presiding))",
        lower,
    )
    if m:
        flags.append(Flag(
            category="Structural Defects — one party controls the tribunal",
            severity="high",
            message=(
                "One party alone appoints the arbitrators. Equal treatment of the "
                "parties in constituting the tribunal is mandatory under most "
                "arbitration laws and article V(1)(d) of the New York Convention, "
                "so an award made by such a tribunal is exposed to being set aside "
                "or refused enforcement."
            ),
            matched_text=m.group(0),
        ))
    m = re.search(
        r"\bappeal\b[^.]{0,80}\b(court|question of (law|fact)|merits)\b"
        r"|\b(?:court|courts)\b[^.]{0,40}\b(?:review|re-?hear|reconsider)\b[^.]{0,30}\b(merits|award)\b"
        r"|\breview (?:of the award )?on the merits\b|\bmerits review\b",
        lower,
    )
    if m:
        flags.append(Flag(
            category="Structural Defects — award open to appeal on the merits",
            severity="medium",
            message=(
                "The clause allows the award to be appealed to a court. Most seats "
                "do not permit appeals on questions of fact, and many limit or "
                "exclude appeals on law, so the provision may be unenforceable and "
                "invites satellite litigation that undermines finality."
            ),
            matched_text=m.group(0)[:80],
        ))
    m = re.search(
        r"\baward\b[^.]{0,40}\b(?:shall not be|is not)\s+(?:enforceable|binding|final)\b[^.]{0,40}\b(?:until|unless)\b"
        r"|\baward\b[^.]{0,40}\bsubject to (?:the )?(?:approval|confirmation|ratification)\b"
        r"|\baward\b[^.]{0,40}\b(?:binding|final|effective|enforceable) only (?:once|after|when|if|upon)\b",
        lower,
    )
    if m:
        flags.append(Flag(
            category="Structural Defects — finality of the award made conditional",
            severity="medium",
            message=(
                "The award only takes effect after a further approval or "
                "confirmation step. This conflicts with the final and binding "
                "character of an arbitral award and gives the losing party a "
                "ground to delay or resist enforcement."
            ),
            matched_text=m.group(0)[:80],
        ))
    m = re.search(r"\b(?:unanimous|unanimity|unanimously)\b", lower)
    if m:
        flags.append(Flag(
            category="Structural Defects — unanimity required",
            severity="medium",
            message=(
                "Requiring unanimous decisions removes the presiding arbitrator's "
                "casting role. A single dissenting arbitrator can then block the "
                "award, creating deadlock."
            ),
            matched_text=m.group(0),
        ))
    m = re.search(
        r"\b(?:render|issue|make|deliver)\w*\s+(?:its|the|a)?\s*(?:final\s+)?award\s+within\s+(\d+)\s+days\b"
        r"|\baward\b[^.]{0,30}\bwithin\s+(\d+)\s+days\b",
        lower,
    )
    if m and int(m.group(1) or m.group(2)) <= 90:
        flags.append(Flag(
            category="Structural Defects — unrealistic deadline for the award",
            severity="medium",
            message=(
                "The clause sets a very short deadline for the award. If the "
                "tribunal cannot meet it, its mandate may expire and an award "
                "made out of time can be challenged. Use the institution's "
                "timetable or allow the deadline to be extended."
            ),
            matched_text=m.group(0),
        ))
    m = re.search(
        r"\bno claim may be (?:submitted|brought|commenced)\b[^.]{0,40}\bmore than\b"
        r"|\b(?:must|shall) be (?:submitted|brought|commenced) (?:to arbitration )?within\s+\w+\s+(?:\(\d+\)\s+)?(?:days|months)\b",
        lower,
    )
    if m:
        flags.append(Flag(
            category="Structural Defects — contractual time bar on claims",
            severity="medium",
            message=(
                "The clause shortens the time for starting a claim. Whether the bar "
                "has been met is often disputed and gets argued as a preliminary "
                "issue before the merits, and some laws do not allow limitation "
                "periods to be shortened this far."
            ),
            matched_text=m.group(0)[:80],
        ))
    m = re.search(r"\bno (?:power|authority)\b[^.]{0,30}\binterim\b", lower)
    if m:
        flags.append(Flag(
            category="Missing Procedural Elements — interim relief excluded",
            severity="low",
            message=(
                "The tribunal is denied the power to order interim measures. This "
                "is a permissible choice, but the parties will then have to go to "
                "court for urgent relief. Make sure that is intended."
            ),
            matched_text=m.group(0),
        ))
    return flags


ALL_CHECKS = [
    check_optional_language,
    check_agreement_to_agree,
    check_prc_seat_without_institution,
    check_multi_tier_conflict,
    check_institution_rules_mismatch,
    check_garbled_institution_name,
    check_missing_seat,
    check_missing_governing_law,
    check_vague_scope,
    check_number_of_arbitrators,
    check_jams_international_rule_set,
    check_aaa_rule_set,
    check_missing_language,
    check_unilateral_option_clause,
    check_multi_tier_no_trigger,
    check_unworkable_tribunal_size,
    check_arbitration_not_stated,
    check_carve_outs,
    check_procedural_constraints,
]


def analyze_clause(text: str) -> AnalysisResult:
    """Run all pathology checks on a clause and return a structured result."""
    result = AnalysisResult(clause=text)
    for check in ALL_CHECKS:
        result.flags.extend(check(text))
    return result
