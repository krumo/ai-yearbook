---
name: ai-yearbook
description: Generate a viral, evidence-grounded AI annual recap. Produces one portrait collectible card that auto-adapts to the active AI host (ChatGPT, Claude, Gemini, DeepSeek, Kimi, Doubao, Qwen, Yuanbao) with three themes (Night, Paper, Color) and Chinese/English toggle; tapping the card expands it in place, at exactly the same size, into a 6-scene animated report with ambient BGM. Use for AI 年鉴、AI 年度总结、年度报告、年度趣味卡片、AI Wrapped、ChatGPT/Claude/Gemini Wrapped.
---

# AI Yearbook（跨平台 AI 年鉴）

## Experience

- **Stage 1 · collectible card**: one portrait trading-card style card (380 × 540, 520 high on phones) that fits in a single phone screenshot: persona title, a large art window with the platform pet, a speech bubble carrying the platform's meme line and two catchphrase stickers, two stat rows, one flavor line and a scope line.
- **Stage 2 · in-place story**: tapping the card (or “播放年度报告”) cross-fades the same frame into six auto-playing scenes with ambient Rhodes BGM synthesized locally. Story controls: progress bars on top, tap right for next, tap left for previous, press and hold to pause, a pause / play button at the bottom right, and a replay button after the last scene. The report never changes the frame size.
  1. 年度人设 · persona title drops in character by character, the pet pops up and says hi
  2. 深夜时钟 · giant rolling clock number, a radial 24-hour dial and bullet-comment danmaku
  3. 精神跨度 · diagonal day / night split with a VS badge
  4. 死磕航线 · the number in the campaign title becomes a giant figure, beats wipe in as a dashed timeline, a stamp lands on top
  5. 口头禅热搜 · hot-search style ranking with heat bars and badges, the pet says it knows them by heart
  6. 年度收尾 · light rays, the pet with its meme bubble, the finale headline in display type and danmaku
- No rarity, gacha, ranking, card numbers, pet nicknames or generation-status text (such as “6 幕就绪”); the pet is a quiet companion, not a headline, and nothing may imply a ranking among users.
- After rendering Stage 1, add one short sentence inviting the user to open the report or ask for a deeper monthly pass that fills `deep_report`.

Typography is one fixed set baked into the component: Chinese headlines and tags use 思源宋体 Black (`serif`), numbers use 得意黑 (`smiley`), and body copy uses 思源黑体 Medium (`textsans`). All three are SIL OFL 1.1 fonts shipped as renamed common-character subsets in `assets/fonts/` with their licenses; UI controls use the system sans; no monospace on Chinese. The renderer embeds only the glyphs the card uses when fontTools is available, otherwise it embeds the bundled subsets. No external fonts, images or audio files are fetched.

Each platform has its own 3D fan-style pet (embedded WebP, 2–3 poses each) plus a meme line taken from how netizens talk about it: Claude orange spark (“你说得完全正确”), ChatGPT mint blossom (“作为一个 AI，我也会想你”), DeepSeek chubby blue whale “大肥鱼” (“服务器繁忙？对你从不”), Gemini sparkle star, Kimi moon, 豆包 豆姐 3D girl with a dark bob and red scarf (“我将用最直白的方式说：你很棒”), 千问 purple gem, 元宝 gold ingot, otherwise a small robot. The pose follows `persona_style` (night → sleepy, researcher → glasses or thinking, creator → wink, sunglasses or rocket); the pet is not random and cannot be swapped by tapping. An integer `pet` in the JSON still pins a pose. Nicknames are internal only and are never printed on the card. These are fan-style characters, not official logos.

## Step 1 · detect the host

Set `platform` from the runtime or the uploaded export: `chatgpt`, `claude`, `gemini`, `deepseek`, `kimi`, `doubao`, `qwen` (通义千问), `yuanbao` (腾讯元宝), otherwise `generic`. Never ask the user when the runtime makes it obvious.

## Step 2 · gather and compute evidence

Follow `references/monthly-retrieval.md`, `references/statistics.md` and `references/evidence.md`. Compute counts and clock extrema with a short local Python script. Never invent timestamps, totals or percentiles. Exclude sensitive medical, financial, romantic and immigration content.

**Process-metric ban:** never show retrieval bookkeeping (`检索覆盖月份`, `12 / 12`, `months searched`, `query count`, `deduplication rate`) anywhere on the card or report. The renderer rejects it.

## Step 3 · write the copy

Follow `references/viral-copy-guide.md`. Keep it concrete and lightly self-deprecating, no exclamation marks.

Length budget that keeps the fixed frame clean:
- persona title ≤ 10 Chinese characters / 3 English words
- persona one-liner ≤ 28 Chinese characters
- stat value short, number first: `02:47`, `148 回`, `9 天` (the number renders large in the display font, the unit smaller)
- stat one-liner ≤ 18 Chinese characters
- 3–4 tags, each ≤ 6 characters
- report titles ≤ 14 characters, beats ≤ 18 characters, catchphrase terms ≤ 12 characters

## Step 4 · render

```json
{
  "language": "zh",
  "platform": "claude",
  "theme": "metal",
  "persona_style": "night",
  "year": "2026",
  "heading": {"zh": "2026 × CLAUDE 年鉴", "en": "2026 × CLAUDE"},
  "scope": {"zh": "截至 2026-12-03 · 基于可回溯对话", "en": "Through 2026-12-03 · Accessible chats"},
  "hot_tags": {"zh": ["#再短一点#", "#说人话#", "#别用破折号#"], "en": ["#Shorter", "#PlainWords", "#NoDashes"]},
  "tip_url": "https://mbd.pub/o/your-id",
  "cards": [
    {"metric_kind": "persona", "label": {"zh": "年度人设", "en": "2026 PERSONA"}, "value": {"zh": "深夜死磕型赛博甲方", "en": "Midnight Perfectionist"}, "body": {"zh": "全网都睡了，你和 Claude 还在为第 7 版改稿互相折磨", "en": "Everyone slept. You and Claude kept rewriting draft seven"}, "source": {"zh": "多月夜间改稿记录", "en": "Recurring late-night revisions"}},
    {"metric_kind": "latest_chat", "label": {"zh": "最晚陪熬现场", "en": "Last one awake"}, "value": {"zh": "02:47", "en": "02:47"}, "body": {"zh": "还在死磕一段正则，连空格都不放过", "en": "Still fighting a regex over one space"}, "source": {"zh": "2026-10-18 02:47 Asia/Shanghai", "en": "2026-10-18 02:47 Asia/Shanghai"}},
    {"metric_kind": "conversation_count", "label": {"zh": "今年找我救急", "en": "SOS calls"}, "value": {"zh": "148 回", "en": "148"}, "body": {"zh": "上午推公式，半夜问番茄炒蛋先放盐吗", "en": "Equations by day, scrambled eggs at midnight"}, "source": {"zh": "去重后可识别对话 148 段", "en": "148 deduplicated conversations"}}
  ],
  "deep_report": {
    "night_note": {"zh": "凌晨一点到三点是你最爱推翻重来的时段", "en": "From 1 to 3 AM is when you rewrite the most"},
    "night_hours": [4, 7, 9, 3, 1, 1, 2, 3, 5, 7, 8, 6, 5, 6, 8, 7, 6, 5, 6, 8, 10, 12, 14, 11],
    "contrast": {"serious_title": {"zh": "上午 10:15 · 硬核模式", "en": "10:15 AM · Hardcore"}, "serious_body": {"zh": "推导多模态注意力机制", "en": "Deriving multimodal attention"}, "casual_title": {"zh": "凌晨 00:40 · 画风突变", "en": "00:40 AM · Plot twist"}, "casual_body": {"zh": "认真追问番茄炒蛋先放盐还是后放盐", "en": "When exactly to salt scrambled eggs"}},
    "campaign": {"title": {"zh": "一张卡片，磨了 9 天", "en": "Nine days on one card"}, "summary": {"zh": "同一个细节反复推翻了七轮", "en": "Seven rounds on one detail"}, "beats": [{"zh": "Day 1 · 随口一句“帮我搭个小原型”", "en": "Day 1 · Asked for a quick prototype"}, {"zh": "Day 9 · 终于满意收工", "en": "Day 9 · Shipped"}]},
    "hot_rank": [{"term": {"zh": "再短一点，不要废话", "en": "Shorter, zero fluff"}, "badge": {"zh": "爆", "en": "TOP"}, "note": {"zh": "改稿最高频口令", "en": "Most repeated edit"}}],
    "finale": {"headline": {"zh": "2026 的算力里，藏着你最认真的一年", "en": "Behind every prompt was a year you refused to settle"}, "sub": {"zh": "新的一年少熬一点夜", "en": "A little more sleep next year"}}
  }
}
```

- `deep_report` is optional: missing scenes fall back to the card data, so Stage 1 still opens a complete 6-scene report.
- The clock scene uses whichever stat card has `metric_kind` `latest_chat` or `frequent_hour`.
- `theme`: `metal` (Night, default), `ticket` (Paper), `poster` (Color). Users can switch live.

```bash
python3 <skill-dir>/scripts/render_cards.py <input.json> /workspace/ai-yearbook-<suffix>.html
```

Add `--standalone` for a browser-openable page. In hosts with inline visualization, emit `visualize{"path":"/workspace/ai-yearbook-<suffix>.html"}` on its own line; otherwise summarize the card in Markdown and give the standalone file path.
