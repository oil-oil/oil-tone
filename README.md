<p align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="oil-tone：让 AI 文案保持真实、平实、完整和易读">
</p>

为中文或英文文案提供自然、易读、通顺、清楚的写作规范，同时守住事实边界。适用于博客、演讲稿、PPT 文案、网站与产品介绍、个人简介、公众号和社交帖子。规则有明确倾向，但不会要求所有内容套用同一种结构。

## 修改效果

| 常见写法 | oil-tone 的处理 |
| --- | --- |
| `主流 AI Coding Agent：先选工作方式` | `主流 AI Coding Agent 的工作方式` |
| `单文件 HTML 的结构：简单，但不随意` | `单文件 HTML 的基本结构` |
| `先把流程搞顺` | 说明需要检查、修改或确认的具体对象 |
| `真正重要的是，我们理解了工具的边界` | 内容说明完成后直接结束 |

这些修改不是为了把句子统一改短，而是删除材料没有支持的态度、节奏和升华，让标题与正文继续提供有效信息。

## 它会检查什么

- 事实是否来自现有材料，整理访谈或口述底稿时是否守住封闭事实源，第一人称内容是否有依据。
- 面向读者时，是否根据情况自然使用“我们”或“大家”。
- 动词和对象是否准确，是否用日常自然表达替代装腔词、伪造短视频俚语、绕弯比喻、过度拟人和 `搞顺`、`跑起来` 等含糊动作。
- 句子语法、因果关系和操作过程是否完整，是否消除了英文直译腔、README 书面翻译腔和高频 `不是 A，而是 B` 模板对仗句式。
- “的”“了”等虚词是否为了压缩或显得书面而被删掉；在口播、演讲、聊天体与社交帖子等需要“人味”的场景里，是否适度自然落位“呢”“嘛”“吧”打破句尾过齐过满的说明书感，同时避免刻意堆砌。
- 段落呼吸、章节递进与列表结构是否清晰：是否控制自然段长度（避免超长文字墙与等长豆腐干方块）、合并同义重复与相邻句车轱辘复述，避免跨节重复。
- 标题是否直接说明内容，而不是写冒号长句或自行制造文案感。
- 局部删改后是否从头通读核查，避免叠词病句、问答逻辑答反、主语错位与前后口径不一致。
- 是否出现 AI 空评价垫句（如“逻辑很直接 / 原理不复杂”）、自我标榜、空壳问答、复盘故事模板、公文连词、公关委婉词、高频“确实 / 挺……的”克制型 AI 腔、夸张推销与绝对判断、固定开场、模糊归因、聊天残留和通用乐观结尾等常见 AI 表达。

## 安装

仓库中的 Skill 位于 `skills/oil-tone/`。

在 Codex 中，可以使用内置安装脚本：

```bash
python3 ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo oil-oil/oil-tone \
  --path skills/oil-tone
```

也可以手动安装：

```bash
git clone https://github.com/oil-oil/oil-tone.git
cp -R oil-tone/skills/oil-tone ~/.codex/skills/oil-tone
```

安装后，在下一轮任务中使用 `$oil-tone` 调用。

## 使用

直接把 Skill 和写作任务放在一起：

```text
使用 $oil-tone，把这份产品介绍改成可以直接发布的中文成稿。
```

```text
使用 $oil-tone，检查这份 PPT 文案。保留技术细节，删除空泛标题和总结。
```

```text
使用 $oil-tone，按照我的材料写一篇博客。不要编造个人经历。
```

如果我们准备把它改成自己的文风，可以 fork 仓库，再调整 `skills/oil-tone/SKILL.md` 中的叙述身份、称呼习惯和禁用表达。

## 脚本检查

Skill 附带一个只使用 Python 标准库的检查脚本。它会用 `WARN` 提醒你复核可能空泛或重复的表达，不会替你决定是否改写：

```bash
python3 ~/.codex/skills/oil-tone/scripts/tone_lint.py draft.md
```

运行脚本自检：

```bash
python3 ~/.codex/skills/oil-tone/scripts/tone_lint.py --self-test
```

表达自然且意思准确时可以保留。没有提示也不代表文章自然易读；脚本不能判断事实是否可靠，也不能代替通读和朗读检查。

## 仓库结构

```text
oil-tone/
├── assets/readme/hero.svg
├── skills/oil-tone/
│   ├── agents/openai.yaml
│   ├── scripts/tone_lint.py
│   └── SKILL.md
├── LICENSE
└── README.md
```

## 贡献

如果你发现一类稳定出现的 AI 文案问题，可以提交 Issue 或 PR。请同时提供：

1. 原句。
2. 问题在哪里。
3. 更自然、准确的改法。
4. 这条规则适用和不适用的情况。

这样可以避免为了修复一个例句，增加一条会伤害其他内容的机械规则。


---

<p align="center">
  <a href="https://studio.oiloil.org/?utm_source=github&utm_medium=readme&utm_campaign=oil-tone">
    <img src="https://raw.githubusercontent.com/oil-oil/oil-studio-skill/main/assets/readme/creator-card.png" width="100%" alt="Oil Studio：给自媒体创作者的 Mac 录屏与口播精剪软件">
  </a>
</p>

<p align="center">
  <strong><a href="https://studio.oiloil.org/?utm_source=github&utm_medium=readme&utm_campaign=oil-tone">录屏、自动缩放、按文字剪口播、加字幕，一个 Mac App 搞定 → 了解 Oil Studio</a></strong>
</p>

## License

[MIT](./LICENSE)

## 配置、依赖与使用边界

文风规范不需要外部账号或 API Key；可选的检查脚本只使用 Python 标准库。支持能够读取 Markdown Skill 的 Agent。

文风规则不提供事实依据；未确认经历不能写成事实。来源数值与计算矛盾时先核对，不因保留原文而延续错误。

使用示例：

```text
用 oil-tone 润色这篇文章，保留事实和限制。
```

## GitHub 安装

把 [仓库地址](https://github.com/oil-oil/oil-tone) 交给 Agent，要求按 README 安装；也可运行：

```bash
npx skills add oil-oil/oil-tone
```

安装后由宿主重新加载 Skill。
