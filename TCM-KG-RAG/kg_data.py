# -*- coding: utf-8 -*-
"""
中医药知识图谱数据（手工整理版）
数据来源：《伤寒论》《金匮要略》原方，参照《方剂学》（新世纪教材）与原文条文整理。
本体设计参照 ISO/TS 17938 中医药学语言系统语义网络框架，
以“病-证-症-治-方-药”为关系主线（对应参考论文的“病-证-症-因-治-药”主线）。

实体类型：疾病 / 证型 / 症状 / 脉象 / 治法治则 / 方剂 / 中药 / 篇章
关系类型：病证关系 / 表现 / 脉象是 / 治法治则是 / 代表方是 / 中药组成是 / 出自
"""

# 实体类型常量
T_DISEASE = "疾病"
T_SYNDROME = "证型"
T_SYMPTOM = "症状"
T_PULSE = "脉象"
T_TREAT = "治法治则"
T_FORMULA = "方剂"
T_HERB = "中药"
T_CHAPTER = "篇章"

# 关系类型常量
R_DISEASE_SYNDROME = "病证关系"      # 疾病 -> 证型
R_SYMPTOM = "表现"                  # 证型 -> 症状
R_PULSE = "脉象是"                  # 证型 -> 脉象
R_TREAT = "治法治则是"              # 证型 -> 治法治则
R_FORMULA = "代表方是"              # 治法治则 -> 方剂
R_HERB = "中药组成是"               # 方剂 -> 中药
R_CHAPTER = "出自"                  # 方剂 -> 篇章

# ---------------------------------------------------------------------------
# 方剂主数据。
# 字段：
#   name      方剂名
#   source    出自篇章
#   treat     治法治则
#   syndrome  主治证型
#   symptoms  该证型的临床表现（症状实体）
#   pulses    该证型的脉象（可为空）
#   diseases  该证型所属疾病（可多个，用于体现图谱多跳关联）
#   herbs     方剂组成（中药实体）
# ---------------------------------------------------------------------------
FANGJI = [
    # ---------------- 太阳病篇 ----------------
    dict(name="桂枝汤", source="伤寒论·辨太阳病脉证并治", treat="解肌发表，调和营卫",
         syndrome="太阳中风证", symptoms=["发热", "汗出", "恶风寒", "头痛", "鼻鸣", "干呕"],
         pulses=["脉浮缓"], diseases=["太阳病"],
         herbs=["桂枝", "芍药", "生姜", "大枣", "炙甘草"]),
    dict(name="麻黄汤", source="伤寒论·辨太阳病脉证并治", treat="发汗解表，宣肺平喘",
         syndrome="太阳伤寒证", symptoms=["恶寒", "发热", "无汗", "身疼痛", "气喘"],
         pulses=["脉浮紧"], diseases=["太阳病"],
         herbs=["麻黄", "桂枝", "杏仁", "炙甘草"]),
    dict(name="葛根汤", source="伤寒论·辨太阳病脉证并治", treat="发汗解表，升津舒筋",
         syndrome="太阳伤寒兼项背强证", symptoms=["恶寒", "发热", "无汗", "项背强几几"],
         pulses=["脉浮紧"], diseases=["太阳病"],
         herbs=["葛根", "麻黄", "桂枝", "芍药", "生姜", "大枣", "炙甘草"]),
    dict(name="麻黄杏仁甘草石膏汤", source="伤寒论·辨太阳病脉证并治", treat="清热宣肺平喘",
         syndrome="邪热壅肺证", symptoms=["汗出而喘", "发热", "口渴"],
         pulses=[], diseases=["太阳病"],
         herbs=["麻黄", "杏仁", "炙甘草", "石膏"]),
    dict(name="五苓散", source="伤寒论·辨太阳病脉证并治", treat="化气行水",
         syndrome="太阳蓄水证", symptoms=["小便不利", "烦渴欲饮", "水入则吐", "发热"],
         pulses=[], diseases=["太阳病"],
         herbs=["猪苓", "泽泻", "白术", "茯苓", "桂枝"]),
    dict(name="桃核承气汤", source="伤寒论·辨太阳病脉证并治", treat="破血下瘀",
         syndrome="太阳蓄血证", symptoms=["少腹急结", "其人如狂", "小便自利"],
         pulses=[], diseases=["太阳病"],
         herbs=["桃仁", "大黄", "桂枝", "炙甘草", "芒硝"]),
    dict(name="芍药甘草汤", source="伤寒论·辨太阳病脉证并治", treat="酸甘化阴，缓急止痛",
         syndrome="筋脉挛急证", symptoms=["脚挛急", "小腿转筋"],
         pulses=[], diseases=["太阳病"],
         herbs=["芍药", "炙甘草"]),
    dict(name="小建中汤", source="伤寒论·辨太阳病脉证并治", treat="温中补虚，和里缓急",
         syndrome="中焦虚寒证", symptoms=["腹痛", "喜温喜按", "心悸", "面色无华"],
         pulses=["脉弦涩"], diseases=["虚劳病", "太阴病"],
         herbs=["桂枝", "芍药", "生姜", "大枣", "炙甘草", "胶饴"]),
    dict(name="苓桂术甘汤", source="伤寒论·辨太阳病脉证并治", treat="温阳化饮",
         syndrome="水饮内停证", symptoms=["心下逆满", "气上冲胸", "头眩"],
         pulses=["脉沉紧"], diseases=["痰饮病"],
         herbs=["茯苓", "桂枝", "白术", "炙甘草"]),
    dict(name="半夏泻心汤", source="伤寒论·辨太阳病脉证并治", treat="辛开苦降，消痞散结",
         syndrome="寒热错杂痞证", symptoms=["心下痞满", "呕逆", "肠鸣下利"],
         pulses=[], diseases=["太阳病"],
         herbs=["半夏", "黄芩", "黄连", "干姜", "人参", "大枣", "炙甘草"]),
    dict(name="炙甘草汤", source="伤寒论·辨太阳病脉证并治", treat="滋阴养血，通阳复脉",
         syndrome="心阴阳两虚证", symptoms=["心动悸", "面色无华", "气短"],
         pulses=["脉结代"], diseases=["少阴病"],
         herbs=["炙甘草", "生姜", "桂枝", "人参", "生地黄", "阿胶", "麦冬", "麻仁", "大枣"]),
    dict(name="栀子豉汤", source="伤寒论·辨太阳病脉证并治", treat="清宣郁热",
         syndrome="热郁胸膈证", symptoms=["虚烦不得眠", "心中懊憹", "反复颠倒"],
         pulses=[], diseases=["太阳病", "阳明病"],
         herbs=["栀子", "淡豆豉"]),
    dict(name="小柴胡汤", source="伤寒论·辨少阳病脉证并治", treat="和解少阳",
         syndrome="少阳证", symptoms=["往来寒热", "胸胁苦满", "心烦喜呕", "口苦", "咽干", "目眩", "默默不欲饮食"],
         pulses=["脉弦"], diseases=["少阳病"],
         herbs=["柴胡", "黄芩", "人参", "半夏", "生姜", "大枣", "炙甘草"]),
    dict(name="大柴胡汤", source="伤寒论·辨少阳病脉证并治", treat="和解少阳，内泻热结",
         syndrome="少阳阳明合病证", symptoms=["呕不止", "心下急", "郁郁微烦"],
         pulses=["脉弦"], diseases=["少阳病", "阳明病"],
         herbs=["柴胡", "黄芩", "芍药", "半夏", "生姜", "大枣", "枳实", "大黄"]),
    # ---------------- 阳明病篇 ----------------
    dict(name="白虎汤", source="伤寒论·辨阳明病脉证并治", treat="清热生津",
         syndrome="阳明经热证", symptoms=["身大热", "汗大出", "口大渴", "面赤"],
         pulses=["脉洪大"], diseases=["阳明病"],
         herbs=["石膏", "知母", "炙甘草", "粳米"]),
    dict(name="白虎加人参汤", source="伤寒论·辨阳明病脉证并治", treat="清热益气生津",
         syndrome="阳明热盛津伤证", symptoms=["大汗", "大渴", "烦渴不解"],
         pulses=["脉洪大"], diseases=["阳明病"],
         herbs=["石膏", "知母", "炙甘草", "粳米", "人参"]),
    dict(name="大承气汤", source="伤寒论·辨阳明病脉证并治", treat="峻下热结",
         syndrome="阳明腑实证", symptoms=["潮热", "谵语", "腹满硬痛", "不大便"],
         pulses=["脉沉实"], diseases=["阳明病"],
         herbs=["大黄", "芒硝", "厚朴", "枳实"]),
    dict(name="小承气汤", source="伤寒论·辨阳明病脉证并治", treat="轻下热结",
         syndrome="阳明腑实轻证", symptoms=["腹胀满", "潮热", "微烦"],
         pulses=[], diseases=["阳明病"],
         herbs=["大黄", "厚朴", "枳实"]),
    dict(name="调胃承气汤", source="伤寒论·辨阳明病脉证并治", treat="调胃通腑",
         syndrome="阳明燥实证", symptoms=["蒸蒸发热", "心烦", "腹胀满"],
         pulses=[], diseases=["阳明病"],
         herbs=["大黄", "芒硝", "炙甘草"]),
    dict(name="茵陈蒿汤", source="伤寒论·辨阳明病脉证并治", treat="清热利湿退黄",
         syndrome="阳明湿热发黄证", symptoms=["身目发黄", "小便不利", "腹微满", "口渴"],
         pulses=[], diseases=["阳明病", "黄疸病"],
         herbs=["茵陈", "栀子", "大黄"]),
    # ---------------- 太阴少阴厥阴篇 ----------------
    dict(name="理中丸", source="伤寒论·辨霍乱病脉证并治", treat="温中散寒，健脾益气",
         syndrome="太阴虚寒证", symptoms=["腹满时痛", "呕吐", "下利", "食不下", "不渴"],
         pulses=["脉沉迟"], diseases=["太阴病"],
         herbs=["人参", "干姜", "白术", "炙甘草"]),
    dict(name="四逆汤", source="伤寒论·辨少阴病脉证并治", treat="回阳救逆",
         syndrome="少阴寒化证", symptoms=["四肢厥逆", "下利清谷", "恶寒蜷卧"],
         pulses=["脉微细"], diseases=["少阴病"],
         herbs=["附子", "干姜", "炙甘草"]),
    dict(name="真武汤", source="伤寒论·辨少阴病脉证并治", treat="温阳利水",
         syndrome="少阴阳虚水泛证", symptoms=["心悸", "头眩", "身瞤动", "小便不利", "水肿"],
         pulses=[], diseases=["少阴病", "痰饮病"],
         herbs=["茯苓", "芍药", "生姜", "白术", "附子"]),
    dict(name="麻黄细辛附子汤", source="伤寒论·辨少阴病脉证并治", treat="温经解表",
         syndrome="太少两感证", symptoms=["发热", "恶寒", "无汗", "嗜睡"],
         pulses=["脉沉"], diseases=["少阴病", "太阳病"],
         herbs=["麻黄", "附子", "细辛"]),
    dict(name="黄连阿胶汤", source="伤寒论·辨少阴病脉证并治", treat="滋阴清热降火",
         syndrome="少阴热化证", symptoms=["心烦不得卧", "口燥咽干"],
         pulses=["脉细数"], diseases=["少阴病"],
         herbs=["黄连", "黄芩", "芍药", "阿胶", "鸡子黄"]),
    dict(name="猪苓汤", source="伤寒论·辨少阴病脉证并治", treat="育阴利水清热",
         syndrome="阴虚水热互结证", symptoms=["小便不利", "咳嗽", "呕吐", "口渴", "心烦不得眠"],
         pulses=[], diseases=["少阴病", "阳明病"],
         herbs=["猪苓", "茯苓", "泽泻", "阿胶", "滑石"]),
    dict(name="乌梅丸", source="伤寒论·辨厥阴病脉证并治", treat="温脏安蛔，寒热并调",
         syndrome="蛔厥证", symptoms=["手足厥冷", "吐蛔", "烦闷"],
         pulses=[], diseases=["厥阴病"],
         herbs=["乌梅", "细辛", "干姜", "黄连", "当归", "附子", "蜀椒", "桂枝", "人参", "黄柏"]),
    dict(name="当归四逆汤", source="伤寒论·辨厥阴病脉证并治", treat="养血通脉，温经散寒",
         syndrome="血虚寒厥证", symptoms=["手足厥寒"],
         pulses=["脉细欲绝"], diseases=["厥阴病"],
         herbs=["当归", "桂枝", "芍药", "细辛", "炙甘草", "通草", "大枣"]),
    # ---------------- 金匮要略 ----------------
    dict(name="肾气丸", source="金匮要略·血痹虚劳病脉证并治第六", treat="补肾助阳",
         syndrome="肾阳虚证", symptoms=["腰痛", "少腹拘急", "小便不利", "畏寒肢冷"],
         pulses=["脉沉细"], diseases=["虚劳病", "消渴病", "痰饮病"],
         herbs=["干地黄", "山药", "山茱萸", "泽泻", "茯苓", "牡丹皮", "桂枝", "附子"]),
    dict(name="酸枣仁汤", source="金匮要略·血痹虚劳病脉证并治第六", treat="养血安神，清热除烦",
         syndrome="肝血不足虚烦证", symptoms=["虚烦不得眠", "心悸", "盗汗", "头晕"],
         pulses=["脉弦细"], diseases=["虚劳病"],
         herbs=["酸枣仁", "知母", "茯苓", "川芎", "炙甘草"]),
    dict(name="桂枝茯苓丸", source="金匮要略·妇人妊娠病脉证并治第二十", treat="活血化瘀，消癥",
         syndrome="瘀阻胞宫证", symptoms=["妇人宿有癥块", "漏下不止", "腹痛"],
         pulses=["脉涩"], diseases=["妇人癥病"],
         herbs=["桂枝", "茯苓", "牡丹皮", "桃仁", "芍药"]),
    dict(name="当归芍药散", source="金匮要略·妇人妊娠病脉证并治第二十", treat="养血疏肝，健脾利湿",
         syndrome="肝脾不和证", symptoms=["妊娠腹痛", "小便不利", "下肢浮肿"],
         pulses=["脉弦"], diseases=["妇人癥病"],
         herbs=["当归", "芍药", "茯苓", "白术", "泽泻", "川芎"]),
    dict(name="小半夏汤", source="金匮要略·痰饮咳嗽病脉证并治第十二", treat="化痰散饮，和胃降逆",
         syndrome="支饮证", symptoms=["呕吐", "口不渴", "心下痞"],
         pulses=[], diseases=["痰饮病"],
         herbs=["半夏", "生姜"]),
    dict(name="葶苈大枣泻肺汤", source="金匮要略·肺痿肺痈咳嗽上气病脉证治第七", treat="泻肺行水，下气平喘",
         syndrome="支饮壅肺证", symptoms=["喘不得卧", "胸闷痰涌"],
         pulses=[], diseases=["肺痈", "痰饮病"],
         herbs=["葶苈", "大枣"]),
]

# ---------------------------------------------------------------------------
# 由方剂主数据自动展开为三元组列表 (头实体, 头类型, 关系, 尾实体, 尾类型)
# ---------------------------------------------------------------------------
def build_triples():
    triples = []
    for f in FANGJI:
        syn, dis, tre = f["syndrome"], f["diseases"], f["treat"]
        triples.append((f["name"], T_FORMULA, R_CHAPTER, f["source"], T_CHAPTER))
        triples.append((f["name"], T_FORMULA, R_HERB, f["herbs"], T_HERB))  # herbs 列表在 add 时展开
        triples.append((syn, T_SYNDROME, R_TREAT, tre, T_TREAT))
        triples.append((tre, T_TREAT, R_FORMULA, f["name"], T_FORMULA))
        for s in f["symptoms"]:
            triples.append((syn, T_SYNDROME, R_SYMPTOM, s, T_SYMPTOM))
        for p in f["pulses"]:
            triples.append((syn, T_SYNDROME, R_PULSE, p, T_PULSE))
        for d in dis:
            triples.append((d, T_DISEASE, R_DISEASE_SYNDROME, syn, T_SYNDROME))
    # 展开中药组成
    expanded = []
    for (h, ht, r, t, tt) in triples:
        if isinstance(t, list):
            for item in t:
                expanded.append((h, ht, r, item, tt))
        else:
            expanded.append((h, ht, r, t, tt))
    # 去重保序
    seen, out = set(), []
    for tri in expanded:
        key = (tri[0], tri[2], tri[3])
        if key not in seen:
            seen.add(key)
            out.append(tri)
    return out

TRIPLES = build_triples()

ENTITY_TYPES = [T_DISEASE, T_SYNDROME, T_SYMPTOM, T_PULSE, T_TREAT, T_FORMULA, T_HERB, T_CHAPTER]
RELATION_TYPES = [R_DISEASE_SYNDROME, R_SYMPTOM, R_PULSE, R_TREAT, R_FORMULA, R_HERB, R_CHAPTER]

if __name__ == "__main__":
    from collections import Counter
    print("三元组总数：", len(TRIPLES))
    print("实体类型分布：", Counter(t[4] for t in TRIPLES))
    print("关系类型分布：", Counter(t[2] for t in TRIPLES))
