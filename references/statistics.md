# Statistics on the retrieved annual dataset

## Freeze and calculate locally

Freeze the deduplicated dataset before picking highlights. Compute counts, distributions, and clock extrema with a short local Python script rather than estimating from memory. Filter to the target reporting year using actual discussion timestamps.

## Supported user metrics (ordered by viral impact & reliability)

| Metric kind | Calculation | Card-face style & drawer disclosure |
| --- | --- | --- |
| `latest_chat` | Deduplicated precise user-message timestamps in local 18:00–05:59, maximizing `(hour * 60 + minute - 1080) % 1440`. | Card face: lively label (`最晚陪熬现场` / `Last One Awake`) + clock time (`02:47`). Drawer: exact date, timezone, and scope note. |
| `conversation_count` | Distinct verified conversation IDs with at least one dated interaction in the target year. | Card face: conversational label (`今年找我救急` / `SOS Calls`) + count (`148 回`). Drawer: note that count reflects deduplicated accessible conversations. |
| `task_duration` / `discussion_span` | Explicit elapsed duration for completed tasks, or earliest-to-latest span of an identified ongoing topic. | Card face: `年度死磕名场面` / `Longest Grudge` + span (`9 天`). Drawer: clarify wall-clock span versus continuous runtime. |
| `frequent_hour` | Deduplicated user messages grouped by local hour. | Card face: `灵感高发时刻` / `Peak Brain Hour` + hour (`23:00`). Drawer: sample size and timezone. |
| `active_days` | Distinct local dates with at least one dated user message. | Card face: `并肩打卡天数` / `Days Together`. Drawer: observed scope note. |
| `anecdote` | Grounded high-contrast topic pairing, recurring prompt habit, or memorable episode. | Card face: `年度精神跨度` / `Mental Whiplash`. Drawer: supporting dates/excerpts. |

## Strict exclusions

Never invent annual totals, account-wide rankings, or percentiles without a real comparison dataset. Never render retrieval bookkeeping (`检索覆盖月份`, `12 / 12`, `months searched`, `query count`, `deduplication rate`) as visible card statistics.
