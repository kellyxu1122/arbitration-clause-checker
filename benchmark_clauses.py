"""
Held-out benchmark (not used for training or for writing the rules)
===================================================================
Each entry is (clause_text, label, source_note). Labels follow the
labelling guideline in LABELING.md:
  1 = a defect that can make the clause invalid or inoperable, or is likely
      to trigger a jurisdictional fight or a challenge to the award
  0 = valid and workable; at most advisory improvements

Two kinds of clause:
  - "official": the institution's published model clause, with drafting
    blanks filled in. Checked against the institution's website or rules
    where marked "verified".
  - "pattern": a clause built on a fact pattern reported in case law or
    arbitration literature (the case is named in the note). Wording is
    paraphrased, so these test whether the rules generalise beyond the
    phrasings in the training data.

This file was written and labelled before the rules were run on it.
"""

BENCHMARK_EN = [
    # ---- official model clauses (label 0) ----
    ("Any controversy or claim arising out of or relating to this contract, or the breach thereof, shall be settled by arbitration administered by the American Arbitration Association in accordance with its Commercial Arbitration Rules, and judgment on the award rendered by the arbitrator(s) may be entered in any court having jurisdiction thereof.", 0, "official: AAA standard commercial clause"),
    ("Any controversy or claim arising out of or relating to this contract, or the breach thereof, shall be determined by arbitration administered by the International Centre for Dispute Resolution in accordance with its International Arbitration Rules. The number of arbitrators shall be three. The place of arbitration shall be London. The language of the arbitration shall be English.", 0, "official: ICDR standard clause with recommended additions"),
    ("In the event of any controversy or claim arising out of or relating to this contract, the parties shall consult and negotiate with each other and, recognizing their mutual interests, attempt to reach a solution satisfactory to both parties. If they do not reach settlement within a period of 60 days, then either party may, by notice to the other party, refer any unresolved controversy or claim to arbitration administered by the International Centre for Dispute Resolution in accordance with its International Arbitration Rules.", 0, "official: ICDR negotiation-then-arbitration clause (verified, Chinese version of the ICDR drafting guide)"),
    ("Any dispute, claim or controversy arising out of or relating to this Agreement or the breach, termination, enforcement, interpretation or validity thereof, including the determination of the scope or applicability of this agreement to arbitrate, shall be determined by arbitration in Chicago, Illinois, before one arbitrator. The arbitration shall be administered by JAMS pursuant to its Comprehensive Arbitration Rules and Procedures. Judgment on the Award may be entered in any court having jurisdiction. This clause shall not preclude parties from seeking provisional remedies in aid of arbitration from a court of appropriate jurisdiction.", 0, "official: JAMS domestic standard clause (verified, JAMS rules booklet)"),
    ("Any dispute, controversy or claim arising out of or relating to this contract, including the formation, interpretation, breach or termination thereof, including whether the claims asserted are arbitrable, will be referred to and finally determined by arbitration in accordance with the JAMS International Arbitration Rules. The Tribunal will consist of three arbitrators. The place of arbitration will be Singapore. The language to be used in the arbitral proceedings will be English.", 0, "official: JAMS international standard clause (verified, JAMS clause workbook)"),
    ("All disputes arising out of or in connection with the present contract shall be finally settled under the Rules of Arbitration of the International Chamber of Commerce by one or more arbitrators appointed in accordance with the said Rules.", 0, "official: ICC standard clause"),
    ("Any dispute arising out of or in connection with this contract, including any question regarding its existence, validity or termination, shall be referred to and finally resolved by arbitration under the LCIA Rules, which Rules are deemed to be incorporated by reference into this clause. The number of arbitrators shall be one. The seat, or legal place, of arbitration shall be London. The language to be used in the arbitral proceedings shall be English.", 0, "official: LCIA recommended clause, completed"),
    ("Any dispute arising out of or in connection with this contract, including any question regarding its existence, validity or termination, shall be referred to and finally resolved by arbitration administered by the Singapore International Arbitration Centre in accordance with the Arbitration Rules of the Singapore International Arbitration Centre for the time being in force, which rules are deemed to be incorporated by reference in this clause. The seat of the arbitration shall be Singapore.", 0, "official: SIAC model clause (verified, SIAC Rules 2025 text)"),
    ("Any dispute, controversy, difference or claim arising out of or relating to this contract, including the existence, validity, interpretation, performance, breach or termination thereof or any dispute regarding non-contractual obligations arising out of or relating to it shall be referred to and finally resolved by arbitration administered by the Hong Kong International Arbitration Centre (HKIAC) under the HKIAC Administered Arbitration Rules in force when the Notice of Arbitration is submitted. The law of this arbitration clause shall be Hong Kong law. The seat of arbitration shall be Hong Kong. The number of arbitrators shall be three. The arbitration proceedings shall be conducted in English.", 0, "official: HKIAC model clause, completed (verified, hkiac.org)"),
    ("Any dispute, controversy, difference or claim arising out of or relating to this contract shall be referred to and finally resolved by arbitration administered by the Hong Kong International Arbitration Centre (HKIAC) under the UNCITRAL Arbitration Rules in force when the Notice of Arbitration is submitted, as modified by the HKIAC Procedures for the Administration of Arbitration under the UNCITRAL Arbitration Rules. The seat of arbitration shall be Hong Kong.", 0, "official: HKIAC-administered UNCITRAL clause (verified, hkiac.org)"),
    ("Any dispute, controversy or claim arising out of or in connection with this contract, or the breach, termination or invalidity thereof, shall be finally resolved by arbitration in accordance with the Arbitration Rules of the Arbitration Institute of the Stockholm Chamber of Commerce.", 0, "official: SCC model clause"),
    ("Any dispute, controversy or claim arising out of or relating to this contract, or the breach, termination or invalidity thereof, shall be settled by arbitration in accordance with the UNCITRAL Arbitration Rules. The appointing authority shall be the Secretary-General of the Permanent Court of Arbitration. The number of arbitrators shall be three. The place of arbitration shall be The Hague. The language to be used in the arbitral proceedings shall be English.", 0, "official: UNCITRAL model clause with recommended additions"),
    ("Any dispute arising out of or in connection with this Agreement shall be finally resolved by arbitration administered by the China International Economic and Trade Arbitration Commission in accordance with its Arbitration Rules in effect at the time of applying for arbitration. The seat of arbitration shall be Shanghai. The arbitral award is final and binding upon both parties.", 0, "official: CIETAC model clause (English), with seat"),
    ("Arbitration: ICC Rules, seat of arbitration Geneva, three arbitrators, English language, Swiss law.", 0, "pattern: terse but complete clause; courts give effect to such clauses"),
    ("Any dispute arising out of this Agreement shall be settled by arbitration in London in accordance with the Arbitration Act 1996 before a sole arbitrator to be agreed by the parties or, failing agreement within 14 days, appointed by the President of the Chartered Institute of Arbitrators.", 0, "pattern: ad hoc clause with seat and default appointing authority"),
    # ---- pathological patterns (label 1) ----
    ("Any and all such disputes shall be finally resolved by arbitration before the Singapore International Arbitration Centre in accordance with the Rules of Arbitration of the International Chamber of Commerce then in effect.", 1, "pattern: Insigma v Alstom (SGCA 2009), SIAC administering ICC Rules"),
    ("In case of dispute, the parties undertake to submit to arbitration but in case of litigation the courts of Paris shall have exclusive jurisdiction.", 1, "pattern: classic 'arbitration but exclusive court jurisdiction' clause cited in Craig, Park & Paulsson"),
    ("Any dispute arising under this contract shall be referred to arbitration by the International Chamber of Commerce in Zurich.", 1, "pattern: non-existent institution ('ICC of Zurich'), seat unclear"),
    ("Any dispute arising hereunder may be referred to arbitration in accordance with the LCIA Rules. The seat shall be London.", 1, "pattern: permissive 'may be referred'"),
    ("The Bank may, at its option, bring proceedings in any court of competent jurisdiction. All other disputes shall be referred to arbitration under the LCIA Rules with its seat in London, which the Borrower agrees is its exclusive remedy.", 1, "pattern: asymmetric option clause (cf. Rothschild, Cass. 2012)"),
    ("Any dispute shall be referred to arbitration in New York before two arbitrators, one appointed by each party. This Agreement is governed by New York law.", 1, "pattern: two-member tribunal, deadlock risk"),
    ("The parties shall first attempt to settle any dispute by mediation. Thereafter, any dispute shall be finally settled by arbitration under the SCC Rules. The seat shall be Stockholm.", 1, "pattern: mediation condition precedent with no trigger (cf. Emirates Trading v Prime Mineral for the trigger issue)"),
    ("Disputes shall be resolved by the courts of New York, provided that the claimant may instead elect to commence arbitration administered by the AAA under its Commercial Arbitration Rules.", 1, "pattern: court jurisdiction with claimant's option to arbitrate"),
    ("Any dispute arising out of this Agreement shall be finally resolved by binding arbitration administered by the American Arbitration Society under its rules. The seat shall be Boston.", 1, "pattern: misnamed AAA ('American Arbitration Society')"),
    ("Any dispute shall be finally resolved by arbitration administered by the ICC in accordance with the ICC Rules. The seat shall be Paris. The award shall be subject to review on the merits by the Paris Court of Appeal.", 1, "pattern: merits review of the award, incompatible with French arbitration law"),
    ("Any dispute shall be finally resolved by arbitration administered by the LCIA under the LCIA Rules. The seat shall be London. The arbitrator must be a retired judge of the High Court of Mongolia with at least 20 years of experience in English maritime law.", 1, "pattern: unworkable arbitrator qualifications"),
    ("Any dispute arising under this Agreement shall be submitted to arbitration only if both parties consent in writing at the time the dispute arises. Any such arbitration shall be administered by SIAC under the SIAC Rules.", 1, "pattern: agreement to agree, no binding consent to arbitrate"),
    ("Any dispute shall be finally resolved by arbitration administered by the ICC under the UNCITRAL Arbitration Rules. The seat shall be Paris.", 1, "pattern: ICC asked to administer UNCITRAL Rules"),
    ("Arbitration: ICC Rules, Shanghai shall apply.", 1, "pattern: Zueblin v Wuxi Woke, SPC reply [2003] Min Si Ta Zi No. 23, rules only with PRC seat held invalid"),
    ("All disputes arising under this Agreement shall be finally settled by arbitration. The tribunal shall consist of three arbitrators.", 1, "pattern: ad hoc clause with no seat, no rules and no appointing authority"),
    ("Any dispute arising from this Agreement shall be resolved by arbitration under the Commercial Arbitration Rules of the American Arbitration Association. The seat shall be Geneva. This international Agreement is governed by Swiss law.", 1, "pattern: domestic AAA rules in a cross-border contract seated abroad"),
]

BENCHMARK_CN = [
    # ---- 官方示范条款 (label 0) ----
    ("凡因本合同引起的或与本合同有关的任何争议，均应提交中国国际经济贸易仲裁委员会，按照申请仲裁时该会现行有效的仲裁规则进行仲裁。仲裁裁决是终局的，对双方均有约束力。", 0, "official: 贸仲示范条款"),
    ("因本合同引起的或与本合同有关的任何争议，均提请北京仲裁委员会/北京国际仲裁院按照其仲裁规则进行仲裁。仲裁裁决是终局的，对双方均有约束力。", 0, "official: 北仲示范条款 (verified, bjac.org.cn)"),
    ("凡因本合同引起的或与本合同有关的任何争议，均应提交深圳国际仲裁院仲裁。", 0, "official: 深国仲通用示范条款 (verified, SCIA 示范条款)"),
    ("凡因本合同引起的或与本合同有关的任何争议，均应提交上海国际经济贸易仲裁委员会（上海国际仲裁中心），按照申请仲裁时该会现行有效的仲裁规则进行仲裁。仲裁裁决是终局的，对双方均有约束力。", 0, "official: 上国仲示范条款"),
    ("凡因本合同引起的或与本合同有关的任何争议，均应提交广州仲裁委员会仲裁。仲裁裁决是终局的，对双方均有约束力。", 0, "official: 广仲示范条款"),
    ("凡因本合同引起的或与本合同有关的任何争议，均应提交中国国际经济贸易仲裁委员会香港仲裁中心，按照申请仲裁时该会现行有效的仲裁规则进行仲裁。仲裁地为香港。仲裁裁决是终局的，对双方均有约束力。", 0, "official: 贸仲香港仲裁中心示范条款"),
    ("因本合同引起的或与本合同有关的任何争议，均应提交国际商会国际仲裁院，按照其仲裁规则进行仲裁，仲裁地为上海，仲裁语言为英语。", 0, "pattern: 龙利得案（[2013]民四他字第13号）认定有效的条款类型"),
    ("凡因本合同引起的争议，由厦门市仲裁机构仲裁解决。", 0, "pattern: 单一机构城市，依司法解释第六条视为约定厦门仲裁委员会"),
    ("因本合同发生的一切争议，双方应友好协商解决；协商不成的，任何一方均可提交哈尔滨仲裁委员会仲裁。", 0, "pattern: 协商不成后提交特定机构，'任何一方均可提交'是启动权而非选择权"),
    # ---- 病态条款 (label 1) ----
    ("因本合同发生的争议，由北京市的仲裁机构仲裁。", 1, "pattern: 多机构城市未指明具体机构（司法解释第六条）"),
    ("因本合同发生的争议，提交中国国际经济贸易仲裁委员会或上海仲裁委员会仲裁。", 1, "pattern: 约定两个机构（司法解释第五条）"),
    ("合同履行中发生争议，双方可以向仲裁委员会申请仲裁，也可以直接向人民法院提起诉讼。", 1, "pattern: 或裁或诉（司法解释第七条）"),
    ("因本合同产生的争议，由违约方所在地的仲裁委员会仲裁。", 1, "pattern: 条件性约定机构（违约方所在地）"),
    ("双方同意将争议提交仲裁，仲裁机构由双方届时另行协商确定。", 1, "pattern: 未选定仲裁机构（2025年修订仲裁法第二十七条、第二十九条）"),
    ("凡因本合同引起的争议，提交中国国际仲裁委员会仲裁。", 1, "pattern: 机构名称不准确，可能指贸仲也可能无法确定"),
    ("凡因本合同引起的争议，提交北京仲裁委员会仲裁；对裁决不服的，任何一方可在收到裁决后十五日内向北京市第四中级人民法院上诉。", 1, "pattern: 约定对裁决上诉，违反一裁终局（2025年修订仲裁法第十条）"),
    ("凡因本合同引起的争议，提交上海仲裁委员会仲裁，仲裁庭由两名仲裁员组成。", 1, "pattern: 偶数仲裁庭（2025年修订仲裁法第四十二条）"),
    ("关于本合同货款结算发生的争议，提交杭州仲裁委员会仲裁。", 1, "pattern: 仲裁范围仅限货款结算"),
    ("因本合同发生的争议，提交天津仲裁委员会仲裁；同时，双方均有权向合同签订地人民法院起诉。", 1, "pattern: 仲裁加法院起诉权，或裁或诉变体"),
    ("凡因本合同引起的争议，提交新加坡国际仲裁中心仲裁，但任何一方亦可向有管辖权的法院起诉。", 1, "pattern: 或裁或诉变体（亦可向法院起诉）"),
]
