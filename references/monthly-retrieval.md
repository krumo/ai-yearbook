# Monthly retrieval and evidence merging (Cross-Platform)

## Plan the calendar window

Use the user-requested year and client-local current date; default to the current year. For a past year, plan January–December; for the current year, January through the current month ending now. Never search future months.

Use half-open windows (month start inclusive, next month start exclusive). Preserve the known IANA timezone and DST rules when converting real timestamps; if timezone is unknown, preserve source timezone and skip local clock claims.

## Adapt to the active host

- **Hosts with monthly personal history search (such as ChatGPT Personal Context or equivalent memory/history connectors)**: send one self-contained query per elapsed month in batches of at most 3 concurrent calls (`Promise.allSettled`), inspecting all responses. Allow at most 2 follow-up calls for failed months or fact checks.
- **User-supplied exports (ChatGPT `conversations.json`, Claude `conversations.json`, Gemini Takeout, DeepSeek/Kimi export)**: parse actual dated records locally with Python by month instead of searching externally.
- **Hosts with limited context/memories only**: use accessible conversation history and dated memories honestly, disclose the narrower scope in the collapsed drawer, and never claim monthly retrieval ran.

## Track and deduplicate

Keep an internal ledger (never exposed as card highlights): `requested_month`, `status`, `source_month`, `source_id`, `timestamp`, `claim`, `wording`.
1. Deduplicate by stable message/conversation ID first, otherwise by timestamp + normalized excerpt.
2. Merge paraphrased memories with their originating messages.
3. Never treat empty query responses as proof of zero usage, and never turn retrieval coverage (such as `12 / 12`) into a user achievement.
4. Keep the card face engaging and concise; list unresolved months or scope caveats quietly in the collapsed source drawer.
