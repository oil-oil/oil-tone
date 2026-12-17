#!/usr/bin/env python3
"""Suggest Chinese wording to review in context."""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path


Rule = tuple[re.Pattern[str], str]

WARNING_RULES: tuple[Rule, ...] = (
    (re.compile(r"(?:赋能|撬动|抓手|沉淀价值|价值落地)"), "确认这些词是否说明了具体作用；若没有，直接写动作或结果。"),
    (re.compile(r"(?:原因很简单|原因很现实|真正重要的是|真正的关键是|这不仅仅?是|从更大的角度看)"), "确认领起语是否有助于当前论证；若没有，直接说明事实或判断。"),
    (re.compile(r"很(?:具体|现实)的(?:痛点|问题|原因|情况)"), "直接写出具体是什么问题或情况，避免空泛占位短语。"),
    (re.compile(r"(?:事情|逻辑|原理|道理|核心|区别|判断方式)(?:很(?:直接|简单|清晰|明确|现实|纯粹|关键)|并不?复杂)"), "删去前置空评价垫句，直接说明是什么或怎么做。"),
    (re.compile(r"(?:在当今|在当前).{0,16}(?:时代|背景|环境)下"), "确认这段背景是否提供了必要信息，否则直接进入具体内容。"),
    (re.compile(r"随着.{0,16}(?:不断|持续)(?:发展|演变|变化)"), "确认这段变化是否与后文存在具体关系。"),
    (re.compile(r"(?:值得注意的是|需要指出的是|毋庸置疑|不可否认的是?|不仅如此|归根结底|从本质上讲|综上所述|总而言之|换言之|换句话说|由此可见|众所周知|不难发现|显而易见|至关重要|不可或缺|与此同时)"), "删除没有承担限定或转折作用的公文连接词或固定领起语。"),
    (re.compile(r"(?:大白话|通俗易懂|掰开揉碎)"), "删除自我标榜表达，直接把事情讲清楚。"),
    (re.compile(r"(?:常被问到|经常有人问|顺带回答一个|那这说明什么呢?|情况是什么样的呢?|回到最?一开始.{0,12}的问题)"), "确认提问是否有真实依据；若只是空壳自问自答或作文回扣，直接陈述观点。"),
    (re.compile(r"(?:慢慢就发现不对劲|没过多久就出问题|经过这一次我就发现|前前后后算下来|这笔账算下来)"), "确认是否套用了 AI 复盘故事模板；改为平实直叙事实和判断。"),
    (re.compile(r"(?:落实到|招来.{0,6}负面的声音|背后的(?:成本|投入|取舍|逻辑)|底层逻辑)"), "确认是否属于公关委婉词或报告黑话；改为具体动作、代价或机制。"),
    (re.compile(r"(?:在那一堆.{0,12}里|自己一个一个[\u4e00-\u9fff]{1,4})"), "避免夸张动作白描或视觉渲染句式，改为平实直叙对象和动作。"),
    (re.compile(r"(?:秒出|秒改|绝杀|降维打击|一家通吃|护城河|王炸|封神|炸裂|拉满|真香|血泪教训|保姆级|干货满满)"), "确认是否属于推销或夸张修辞；改为平实具体的效果与边界。"),
    (re.compile(r"(?:老毛病|死图|露馅|白折腾|稳稳当当|瞎画|瞎猜|干巴巴|翻车|一鱼两吃)"), "确认是否为了显得口语而生造草根/短视频俚语或用力吐槽；改为平实具体的现象与标准动宾表达。"),
    (re.compile(r"(?:随附|观感|肌理|策展|量测|无头浏览器)"), "确认是否属于外文直译腔或 README 书面术语外泄；面向大众阅读时改为「自带/内置」「视觉效果」「质感」「筛选整理」「测量/分析」「后台浏览器渲染」等日常中文。"),
    (re.compile(r"(?:(?:100%|百分百)\s*(?:保证|确保|准确|正确|可靠|可用|安全|还原|解决)|永不(?:出错|失败|丢失|崩溃|失效)|绝对(?:安全|可靠|准确|有效|不会(?:出错|失败|丢失|崩溃|漏掉))|彻底解决)"), "核对绝对化判断是否有严格证明；若没有，改为实测范围或已知边界。"),
    (re.compile(r"(?:底层脾气|摸透.{0,6}脾气|千叮咛万嘱咐|傻乎乎|焊死在|纹丝不动|脏活累活)"), "确认是否过度拟人或用力过猛；改为平实准确的机制与动作描述。"),
    (re.compile(r"顺手"), "避免高频口癖词「顺手 / 用顺手」；按语境改为「用好」「好用」「直接」「一并」或直接删除。"),
    (re.compile(r"(?:标志着|代表着).{0,24}(?:重要|关键)(?:一步|时刻|转折点)"), "改为材料已经确认的动作、变化或结果。"),
    (re.compile(r"为.{1,24}奠定(?:了)?(?:坚实的?)?基础"), "说明具体产生了什么后续条件或结果。"),
    (re.compile(r"(?:彰显|凸显|体现)(?:了)?.{0,20}(?:重要性|意义|价值)"), "确认重要性判断是否有材料支持。"),
    (re.compile(r"(?:业内|行业|专家|观察者)(?:普遍)?(?:认为|指出|表示)"), "写出材料提供的明确来源；没有来源时删除模糊归因。"),
    (re.compile(r"(?:很多|不少|部分)用户(?:认为|指出|表示|反馈)"), "确认用户判断或反馈是否有明确材料依据。"),
    (re.compile(r"(?:有|相关|多项|大量)研究(?:均)?(?:表明|显示|指出)"), "写出材料提供的研究来源；不能自行补充来源。"),
    (re.compile(r"(?:从而确保|进而体现|进一步彰显|反映了更深层次)"), "确认尾句是否有真实因果或材料依据。"),
    (re.compile(r"尽管.{0,24}(?:挑战|困难).{0,24}(?:仍|依然|未来)"), "直接说明已经确认的限制、结果或后续安排。"),
    (re.compile(r"(?:未来可期|迈出(?:了)?(?:至关重要|重要|关键)的一步|开启(?:了)?(?:全新|新的?)篇章)"), "删除通用乐观结尾，说明具体结果或下一步。"),
    (re.compile(r"(?:当然可以|这是一个(?:非常|很)?好的问题|你说得(?:完全)?正确|希望这对(?:你|您)有帮助|如需更多(?:信息|帮助).{0,8}(?:请)?(?:随时)?(?:告诉我|联系我))"), "删除读者成稿中的聊天残留或讨好表达。"),
    (re.compile(r"(?:可能|或许|也许|在一定程度上|在某种程度上).{0,8}(?:可能|或许|也许|在一定程度上|在某种程度上)"), "合并重复限定，保留一个符合事实状态的说法。"),
)


def read_text(name: str) -> str:
    return sys.stdin.read() if name == "-" else Path(name).read_text(encoding="utf-8")


def visible_lines(text: str) -> list[tuple[int, str]]:
    lines: list[tuple[int, str]] = []
    in_fence = False
    in_script = False
    for number, raw in enumerate(text.splitlines(), start=1):
        stripped = raw.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if re.search(r"<(script|style)\b", raw, flags=re.IGNORECASE):
            in_script = True
        if in_script:
            if re.search(r"</(script|style)>", raw, flags=re.IGNORECASE):
                in_script = False
            continue
        without_tags = re.sub(r"<[^>]+>", " ", raw)
        without_code = re.sub(r"`[^`]*`", " ", without_tags)
        visible = html.unescape(re.sub(r"\s+", " ", without_code)).strip()
        if visible:
            lines.append((number, visible))
    return lines


CONTRAST_TEMPLATE_RE = re.compile(
    r"(?:(?:不是|不去|不让|不会|并非)[^，。！？\n]{2,28}[，,]?\s*而是|"
    r"(?:不只是|不仅是|还不只是)[^，。！？\n]{2,24}[，,]?\s*更|"
    r"不是[^，。！？\n]{2,20}[，,]?\s*就是)"
)


def _zh_only(text: str) -> str:
    return "".join(re.findall(r"[\u4e00-\u9fff]", text))


def _check_structure_and_density(lines: list[tuple[int, str]]) -> list[tuple[int, str, str]]:
    extra: list[tuple[int, str, str]] = []
    prose_lines = [
        (ln, txt)
        for ln, txt in lines
        if not re.match(r"^(?:#{1,6}\s+|[-*•]\s+|\d+\.\s+|\||>)", txt)
    ]
    full_prose = "\n".join(txt for _, txt in prose_lines)
    total_zh = len(_zh_only(full_prose))

    # 1. Adjacent sentence near-duplicate (4-gram overlap within 6-sentence window)
    sent_entries: list[tuple[int, str, str, set[str]]] = []
    for ln, txt in prose_lines:
        for seg in re.split(r"[。！？]+", txt):
            seg = seg.strip()
            zh = _zh_only(seg)
            if len(zh) >= 12:
                grams = {zh[i : i + 4] for i in range(len(zh) - 3)}
                sent_entries.append((ln, seg, zh, grams))
    dup_reported = False
    for i in range(len(sent_entries)):
        if dup_reported:
            break
        for j in range(i + 1, min(len(sent_entries), i + 7)):
            shared = sent_entries[i][3] & sent_entries[j][3]
            if len(shared) >= 5:
                ln_b, seg_b, _, _ = sent_entries[j]
                extra.append((
                    ln_b,
                    seg_b[:48],
                    f"与前文第 {sent_entries[i][0]} 行句子高度近重复（共享 {len(shared)} 个四字片段）；合并或删去车轱辘复述。",
                ))
                dup_reported = True
                break

    # 2. Dense paragraph wall (> 220 zh chars in a single prose paragraph)
    for ln, txt in prose_lines:
        zh_len = len(_zh_only(txt))
        if zh_len > 220:
            extra.append((
                ln,
                txt[:48] + "...",
                f"单段正文约 {zh_len} 字偏长，容易形成密集文字墙；在转折或换话题处拆成 2–4 行自然段。",
            ))

    # 3. Uniform-length body paragraphs ("tofu blocks": >=4 body paragraphs within ±15% of mean)
    body_paras = [(ln, len(_zh_only(txt)), txt) for ln, txt in prose_lines if len(_zh_only(txt)) >= 80]
    if len(body_paras) >= 4:
        lens = [p[1] for p in body_paras]
        avg = sum(lens) / len(lens)
        if avg >= 110 and all(abs(x - avg) / avg <= 0.15 for x in lens):
            extra.append((
                body_paras[0][0],
                body_paras[0][2][:48] + "...",
                f"主体 {len(body_paras)} 个自然段字数过于齐整（{lens} 字），检查是否写成了 AI 提纲等长方块；重点展开、次要精简。",
            ))

    # 4. Restrained-AI pet word overuse & forced particle spam (only when repeated)
    if total_zh >= 300:
        queshi_cnt = full_prose.count("确实")
        if queshi_cnt >= 4 and total_zh < 2400:
            extra.append((
                prose_lines[0][0],
                f"全文「确实」出现 {queshi_cnt} 次",
                "短文内多次出现「确实」容易形成克制型 AI 腔；删去多余「确实」，直接陈述事实或程度。",
            ))
        ting_cnt = full_prose.count("挺")
        if ting_cnt >= 4 and total_zh < 2400:
            extra.append((
                prose_lines[0][0],
                f"全文「挺」出现 {ting_cnt} 次",
                "短文内高频使用「挺……的」容易显得单调平淡；结合语境换用更具体的程度词或直接删掉。",
            ))
        ma_cnt = full_prose.count("嘛")
        if ma_cnt >= 3 and total_zh < 2200:
            extra.append((
                prose_lines[0][0],
                f"全文「嘛」出现 {ma_cnt} 次",
                "轻语气词「嘛」宜克制点缀（短文通常 0–2 次）；删去重复的「因为……嘛」避免刻意口语感。",
            ))

    return extra


def find_matches(text: str, rules: tuple[Rule, ...]) -> list[tuple[int, str, str]]:
    matches: list[tuple[int, str, str]] = []
    lines = visible_lines(text)
    contrast_hits: list[tuple[int, str]] = []
    for line_number, line in lines:
        for pattern, fix in rules:
            if pattern.search(line):
                matches.append((line_number, line, fix))
        if CONTRAST_TEMPLATE_RE.search(line):
            contrast_hits.append((line_number, line))
    if len(contrast_hits) >= 2:
        hint = (
            f"全文多处出现「不是/不会 A，而是 B」或「不只是 A，更 B」反差对仗（共 {len(contrast_hits)} 处）；"
            "确认是否属于 AI 模板句式，非必要排他对比请直接陈述做法或事实。"
        )
        for line_number, line in contrast_hits:
            matches.append((line_number, line, hint))
    matches.extend(_check_structure_and_density(lines))
    matches.sort(key=lambda item: item[0])
    return matches


def find_warnings(text: str) -> list[tuple[int, str, str]]:
    return find_matches(text, WARNING_RULES)


def self_test() -> int:
    warning_bad = "\n".join((
        "在当今快速变化的时代下，团队需要保持敏捷。",
        "随着人工智能技术的不断发展，工具越来越多。",
        "值得注意的是，这项功能已经发布。",
        "原因很现实，旧方案的维护成本太高。",
        "开发过程中会遇到一个很具体的痛点。",
        "这个工具要做的事情很直接，原理不复杂。",
        "不仅如此，归根结底这还是底层逻辑的问题。",
        "那这说明什么呢？回到一开始的问题。",
        "跑了几天慢慢就发现不对劲，没过多久就出问题了。",
        "落实到执行层，很容易招来负面的声音。",
        "用户在那一堆链接里面，自己一个一个点进去看。",
        "下面我用大白话把这套机制掰开揉碎讲清楚。",
        "经常有人问，这两个工具到底怎么选。",
        "这个功能可以秒出结果，在同类产品里属于绝杀。",
        "直接生图有个老毛病，一挪位置就会露馅，等于白折腾。",
        "这个工具随附了无头浏览器脚本，用来量测页面的光影肌理和观感。",
        "我们不去直接写代码，而是先让它画出整套设计稿。",
        "它不是普通的模板工具，而是重做整套流程的新方案。",
        "新架构可以 100% 保证系统永不出错，彻底解决并发问题。",
        "我们得先摸透模型的脾气，把配置焊死在开头。",
        "先把这个工具用顺手，再顺手把配置文件改一下。",
        "这标志着产品迈出了重要一步。",
        "这次更新为后续增长奠定了坚实的基础。",
        "这体现了自动化的重要性。",
        "业内普遍认为，这种方案更可靠。",
        "不少用户反馈，新的设计更自然。",
        "有研究表明，这种方法可以提高效率。",
        "这项改动进一步彰显了产品价值。",
        "尽管面临诸多挑战，团队未来仍将继续前进。",
        "产品完成升级，未来可期。",
        "希望这对你有帮助。",
        "这项政策可能在一定程度上或许会影响结果。",
    ))
    warning_good = "\n".join((
        "2025 年 3 月接口升级后，旧版客户端无法继续登录。",
        "清华大学发布的报告显示，样本中的响应时间缩短了 12%。",
        "产品支持批量处理和离线模式。",
        "这项政策可能影响结果。",
        "容器宽度设为 100%，在窄屏下会自动折行。",
        "这个模块的历史包袱比较重，重构时先保留了旧接口。",
        "界面反馈非常直接，点击按钮就能看到状态变化。",
        "我绝对不会盲目听信未经核实的医疗建议。",
        "这个仓库内置了本地脚本，用来分析背景颜色、字号和元素位置。",
        "我们直接用标准中文动词把修改文字和拖拽图片的过程讲清楚。",
        "这次调整不是为了把篇幅硬压短，而是删除没有依据的客套话。",
        "平时写小工具呢，先跑通核心功能就好，毕竟时间有限嘛，这样用起来大概也够了吧。",
    ))
    warnings = find_warnings(warning_bad)
    warning_lines = {line_number for line_number, _, _ in warnings}
    # Structure & density checks
    dup_sample = (
        "我们先把配置文件里的默认参数整理清楚，避免后面排查报错时来回翻代码。\n"
        "上线前还要把配置文件里的默认参数整理清楚，避免后面排查报错时来回翻代码。"
    )
    wall_sample = "测试数据记录显示接口在并发压测下延迟波动明显。" * 12
    tofu_sample = "\n".join(
        f"第{i}个模块处理输入数据时按固定队列顺序读取配置，校验字段类型后写入本地缓存，并记录耗时和错误码，最后把结果返回给上游调用方，方便排查异常状态，整个链路保持同步执行。"
        + ("同时补充必要的日志输出，方便后续核对每次请求的具体参数与返回体内容，保证线上排查清晰。" if i == 1 else "另外同步清理过期临时记录，防止磁盘空间持续增长影响本机日常开发体验，保持目录整洁。")
        for i in range(1, 5)
    )
    overuse_sample = (
        "这套工具确实好用，速度确实快，界面确实清爽，而且确实省时间，挺稳的，挺快的，挺方便的，挺直观的，毕竟平时写代码本来就累嘛，大家都要用嘛，所以改完省事嘛。"
        + "平时我们在项目里运行本地脚本检查格式与依赖关系，确认每个模块都能按预期输出测试结果。" * 8
    )
    extra_checks_ok = (
        any("近重复" in fix for _, _, fix in find_warnings(dup_sample))
        and any("文字墙" in fix for _, _, fix in find_warnings(wall_sample))
        and any("等长方块" in fix for _, _, fix in find_warnings(tofu_sample))
        and any("确实" in fix for _, _, fix in find_warnings(overuse_sample))
        and any("挺" in fix for _, _, fix in find_warnings(overuse_sample))
        and any("嘛" in fix for _, _, fix in find_warnings(overuse_sample))
    )
    if (
        warning_lines != set(range(1, len(warning_bad.splitlines()) + 1))
        or find_warnings(warning_good)
        or not extra_checks_ok
    ):
        print("FAIL  tone lint self-test")
        for warning in warnings:
            print(f"      {warning}")
        if find_warnings(warning_good):
            print("      GOOD FALSE POSITIVES:", find_warnings(warning_good))
        if not extra_checks_ok:
            print("      EXTRA CHECKS FAILED")
        return 1
    print("PASS  tone lint self-test")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Suggest Chinese wording to review in context.")
    parser.add_argument("files", nargs="*", help="UTF-8 files to scan, or - for stdin")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        return self_test()
    if not args.files:
        parser.error("provide one or more files, or use --self-test")
    warned = False
    for name in args.files:
        content = read_text(name)
        for line_number, line, fix in find_warnings(content):
            print(f"WARN  {name}:{line_number}: {line}\n      {fix}")
            warned = True
    if not warned:
        print("PASS  no wording hints")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
