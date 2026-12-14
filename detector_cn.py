# -*- coding: utf-8 -*-
"""
中国仲裁条款瑕疵检测引擎（Chinese Arbitration Clause Pathology Detector）
================================================================
本模块独立于英文检测引擎(detector.py)设计，规则依据中国仲裁法及
《最高人民法院关于适用〈中华人民共和国仲裁法〉若干问题的解释》
(法释〔2006〕7号，简称"仲裁法司法解释")相关条文，并结合公开检索到的
法院典型案例归纳。

核心法律依据：
  - 仲裁法司法解释第3条：仲裁机构名称不准确，但能确定具体仲裁机构的，
    应认定选定了仲裁机构（即：名称瑕疵不必然无效，需结合上下文判断）
  - 仲裁法司法解释第4条：仅约定仲裁规则、未约定仲裁机构的，视为
    未约定仲裁机构（但能通过规则推导出唯一机构的除外）
  - 仲裁法司法解释第5条：约定两个以上仲裁机构，且双方未能就选择
    达成一致的，仲裁协议无效
  - 仲裁法司法解释第6条：约定"由某地仲裁机构仲裁"，该地有两个以上
    仲裁机构且双方未能达成一致选择的，无效；尤其是"违约方/守约方
    所在地仲裁委员会"这类条件性约定，因仲裁前无法确定具体机构，
    实践中常被认定为约定不明而无效
  - 仲裁法司法解释第7条：约定"或裁或诉"（既可申请仲裁也可向法院
    起诉）的，仲裁协议无效——这是与英文规则中"conflicting mechanisms"
    类似但后果更严格的中国特有规则：英美法系下"或裁或诉"条款通常被
    认定为存在歧义需要法院解释，而中国法下直接规定无效

本引擎与英文引擎(detector.py)是两套独立的规则体系，刻意没有做逐条
"翻译"，因为两大法系对同一类瑕疵的法律后果并不相同（参见上面第7条
与英文 check_multi_tier_conflict 的对比），翻译规则会掩盖这一实质性
法律差异。
"""

import re
from dataclasses import dataclass, field
from typing import List


@dataclass
class FlagCN:
    category: str
    severity: str          # "high" | "medium" | "low"
    message: str
    matched_text: str = ""


@dataclass
class AnalysisResultCN:
    clause: str
    flags: List[FlagCN] = field(default_factory=list)

    @property
    def risk_score(self) -> int:
        weights = {"high": 3, "medium": 2, "low": 1}
        return sum(weights[f.severity] for f in self.flags)

    @property
    def risk_level(self) -> str:
        """整体风险等级取决于最严重的问题：只有"建议改进"类提示的条款
        （如机构示范条款）显示为低风险。"""
        severities = {f.severity for f in self.flags}
        if "high" in severities:
            return "高风险"
        elif "medium" in severities:
            return "中等风险"
        else:
            return "低风险"


# ---------------------------------------------------------------------------
# 已知中国及常见涉外仲裁机构名称库（用于检测机构名称是否可识别）
# ---------------------------------------------------------------------------
KNOWN_INSTITUTIONS_CN = [
    # 国家级/重点机构
    "中国国际经济贸易仲裁委员会", "贸仲", "贸仲委", "cietac",
    "中国国际经济贸易仲裁委员会上海分会", "中国国际经济贸易仲裁委员会华南分会",
    "中国国际经济贸易仲裁委员会南中国海仲裁中心", "中国国际经济贸易仲裁委员会西南分会",
    "中国国际经济贸易仲裁委员会香港仲裁中心", "贸仲香港仲裁中心",
    "中国国际经济贸易仲裁委员会浙江分会", "中国国际经济贸易仲裁委员会湖北分会",
    "中国国际经济贸易仲裁委员会福建分会", "中国国际经济贸易仲裁委员会天津国际经济金融仲裁中心",
    "北京仲裁委员会", "北京国际仲裁中心", "北京国际仲裁院", "北仲",
    "上海国际仲裁中心", "上海国际经济贸易仲裁委员会", "上海仲裁委员会",
    "深圳国际仲裁院", "华南国际经济贸易仲裁委员会", "深国仲",
    "深圳仲裁委员会", "粤港澳大湾区国际仲裁中心",
    "广州仲裁委员会", "广仲",
    "海南国际仲裁院", "海仲",
    "中国海事仲裁委员会", "海仲委",
    # 涉外常用机构
    "香港国际仲裁中心", "hkiac",
    "新加坡国际仲裁中心", "siac",
    "国际商会", "国际商会仲裁院", "国际商会国际仲裁院", "icc",
    "伦敦国际仲裁院", "lcia",
    # 二三线城市仲裁委员会（中国仲裁协会成员机构）
    "武汉仲裁委员会", "武汉",
    "成都仲裁委员会", "成都",
    "西安仲裁委员会", "西安",
    "杭州仲裁委员会", "杭州",
    "南京仲裁委员会", "南京",
    "重庆仲裁委员会", "重庆",
    "天津仲裁委员会", "天津",
    "济南仲裁委员会", "济南",
    "郑州仲裁委员会", "郑州",
    "长沙仲裁委员会", "长沙",
    "沈阳仲裁委员会", "沈阳",
    "宁波仲裁委员会", "宁波",
    "青岛仲裁委员会", "青岛",
    "苏州仲裁委员会", "苏州",
    "厦门仲裁委员会", "厦门",
    "福州仲裁委员会", "福州",
    "合肥仲裁委员会", "合肥",
    "石家庄仲裁委员会", "石家庄",
    "南昌仲裁委员会", "南昌",
    "哈尔滨仲裁委员会", "哈尔滨",
    "长春仲裁委员会", "长春",
    "太原仲裁委员会", "太原",
    "南宁仲裁委员会", "南宁",
    "贵阳仲裁委员会", "贵阳",
    "昆明仲裁委员会", "昆明",
    "乌鲁木齐仲裁委员会", "乌鲁木齐",
    "兰州仲裁委员会", "兰州",
    "银川仲裁委员会", "银川",
    "西宁仲裁委员会", "西宁",
    "呼和浩特仲裁委员会", "呼和浩特",
    "拉萨仲裁委员会", "拉萨",
    "海口仲裁委员会", "海口",
    "无锡仲裁委员会", "无锡",
    "大连仲裁委员会", "大连",
    "温州仲裁委员会", "温州",
    "东莞仲裁委员会", "东莞",
    "珠海仲裁委员会", "珠海",
    "佛山仲裁委员会", "佛山",
]

# 中国大陆主要城市及该地是否存在多家仲裁机构的简化映射
# （用于检测"某地仲裁委员会"这类约定是否可能因当地存在多家机构而不明确）
MULTI_INSTITUTION_CITIES = {
    "北京": ["北京仲裁委员会", "中国国际经济贸易仲裁委员会"],
    "上海": ["上海仲裁委员会", "上海国际经济贸易仲裁委员会", "上海国际仲裁中心"],
}


def _find_all(pattern, text, flags=0):
    return list(re.finditer(pattern, text, flags))


def check_arbitration_litigation_both(text: str) -> List[FlagCN]:
    """对应司法解释第7条：约定"或裁或诉"——既可仲裁又可诉讼，无效。
    这是中国法下后果最严重的一类瑕疵：不同于很多英美法域将类似表述
    解释为"存在歧义、需进一步解释"，中国法直接规定此类条款无效。"""
    flags = []
    has_arbitration = re.search(r"仲裁", text)
    if not has_arbitration:
        return flags

    # 常见"或裁或诉"表述模式——按真实合同措辞归纳
    patterns = [
        # 先仲裁后诉讼（标准写法，允许机构名带城市前缀如"北京仲裁委员会"）
        r"(可以|可)向?[^。，]{0,12}(仲裁机构|仲裁委员会)?申请仲裁.{0,20}也可(以)?向(人民法院|法院)起诉",
        # 先诉讼后仲裁
        r"(可以|可)向(人民法院|法院)起诉.{0,20}也可(以)?(向仲裁机构|向仲裁委员会|申请)?仲裁",
        # 既可…也可…（双向 + 提交仲裁机构变体）
        r"既可(以)?(提交)?[^。，]{0,10}仲裁.{0,15}也可(以)?(向.{0,10})?(诉讼|起诉)",
        r"既可(以)?(诉讼|起诉).{0,15}也可(以)?仲裁",
        # "仲裁或诉讼"/"诉讼或仲裁"直接并列
        r"仲裁或(者)?(诉讼|起诉|向.{0,6}法院)",
        r"(诉讼|起诉|向.{0,6}法院)或(者)?仲裁",
        # 申请仲裁或向法院起诉
        r"申请仲裁或(者)?向.{0,15}(人民法院|法院)起诉",
        # "交由法院或仲裁委"/"交由仲裁委或法院"句式（真实合同常见）
        r"(交由|提交|交).{0,10}(人民法院|法院).{0,5}或.{0,15}(仲裁委|仲裁院|仲裁机构|仲裁中心)",
        r"(交由|提交|交).{0,10}(仲裁委|仲裁院|仲裁机构|仲裁中心).{0,5}或.{0,15}(人民法院|法院)",
        # "或向法院起诉"附加在仲裁条款后
        r"仲裁.{0,30}或(者)?(向.{0,6})?(人民法院|法院)(起诉|提起诉讼|管辖)",
        # "守约方可向…仲裁或向…法院提起诉讼"（真实判例措辞）
        r"(仲裁|仲裁委|仲裁院).{0,10}或(者)?.{0,10}(人民法院|法院).{0,10}(起诉|诉讼|提起)",
        # "亦可向…人民法院提起诉讼/起诉"——"亦可"变体（真实合同高频）
        r"仲裁.{0,25}亦可(以)?向?[^。]{0,20}(人民法院|法院)(提起诉讼|起诉)",
        # "亦可以诉讼方式解决"
        r"仲裁.{0,25}亦可(以)?(以)?诉讼(方式)?(解决)?",
        # "也可向…法院起诉"——不带"申请仲裁"动词的前半句（如"可提交X仲裁委仲裁，也可向Y法院起诉"）
        r"仲裁.{0,30}也可(以)?向[^。]{0,20}(人民法院|法院)(提起)?(诉讼|起诉)",
        # "同时，双方均有权向…法院起诉"
        r"仲裁[^。]{0,40}(均有权|有权|可以|可)[^。]{0,4}向[^。]{0,20}(人民法院|法院)(提起)?(诉讼|起诉)",
        # "亦可由…提起诉讼"
        r"仲裁.{0,25}亦可(以)?由[^。]{0,15}提起诉讼",
        # "保留向法院起诉的权利"——仲裁条款附加诉权保留
        r"仲裁.{0,40}保留向?(人民法院|法院)?(提起诉讼|起诉)(的权利)?",
        # "同时同意…法院…管辖"——仲裁与法院管辖并存约定
        r"仲裁.{0,40}同时同意[^。]{0,15}(人民法院|法院)[^。]{0,10}管辖",
    ]

    for p in patterns:
        m = re.search(p, text)
        if m:
            flags.append(FlagCN(
                category="或裁或诉",
                severity="high",
                message=(
                    "条款同时约定了仲裁和诉讼。依司法解释第七条，此类约定的仲裁协议无效，"
                    "除非一方申请仲裁后，另一方未在首次开庭前提出异议。建议删除诉讼选项，"
                    "只保留仲裁。"
                ),
                matched_text=m.group(0),
            ))
            break  # 同一类问题只报一次
    return flags


def check_only_rules_no_institution(text: str) -> List[FlagCN]:
    """对应司法解释第4条：仅约定仲裁规则，未约定仲裁机构的，视为
    未约定仲裁机构（除非按约定规则能推导出唯一机构）。

    注意：以下表述不属于此类瑕疵，应豁免：
    - "提交XX仲裁委员会，按照该会仲裁规则"——"该会"是对前文机构的回指
    - "提交XX仲裁委员会，依照该会现行有效的仲裁规则"——同上
    这类表述已明确约定了机构，"该会规则"仅是对规则来源的说明。
    """
    flags = []
    has_arbitration = re.search(r"仲裁", text)
    if not has_arbitration:
        return flags

    # 豁免1：含"该会仲裁规则"/"该院仲裁规则"等回指表述，说明已约定了机构
    has_pronoun_reference = re.search(r"该(会|院|中心|委员会)(现行有效的)?仲裁规则", text)
    if has_pronoun_reference:
        return flags

    # 豁免2：检测是否提及"提交/由XX机构管理"这种明确指定管理机构的表述
    # 扩展为匹配"仲裁委员会"结尾的任意机构名，不仅限于已知机构列表
    has_administering_institution = re.search(
        r"(提交|提请|由)[^。，,]{0,15}"
        r"(仲裁委员会|仲裁院|仲裁中心|仲裁庭)"
        r"[^。]{0,15}(仲裁|管理|受理|按照|依照)",
        text,
    )
    if has_administering_institution:
        return flags

    # 检测是否仅提及"规则"而无明确管理机构
    mentions_rules_only = re.search(
        r"(根据|依照|依据|按照|适用).{0,20}仲裁规则|(根据|依照|依据|按照|适用)[^。，]{0,20}规则[^。，]{0,6}仲裁", text
    )
    if mentions_rules_only:
        # 贸仲、北仲等国内机构的规则明文规定"约定适用本规则但未约定仲裁机构的，
        # 视为同意提交本会仲裁"，按司法解释第四条但书能确定机构，风险较低
        deeming_rules = re.search(r"(贸仲|中国国际经济贸易仲裁委员会|北仲|北京仲裁委员会|上海国际仲裁中心|深圳国际仲裁院)[^。，]{0,6}(仲裁)?规则", text)
        if deeming_rules:
            flags.append(FlagCN(
                category="仅约定仲裁规则未约定机构",
                severity="medium",
                message=(
                    "条款只约定了“%s”，没有写明由该机构仲裁。该机构的规则规定，约定适"
                    "用其规则即视为提交该机构仲裁，依司法解释第四条一般可以确定机构，但仍"
                    "可能引发管辖异议。建议写明“提交××仲裁委员会，按照其仲裁规则仲裁”"
                    "。"
                    % deeming_rules.group(0)
                ),
                matched_text=mentions_rules_only.group(0),
            ))
            return flags
        flags.append(FlagCN(
            category="仅约定仲裁规则未约定机构",
            severity="high",
            message=(
                "条款只约定了仲裁规则（“%s”），没有约定仲裁机构。依司法解释第四条"
                "，仅约定规则的视为未约定机构，除非能据此确定机构或另行达成补充协议。"
                "最高人民法院曾认定“ICC Rules, Shanghai shal"
                "l apply”无效（旭普林案）。建议写明具体仲裁机构。"
                % mentions_rules_only.group(0)
            ),
            matched_text=mentions_rules_only.group(0),
        ))
    return flags


def check_vague_institution_by_location(text: str) -> List[FlagCN]:
    """对应司法解释第6条：约定"由某地仲裁机构仲裁"，该地有两个以上
    仲裁机构且双方未能达成一致的，无效。重点检测两类高风险表述：
    1. 条件性表述（"违约方所在地""守约方所在地"）——仲裁前无法确定具体地点
    2. 提及多机构城市但未指明具体机构名称
    """
    flags = []
    # 条件性表述：违约方/守约方所在地仲裁委员会
    conditional_pattern = re.search(
        r"(违约方|守约方|被告|原告|对方)(所在地|住所地)?.{0,6}(当地)?仲裁(委员会|机构)",
        text,
    )
    if conditional_pattern:
        flags.append(FlagCN(
            category="条件性约定仲裁机构",
            severity="high",
            message=(
                "条款以“%s”确定仲裁机构。谁是违约方或守约方要等案件审理后才能确定，因此签"
                "约时和申请仲裁时都无法确定具体机构，属于约定不明确，存在仲裁协议无效"
                "的风险。建议直接写明机构名称。"
                % conditional_pattern.group(0)
            ),
            matched_text=conditional_pattern.group(0),
        ))

    # 提及多机构城市但未指明具体机构
    for city, institutions in MULTI_INSTITUTION_CITIES.items():
        city_only_pattern = re.search(
            r"由%s(市)?(的)?仲裁(委员会|机构)(仲裁|解决|管辖)" % city, text
        )
        has_specific_institution = any(inst in text for inst in institutions)
        if city_only_pattern and not has_specific_institution:
            flags.append(FlagCN(
                category="地名+仲裁机构表述不明确",
                severity="medium",
                message=(
                    "条款约定由“%s”的仲裁机构仲裁，但%s有两家以上仲裁机构（如%s）"
                    "。依司法解释第六条，当事人需协议选择其中一家，不能达成一致的，仲裁协"
                    "议无效。建议写明机构全称。"
                    % (city, city, "、".join(institutions[:2]))
                ),
                matched_text=city_only_pattern.group(0),
            ))
    return flags


def check_multiple_institutions(text: str) -> List[FlagCN]:
    """对应司法解释第5条：约定两个以上仲裁机构，且当事人不能就选择
    达成一致的，仲裁协议无效。"""
    flags = []
    # 去重同一机构的不同别名（简单按机构全称分组，避免"贸仲"和"中国国际经济贸易仲裁委员会"被算作两个不同机构）
    canonical_groups = {
        "贸仲": ["中国国际经济贸易仲裁委员会", "贸仲", "贸仲委", "cietac"],
        "北仲": ["北京仲裁委员会", "北京国际仲裁中心", "北京国际仲裁院", "北仲"],
        "上仲": ["上海仲裁委员会"],
        "上国仲": ["上海国际经济贸易仲裁委员会", "上海国际仲裁中心"],
        "深国仲": ["深圳国际仲裁院", "华南国际经济贸易仲裁委员会", "深国仲", "深圳仲裁委员会", "粤港澳大湾区国际仲裁中心"],
        "广仲": ["广州仲裁委员会", "广仲"],
        "海仲院": ["海南国际仲裁院", "海仲"],
        "hkiac": ["香港国际仲裁中心", "hkiac"],
        "siac": ["新加坡国际仲裁中心", "siac"],
        "icc": ["国际商会", "国际商会仲裁院", "国际商会国际仲裁院", "icc"],
        "lcia": ["伦敦国际仲裁院", "lcia"],
    }
    # 简称可能是其他机构全称的一部分（"上海仲裁委员会"含"海仲"，
    # "湖北仲裁委员会"含"北仲"），匹配简称前先去掉全称。
    stripped = text
    for full in sorted({a for v in canonical_groups.values() for a in v if len(a) > 3}, key=len, reverse=True):
        stripped = stripped.replace(full, "〔%s〕" % full)
    stripped = re.sub(r"[\u4e00-\u9fa5]+仲裁委员会", "〔〕", stripped)
    # Full names for display; listed in a fixed order.
    display_names = {
        "贸仲": "中国国际经济贸易仲裁委员会", "北仲": "北京仲裁委员会", "上仲": "上海仲裁委员会",
        "上国仲": "上海国际仲裁中心", "深国仲": "深圳国际仲裁院", "广仲": "广州仲裁委员会",
        "海仲院": "海南国际仲裁院", "hkiac": "香港国际仲裁中心", "siac": "新加坡国际仲裁中心",
        "icc": "国际商会国际仲裁院", "lcia": "伦敦国际仲裁院",
    }
    distinct_institutions = [
        display_names[canonical] for canonical, aliases in canonical_groups.items()
        if any((a in text) if len(a) > 3 else (a in stripped) for a in aliases)
    ]

    # Names outside the list above still count: "甲仲裁委员会或乙仲裁委员会".
    joined = re.search(
        r"([\u4e00-\u9fa5]{2,20}?(?:仲裁委员会|仲裁中心|仲裁院))(?:或者|或|、)([\u4e00-\u9fa5]{2,20}?(?:仲裁委员会|仲裁中心|仲裁院))",
        text,
    )
    if joined and len(distinct_institutions) < 2:
        names = [re.sub(r"^(均应|均可|可以|应当|均|应|可)?(提交给|提交|提请|交由|递交|由|向)", "", n) for n in joined.groups()]
        if names[0] != names[1]:
            distinct_institutions = list(dict.fromkeys(distinct_institutions + names))
    if len(distinct_institutions) >= 2:
        has_selection_mechanism = re.search(
            r"(协议选择|由申请人选择|由提起仲裁一方选择|任择其一)", text
        )
        if not has_selection_mechanism:
            flags.append(FlagCN(
                category="约定两个以上仲裁机构",
                severity="high",
                message=(
                    "条款出现了%d个仲裁机构（%s），没有约定如何选择。依司法解释第五条"
                    "，当事人不能就选择哪一家达成一致的，仲裁协议无效。建议只保留一家。"
                    % (len(distinct_institutions), "、".join(distinct_institutions))
                ),
            ))
    return flags


def check_institution_name_typo(text: str) -> List[FlagCN]:
    """对应司法解释第3条：机构名称不准确但能确定具体机构的，仍认定
    选定了仲裁机构（这是一条"容错"规则）。本检测的目的不是简单判断
    "名称是否完全匹配"，而是识别名称偏离已知机构名称较大、可能导致
    无法确定具体机构的情形（区别于轻微的简称/笔误）。

    注意：符合"[城市名]+仲裁委员会"格式的表述一律视为合法
    （中国200多家仲裁机构绝大多数以城市命名），仅对包含虚构机构类型
    名称（如"仲裁联合会""仲裁总会"）的情形报警。
    """
    flags = []
    # 查找形如"XX仲裁委员会/中心/院"等的表述
    candidates = _find_all(
        r"([\u4e00-\u9fa5]{2,20}(仲裁委员会|仲裁中心|仲裁院|仲裁庭|仲裁局|仲裁联合会|仲裁协会|仲裁总会|仲裁机构))", text
    )
    # 跳过"当地/对方/守约方/违约方所在地仲裁委员会"这类条件性/泛指表述
    skip_prefixes = ("当地", "对方", "守约方", "违约方", "原告", "被告", "具体", "届时")
    # 以区域、行业或"国际/全国"等词命名的"仲裁委员会"并非依法以设区的市命名的
    # 仲裁委员会（仲裁法第十三条），名称库中又找不到时需提示核实
    non_city_words = ("华中", "华东", "华北", "华南", "华西", "西南", "西北", "东北", "中部", "长三角",
                      "珠三角", "经贸", "商事", "贸易", "中华", "全国", "亚太", "环球", "国际", "联合")
    # 境外并无名为"XX仲裁委员会"的常设机构，常是对香港国际仲裁中心等机构的误写
    foreign_places = ("香港", "新加坡", "伦敦", "纽约", "巴黎", "日内瓦", "斯德哥尔摩", "首尔", "东京", "澳门")
    # 合法后缀：带这些后缀的标准机构名不触发告警
    standard_suffixes = ("仲裁委员会", "仲裁中心", "仲裁院")
    # 可疑后缀：这些后缀不是正式机构类型，高度可能是虚构机构
    suspicious_suffixes = ("仲裁联合会", "仲裁协会", "仲裁总会", "仲裁局")

    for m in candidates:
        # "甲仲裁委员会或乙仲裁委员会" is two names; judge the last one here
        # (two institutions are handled by check_multiple_institutions).
        name = re.split(r"或者|或|和|及|与|、", m.group(1))[-1]
        name = re.sub(r"^(均应|均可|可以|应当|均|应|可)?(提交给|提交|提请|交由|递交|由|向|将争议提交)", "", name)
        suffix = m.group(2)
        if len(name) <= len(suffix):
            continue

        if any(name.startswith(p) for p in skip_prefixes) or "当地" in name:
            continue
        # "由武汉市仲裁机构仲裁"：该地只有一家仲裁机构时，依司法解释第六条视为
        # 约定了该机构，不属于名称无法识别（多机构城市由另一条规则处理）
        if suffix == "仲裁机构" and re.match(r"^(由|提交|向)?[\u4e00-\u9fa5]{2,4}?(市)?(的)?仲裁机构$", name):
            continue

        # 可疑后缀直接报警（这类机构类型在中国官方认可机构中不存在）
        if suffix in suspicious_suffixes:
            flags.append(FlagCN(
                category="仲裁机构名称无法识别",
                severity="medium",
                message=(
                    "“%s”的名称（“%s”）不是中国仲裁机构通常使用的名称，中国仲裁机"
                    "构一般称“仲裁委员会”“仲裁中心”或“仲裁院”。建议核实该机构是否依"
                    "法登记，并写明准确全称。"
                    % (name, suffix)
                ),
                matched_text=name,
            ))
            continue

        # 标准后缀：检查名称是否在已知机构库中可识别
        recognized = any(
            name in known or known in name or _name_overlap(name, known) >= 0.5
            for known in KNOWN_INSTITUTIONS_CN
            if any(s in known for s in standard_suffixes)
        )
        # 额外豁免：符合"XX仲裁委员会"标准格式（城市名+仲裁委员会）
        # 中国所有正式仲裁机构均可以此格式命名，不要求逐一列举
        prefix = name[: -len(suffix)]
        if any(prefix.startswith(fp) for fp in foreign_places) and suffix == "仲裁委员会":
            flags.append(FlagCN(
                category="仲裁机构名称不准确",
                severity="medium",
                message=(
                    "境外没有名为“%s”的常设仲裁机构，通常的名称是“国际仲裁中心”，如"
                    "香港国际仲裁中心。依司法解释第三条，名称不准确但能确定具体机构的仍然"
                    "有效，能否确定由法院判断。建议改为准确全称。"
                    % name
                ),
                matched_text=name,
            ))
            continue
        if recognized and any(w in prefix for w in non_city_words) and not any(
            name == known or name in known for known in KNOWN_INSTITUTIONS_CN
        ):
            recognized = False  # 字面相似（如"华中经贸"与"经济贸易"）不足以确定具体机构
        if not recognized and suffix == "仲裁委员会" and not any(w in prefix for w in non_city_words):
            recognized = True  # 按司法解释第3条容错原则，能确定城市即视为可识别

        if not recognized:
            flags.append(FlagCN(
                category="仲裁机构名称无法识别",
                severity="medium",
                message=(
                    "“%s”与已知仲裁机构的名称都不匹配。依司法解释第三条，名称不准确但"
                    "能确定具体机构的仍然有效；无法确定的，仲裁协议可能无效。建议核实并写"
                    "明准确全称。"
                    % name
                ),
                matched_text=name,
            ))
    return flags


def _name_overlap(a: str, b: str) -> float:
    """简单的字符重叠率计算，用于辅助判断机构名称是否大致匹配。"""
    set_a, set_b = set(a), set(b)
    if not set_a or not set_b:
        return 0.0
    return len(set_a & set_b) / len(set_a | set_b)


def check_missing_seat_or_language(text: str) -> List[FlagCN]:
    """涉外仲裁中，仲裁地（影响程序法适用）和仲裁语言常被忽略，
    尤其在中国企业自行起草的英文/双语合同中较为常见。

    已明确指定具体仲裁机构的条款（如贸仲、北仲示范条款），未约定仲裁地
    不影响条款效力：国内仲裁实践中通常以该机构所在地为仲裁地；涉外仲裁
    依2026年3月1日施行的新《仲裁法》第八十一条，按约定的仲裁规则确定，
    规则没有规定的由仲裁庭确定。此时仅作"建议改进"提示。"""
    flags = []
    has_arbitration = re.search(r"仲裁", text)
    has_seat = re.search(
        r"(仲裁地(点)?(为|是|应为|应在|设在))|(在[\u4e00-\u9fa5]{2,8}(进行)?仲裁)|(仲裁地点在)",
        text,
    )
    if has_arbitration and not has_seat:
        names_specific_institution = any(
            inst in text for inst in KNOWN_INSTITUTIONS_CN
            if any(s in inst for s in ("仲裁委员会", "仲裁中心", "仲裁院"))
        )
        # "由厦门市仲裁机构仲裁"：该地只有一家机构时视为约定了该机构（司法解释第六条）
        city_institution = re.search(r"(?:由|提交|向|交由)([\u4e00-\u9fa5]{2,4}?)市?的?仲裁(机构|委员会)", text)
        if city_institution and city_institution.group(1) not in MULTI_INSTITUTION_CITIES \
                and city_institution.group(1) in KNOWN_INSTITUTIONS_CN:
            names_specific_institution = True
        if names_specific_institution:
            flags.append(FlagCN(
                category="未约定仲裁地",
                severity="low",
                message=(
                    "条款没有约定仲裁地。条款已指定具体仲裁机构，因此仍可执行：国内仲裁通"
                    "常以机构所在地为仲裁地；涉外仲裁依《仲裁法》第八十一条，按仲裁规则确"
                    "定，规则没有规定的由仲裁庭确定。涉外合同建议写明，如“仲裁地为北京”"
                    "。"
                ),
            ))
        else:
            flags.append(FlagCN(
                category="未约定仲裁地",
                severity="medium",
                message=(
                    "条款没有约定仲裁地，也没有指定可以据以确定仲裁地的仲裁机构。仲裁地决"
                    "定适用的程序法和由哪个法院监督仲裁。建议写明，如“仲裁地为北京”。"
                ),
            ))
    return flags


def check_scope_ambiguity(text: str) -> List[FlagCN]:
    """检测争议解决范围是否使用了标准的概括性表述。范围过窄或表述
    模糊可能导致部分争议被认定不属于仲裁协议约定范围。"""
    flags = []
    broad_scope = re.search(
        r"(因|与|凡因)([\u4e00-\u9fa5]{0,4})?(本合同|本协议)[^。]{0,25}(引起|发生|产生)(的)?[^。]{0,15}(一切|任何|所有)(争议|纠纷)",
        text,
    )
    if not broad_scope:
        flags.append(FlagCN(
            category="争议范围表述模糊",
            severity="low",
            message=(
                "条款没有使用常见的概括性表述，如“因本合同引起的或与本合同有关的任何"
                "争议”。范围不清时，一方可能主张某项争议不在仲裁范围内。"
            ),
        ))
    return flags


def check_institution_left_open(text: str) -> List[FlagCN]:
    """仲裁法第二十七条、第二十九条：仲裁协议应当有选定的仲裁委员会；对仲裁
    委员会没有约定或者约定不明确的，当事人可以补充协议，达不成补充协议的，
    仲裁协议无效。"""
    m = re.search(
        r"(仲裁机构|仲裁委员会)[^。]{0,15}(另行|届时|再行|事后)[^。]{0,4}(协商|约定|签订|确定|商定)"
        r"|(具体|届时)[^。]{0,4}仲裁机构[^。]{0,10}(另行|协商|约定|确定)",
        text,
    )
    if not m:
        return []
    return [FlagCN(
        category="未约定仲裁机构",
        severity="high",
        message=(
            "条款同意仲裁，但仲裁机构留待以后约定。依《仲裁法》第二十七条、第二十"
            "九条，仲裁协议应当有选定的仲裁机构，达不成补充协议的，仲裁协议无效。"
            "建议签约时写明机构。"
        ),
        matched_text=m.group(0),
    )]


def check_narrow_scope(text: str) -> List[FlagCN]:
    """仲裁范围只覆盖某一类事项（如价款、质量、交货期）时，其他争议不在
    仲裁协议范围内，需另行诉讼，同一合同的纠纷可能被拆分到两个程序。"""
    m = re.search(
        r"关于[^。，]{0,12}(价款|货款|付款|支付|质量|交货|交付|工期|保修|结算)[^。，]{0,8}(争议|纠纷|异议)"
        r"|(如|若)?对[^。，]{0,10}(质量|价款|货款|交货|结算)[^。，]{0,6}(异议|争议|纠纷)"
        r"|(价款|货款|付款|质量|交货|结算)(支付)?(争议|纠纷)",
        text,
    )
    if not m:
        return []
    return [FlagCN(
        category="争议范围过窄",
        severity="medium",
        message=(
            "条款只把“%s”交付仲裁。其他争议，如合同效力、解除和违约赔偿，不在"
            "仲裁范围内，可能要另行诉讼。建议改为“因本合同引起的或与本合同有关的"
            "任何争议”。"
            % m.group(0)
        ),
        matched_text=m.group(0),
    )]


def check_award_and_tribunal_terms(text: str) -> List[FlagCN]:
    """违反一裁终局、仲裁庭组成或仲裁独立性的约定，可能导致条款部分无效
    或裁决被撤销、不予执行。"""
    flags = []
    if not re.search(r"仲裁", text):
        return flags
    m = re.search(r"(上诉|重新审理|再审|复议)", text)
    if m and re.search(r"裁决", text):
        flags.append(FlagCN(
            category="违反一裁终局",
            severity="high",
            message=(
                "条款允许对裁决上诉、复议或重新审理。《仲裁法》第十条规定仲裁实行一裁"
                "终局，此类约定无效。法院对裁决的监督仅限于撤销和不予执行程序。"
            ),
            matched_text=m.group(0),
        ))
    m = re.search(r"裁决[^。]{0,20}(须|需|应|应当)?经[^。]{0,20}(核准|批准|审核|确认|同意)[^。]{0,8}(后|方)", text)
    if m:
        flags.append(FlagCN(
            category="裁决生效附加条件",
            severity="high",
            message=(
                "条款要求裁决经第三方核准后才生效。依《仲裁法》第七十条，裁决书自作出"
                "之日起发生法律效力，此类约定与法律规定不符，可能引发裁决效力争议。"
            ),
            matched_text=m.group(0),
        ))
    m = re.search(r"仲裁员[^。]{0,8}(由|经)[^。]{0,10}(政府|主管部门|行政机关|主管机关)[^。]{0,6}(指定|任命|选定)", text)
    if m:
        flags.append(FlagCN(
            category="仲裁庭组成违反法定程序",
            severity="high",
            message=(
                "条款约定仲裁员由行政机关指定。《仲裁法》第九条规定仲裁不受行政机关干"
                "涉；按此组成的仲裁庭作出的裁决，可能依第七十一条以仲裁庭组成违反法定"
                "程序被撤销。"
            ),
            matched_text=m.group(0),
        ))
    m = re.search(r"(两|二|2|四|4)\s*名仲裁员", text)
    if m:
        flags.append(FlagCN(
            category="仲裁庭人数为偶数",
            severity="medium",
            message=(
                "条款约定偶数名仲裁员。《仲裁法》第四十二条规定仲裁庭由三名或一名仲裁"
                "员组成，偶数仲裁庭还可能因意见相持无法作出裁决。建议约定一名或三名。"
            ),
            matched_text=m.group(0),
        ))
    m = re.search(r"(\d+)\s*(日|天)内[^。]{0,6}(作出|做出)?裁决|裁决[^。]{0,10}(\d+)\s*(日|天)内", text)
    if m:
        days = int(m.group(1) or m.group(4))
        if days <= 90:
            flags.append(FlagCN(
                category="裁决期限过短",
                severity="medium",
                message=(
                    "条款要求在%d日内作出裁决，短于主要仲裁机构规则通常的审理期限。超期"
                    "作出的裁决可能被以违反约定程序为由申请撤销。建议适用仲裁规则规定的期"
                    "限。"
                    % days
                ),
                matched_text=m.group(0),
            ))
    m = re.search(r"(除|但)[^。]{0,25}(纠纷|争议)[^。]{0,4}(外|除外|应|须|由)[^。]{0,15}(法院|诉讼)?", text)
    if m and ("法院" in m.group(0) or "外" in m.group(0)):
        if re.search(r"仲裁协议(的)?效力", m.group(0)):
            flags.append(FlagCN(
                category="仲裁协议效力争议交由法院",
                severity="low",
                message=(
                    "条款约定仲裁协议效力争议由法院决定。《仲裁法》第三十一条允许当事人请"
                    "求法院裁定，此约定有效，但效力问题须先经法院程序，可能延缓仲裁。"
                ),
                matched_text=m.group(0),
            ))
        else:
            flags.append(FlagCN(
                category="部分争议排除在仲裁之外",
                severity="medium",
                message=(
                    "条款把部分争议排除在仲裁之外。此类约定有效，但一项纠纷同时涉及两类事"
                    "项时，容易先就管辖发生争议，甚至仲裁和诉讼并行。建议明确排除范围及混"
                    "合争议的处理方式。"
                ),
                matched_text=m.group(0),
            ))
    return flags


ALL_CHECKS_CN = [
    check_arbitration_litigation_both,
    check_only_rules_no_institution,
    check_vague_institution_by_location,
    check_multiple_institutions,
    check_institution_name_typo,
    check_missing_seat_or_language,
    check_scope_ambiguity,
    check_institution_left_open,
    check_narrow_scope,
    check_award_and_tribunal_terms,
]


def analyze_clause_cn(text: str) -> AnalysisResultCN:
    """对中文仲裁条款运行全部检测规则，返回结构化结果。"""
    result = AnalysisResultCN(clause=text)
    for check in ALL_CHECKS_CN:
        result.flags.extend(check(text))
    return result
