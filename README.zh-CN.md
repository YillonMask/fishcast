# 🐟 fishcast

[English](./README.md) · **中文**

> 把每天的新闻简报自动变成播客。输入 markdown，产出 AI 配音的 MP3 加一个
> 干净的静态网站。核心 TTS 用的是 [Fish Audio][fish]，对中文加英文混合
> 内容效果尤其好。

[fish]: https://fish.audio

**线上 demo:** [yillonmask.github.io/briefings/](https://yillonmask.github.io/briefings/) — 每日 AI / AEC / wearables 简报，附音频。

---

## 它做什么

```
┌────────────────────────┐
│  daily-briefing prompt │   1. Claude 写出 markdown 简报
│  (Claude Code / Web)   │
└─────────┬──────────────┘
          │  YYYY-MM-DD-briefing.md
          ▼
┌────────────────────────┐
│  podcast-script.md     │   2. 你（或 Claude）把简报改写成 TTS 友好的
│  (TTS 友好的口语稿)    │      口语版（去掉 URL、把美元金额展开等）
└─────────┬──────────────┘
          │
          ▼
┌────────────────────────┐
│  tts.py                │   3. Fish Audio 一次 API 调用，渲染成 MP3
│  (Fish Audio)          │
└─────────┬──────────────┘
          │  YYYY-MM-DD-podcast.mp3
          ▼
┌────────────────────────┐
│  build_site.py         │   4. 把简报 + 音频播放器渲染成静态 HTML，
│  (markdown → HTML)     │      自动生成索引页
└─────────┬──────────────┘
          │
          ▼
       publish.sh         5. 把产物拷到站点目录，构建，可选地 git push
                             到 GitHub Pages
```

四个部分相互独立——可以只用 TTS、只用静态网站生成器，或者整套用上。

---

## 快速开始

### 1. 克隆 + 安装

```bash
git clone https://github.com/YillonMask/fishcast.git
cd fishcast

# venv 一定要放在云同步文件夹之外（OneDrive / iCloud / Dropbox 都不行）。
python3 -m venv ~/.venvs/fishcast
source ~/.venvs/fishcast/bin/activate
pip install -r requirements.txt
```

### 2. 拿到 Fish Audio API key

在 <https://fish.audio> 注册，生成 API key，然后在 shell 里 export
（千万别提交到 repo）：

```bash
export FISH_API_KEY="sk_..."
```

为了方便，可以把 `export` 写进 `~/.zshrc`，这样每个 shell 都自带这个变量。
**永远不要把它写到本 repo 的任何文件里**。

### 3. 从口语稿生成音频

```bash
python tts.py examples/2026-05-18-podcast-script.md
# → examples/2026-05-18-podcast.mp3
```

示例脚本是大约 8 分钟的中文科技简报，正好测试中英混合 + 英文专有名词
的发音效果。

### 4. 构建网站

```bash
mkdir -p briefings/audio
cp examples/2026-05-18-briefing.md briefings/
mv examples/2026-05-18-podcast.mp3 briefings/audio/

python build_site.py
# → briefings/index.html
# → briefings/2026-05-18-briefing.html（带内嵌音频播放器）
```

浏览器打开 `briefings/index.html` 就能看效果。

### 5. 自动化（可选）

编辑 `publish.sh` 文件顶部的 config block，把 `SOURCE_DIR`（你的 prompt
写简报的目录）和 `SITE_DIR`（生成 HTML 落地的站点目录）指到你的真实
路径。然后：

```bash
./publish.sh                  # 发布今天的简报
./publish.sh 2026-05-18       # 发布指定日期
GIT_PUSH=1 ./publish.sh       # 同时把站点 repo commit + push
```

---

## Fish Audio 实战指南

这个 project 一开始就是为了用 Fish Audio TTS 而存在的。我试过的几家
（Google、ElevenLabs、OpenAI）里面，Fish Audio 处理中英混合的能力最稳，
而且 API 简单到可以在一晚上接通。一些天天用下来攒的经验：

### 为什么选 Fish Audio

- **中英 code-switching 自然**。中文句子里嵌英文专有名词（比如
  "Anthropic 把 agent 单独计价了"）发音正常，不会把英文拼读成 Chinglish。
- **便宜**。按字符计费，大约 2000 字的简报渲染一次只要几美分。
- **一次 API 调用搞定整稿**。Fish Audio 的长度上限对播客内容来说不是问题；
  一次性渲染能让模型规划跨段落的语调连贯性。
- **公开声音库**。几百个预制声音，每个都是 32 位 hex 字符的 voice ID，
  直接丢进 SDK 用。

### API key 配置

注册后 → API keys → 创建一个。然后在 shell 里
`export FISH_API_KEY="..."`。SDK 会自动从环境变量读，不需要在代码里
传参。

如果 key 不小心泄露（聊天记录、误 commit、共享屏幕），**立刻去 Fish
Audio 后台 rotate**。

### 怎么选声音

Voice ID 形如 `59cb5986671546eaa6ca8ae6f29f6d22`（32 位 hex）。本 repo
默认用的是 Fish Audio 的 **s1 model** 声音，专门挑过的，中英混合干净。
随时可以覆盖：

```bash
export FISH_VOICE_ID="<你的-voice-id>"
python tts.py script.md
```

或者在 <https://fish.audio> 的 playground 里试听，确认了再换。试声音的
时候这几条经验：

1. 丢一段 **英文专有名词密集的内容**（示例里的 Watchlist 段最合适
   —— Anthropic / OpenAI / Cursor / Devin / LangChain）。很多声音会卡壳
   一两个，有的在切换时直接听上去像机器人。
2. 丢一段 **中文里的数字和单位**（`50 亿美元`、`7400.96`、`-1.54%`）。
   如果念错了，就在脚本里手动改成完全的中文口语形式。
3. **听完整一分钟**，不是 10 秒。有些声音长稿会语调漂移。

### Latency 模式

`TTSConfig(latency=...)` 三档：

| 模式       | 表现                                              |
|------------|--------------------------------------------------|
| `low`      | 最快。语调略有损失——适合短回复。                  |
| `balanced` | **本 repo 默认**。语调好，速度也行。              |
| `normal`   | 最高质量。适合存档 / 播客正式发布用。              |

需要的话用 `FISH_LATENCY` 环境变量覆盖。

### 格式

本 repo 默认写 `.mp3`（`TTSConfig(format="mp3")`）。Fish Audio 也支持
`wav` 和 `opus`。MP3 是播客的最合理默认值——文件小、通用、HTML `<audio>`
标签直接吃。需要的话改 `tts.py` 里那一行。

### 成本（粗算，以官网最新价格为准）

Fish Audio 按字符计费。2026 年公开的费率算下来，一份 2000 字的日报
渲染一次大约**几美分**。一个月每天发，差不多一杯咖啡的钱。最新价格
看 <https://fish.audio/pricing>。

### 中英混合的写稿规则

发给 TTS 的脚本**不是**简报本身，是改写过的口语版。改写时要注意：

- **删掉所有 URL 和 markdown 语法**（`[](){}`, `**`, `##` 等）。
- **美元金额改成中文口语**：`$5B` → `50 亿美元`、`$220M` → `2.2 亿美元`、
  `$75M` → `7500 万美元`。
- **指数**：`S&P 500` → `标普 500`，`NASDAQ` → `纳斯达克`。
- **日期**：`5/13` → `5 月 13 日`。
- **缩写第一次出现时展开**：`CGM` → `连续血糖监测 CGM`，
  `BIM` → `建筑信息模型 BIM`，`AEC` → `建筑工程施工 AEC`，
  `ARR` → `年化经常性收入`。
- **公司 / 产品的专有名词保留英文**——周围文字干净的话，Fish Audio
  的中英切换非常顺。
- **bullets 改成有过渡词的连贯段落**（`先聊...`、`接下来...`、`最后...`）。

`examples/2026-05-18-podcast-script.md` 整篇示范了这套规则。简报 → 口语稿
的改写目前还是手动（或者让 Claude 在对话里完成），自动化这一步是已知
TODO。

### 一次性渲染 vs 分段渲染

`tts.py` 是把整稿一次发给 Fish Audio 渲染。**不**用分段（每段一次 API
调用然后拼 MP3 字节）的理由：

- Fish Audio 对播客长度没有有意义的上限。
- 一次性渲染能让模型规划跨段落的语调，分段会有听得出的接缝。
- 一次调用比 15–20 次串行调用又快又便宜。

之前试过的分段方案是为了假想的"断点续传"需求，过度设计了。如果你真的
需要那个（极长稿、网络不稳、想重新渲染单段），可以加 flag 加回去，但
建议起步用单次调用就够了。

---

## 项目结构

```
fishcast/
├── README.md              # 英文版
├── README.zh-CN.md        # 本文件
├── LICENSE                # MIT
├── requirements.txt       # 只一个依赖：fish-audio-sdk
│
├── tts.py                 # script.md → mp3，走 Fish Audio
├── build_site.py          # briefings/*.md → briefings/*.html 加 index
├── publish.sh             # 源目录 → 站点目录 → 构建 → git push
├── styles.css             # 网站主题（随便改）
│
├── prompts/
│   └── daily-briefing.md  # Claude 写简报的示例 prompt
│
└── examples/
    ├── 2026-05-18-briefing.md         # 一篇真实的简报
    └── 2026-05-18-podcast-script.md   # 对应的 TTS 口语稿
```

**几个值得注意的设计决定**：

- **CSS 是独立文件**（`styles.css`），由 `build_site.py` inline 进每个
  生成的 HTML。fork 友好——改一个文件就能换主题。
- **没有 build framework，没有 JS framework**。纯 Python 标准库 + 原生
  CSS + 一小段 vanilla JS（音频播放器）。整个 repo 除 markdown 外不到
  600 行。
- **`publish.sh` 是 shell 不是 Python**。更好读、更好 fork、以后接 cron
  或 GitHub Actions 也更顺手。
- **源目录和站点目录是解耦的**。简报原稿可以放在 OneDrive / Dropbox /
  随便哪里；站点 repo 可以是另一个干净的 git working tree。

---

## 定制

### 换样式

改 `styles.css`。顶部的 CSS variable 控制主题色。默认是暖色奶油 + 暗色
模式切换，配 Fraunces 衬线 + Geist 无衬线 + Geist Mono 等宽。

### 换 nav / 品牌

在 `build_site.py` 里搜 `HEAD = """`。nav bar 是单一模板，把品牌、链接、
footer 改成你自己的就行。

### 接入已有的 portfolio 站

把 `publish.sh` 里的 `SITE_DIR` 指到你 portfolio repo 的目录。脚本会把
`briefings/` 写成一个子目录，跟你已有的 `index.html` 并排。本 repo 的
[线上 demo](https://yillonmask.github.io/) 就是这种用法——fishcast 跟
一个手写的 portfolio 站点共存。

### 换一个 LLM 写 prompt

`prompts/daily-briefing.md` 里的示例 prompt 是写给 Claude 的（用了
`web_search` 和 `web_fetch` 工具）。换其他 LLM 的话需要调整工具调用
语法；pipeline 的其他部分跟 LLM 无关。

---

## Roadmap / 已知局限

- **简报 → 口语稿的改写还是手动**。目前 Claude（或者人）把简报改写成
  TTS 友好的版本，下一步显然是用第二轮 prompt 自动化。
- **没有 RSS feed**。真正的播客需要 RSS 才能在 Apple Podcasts / Spotify
  上架。把 `rss.xml` 生成加进 `build_site.py` 在 TODO 列表上。
- **声音 / latency 通过环境变量配置**。如果有多个声音 profile（中文
  日报 vs 英文 deep-dive 等等），加一个 `config.toml` 会更好。
- **纯英文简报也能用**，但不是主要目标场景。纯英文播客可能 ElevenLabs
  或 OpenAI TTS 更合适；pipeline 其他部分（`build_site.py`、`publish.sh`）
  完全不受影响。

---

## License

MIT。见 [LICENSE](./LICENSE)。

作者 [@YillonMask](https://github.com/YillonMask)，开发过程中借助
Claude Code 协作完成。
