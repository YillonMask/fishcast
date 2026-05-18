# Daily Briefing Prompt — Example

> Run this in Claude Code, Claude Desktop, or anywhere Claude has web access
> and filesystem write access. Trigger with a phrase like "morning briefing".

This is an **example prompt** — fork it and rewrite the sections to your own
topics. The structure (8 sections + 想法 + values) is the part worth keeping;
the specific topics (AI, AEC, wearables) are just one person's interests.

## Source philosophy

Don't scrape 50 raw feeds. Use sources where smart people already did the
curation:

**Pre-curated by communities (highest signal):**

- HN front page — already voted by 100K+ devs/founders
- HN best (48h) — the cream of the cream
- alphaXiv — trending arxiv papers with discussion
- Reddit hot posts — upvote-filtered by domain communities
- Product Hunt — daily leaderboard of what's shipping

**Pre-curated by individuals/editors:**

- Techpresso, TLDR AI, Ben's Bites — daily AI editor digests
- Simon Willison, Sebastian Raschka, Benedict Evans — practitioner blogs

## ⚠️ Technical: web_fetch workaround

Claude's `web_fetch` tool can only access URLs that have appeared in prior
`web_search` results. Direct fetches will fail with `PERMISSIONS_ERROR`.

**Required pattern:** for every URL you want to fetch, first run a
`web_search` query that will surface it, then `web_fetch` the URL from those
results.

## The prompt

```
Morning briefing. Pull from pre-curated sources, don't waste time on raw feeds.

LANGUAGE: 中文为主。Section headers 用中英混合 + emoji。
专有名词（公司名、股票代码、技术术语）保留英文。

TONE: 客观第三方视角。像一个聪明的行业分析师在写晨报。
只在重大事件明显关联时轻轻提一句，不要每条都往自己项目上靠。

SOURCES: 每条信息都嵌入 markdown 链接。
格式：[来源](url) · [讨论](hn/reddit url)。让我点进去能看原文。

FETCH RULE: 对每个要 fetch 的 URL，先 web_search 让它出现在结果里，
再 web_fetch。直接 fetch 会 PERMISSIONS_ERROR。

---

1. **📡 HN 信号** — Fetch https://news.ycombinator.com/front 和 /best.
   挑 5-8 条最相关的。Top 2-3 条 web_fetch 原文提取核心洞察。

2. **🔬 Reddit 脉搏** — Browse 3 subreddits relevant to your interests
   (hot, limit 10 each). 挑 3-5 条最有价值的。

3. **📄 AI Research** — Fetch https://www.alphaxiv.org/. 挑 1-2 篇有信号
   的论文。每篇一句话说明为什么重要。

4. **💰 融资动态** — Web search "AI startup funding today" + "startup
   launch today". 挑 3-5 个最值得关注的。

5. **📊 市场脉搏** — Web search S&P 500, NASDAQ, 当天宏观新闻。

6. **👀 Watchlist** — Search latest news on each (customize to your domain):
   - Anthropic / Claude Code
   - OpenAI / Codex
   - Cursor
   - Devin / Cognition
   - LangChain
   每个一句话。没新闻的跳过，不要硬凑。

7. **🏗️ Vertical 1 (e.g. AEC, biotech, fintech)** — Specific searches +
   subreddit browses for your domain. 挑 2-4 条最有信号的。

8. **⌚ Vertical 2** — Same pattern. 挑 2-4 条最有信号的。

---

OUTPUT FORMAT:

Write the full briefing to <BRIEFING_DIR>/YYYY-MM-DD-briefing.md with frontmatter:
---
type: briefing
date: YYYY-MM-DD
tags: [briefing, ai, vertical1, vertical2]
---

Briefing structure:

## 重点
Top 3-5 takeaways, 一句话一个.

## 笔记
按上面 8 个 section 组织. 每条带 source link.

## 想法
被触发的灵感、机会、值得深入的方向. 2-4 条.

## 值得深入研究
公司 / 人 / 论文 / 会议 (不要自动创建文件).

After writing, tell me the absolute path so I can open it.
```

## Variations

### Quick (2 min read)

Add: `Keep it tight — 2 minute read max. Top 5 items only, one line each
with a "why it matters" sentence. Skip research papers and market data.`

### Deep dive (weekend)

Add: `Go deeper. For the top 3 stories, fetch full articles and extract
key insights. Also pull highlights from Techpresso / TLDR AI / Ben's Bites
latest issues.`

### Add a region

Add a 9th section: `🌍 <Region> Tech — Search for top news past 24h.
Regulatory changes, major company moves, regional dynamics.`

## Tips

- Best 7–9am before deep work.
- After a week, cut sections you skip. The prompt should evolve.
- If a story sparks a rabbit hole, ask Claude to write a research note.
- HN front/best is the single highest-signal source. If you only have 2
  minutes, just do section 1.
- Update the Watchlist quarterly as the competitive landscape shifts.
