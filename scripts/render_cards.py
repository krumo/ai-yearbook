#!/usr/bin/env python3
"""Validate an AI Yearbook JSON and render the shared card component (fixed-size card + in-place 6-scene report)."""
import argparse
import base64
import html
import json
from pathlib import Path
import re
import unicodedata
import uuid


PLATFORMS = {
    'chatgpt': {'accent': '#00e5a0', 'accent_light': '#86ffe0', 'accent_deep': '#046c4e', 'accent_2': '#38bdf8',
                'poster_bg': 'linear-gradient(160deg, #06211a 0%, #0d4537 56%, #071412 100%)', 'poster_ink': '#f2fffb', 'poster_accent': '#86ffe0'},
    'claude': {'accent': '#ff6b3d', 'accent_light': '#ffc4ab', 'accent_deep': '#b83c18', 'accent_2': '#f59e0b',
               'poster_bg': 'linear-gradient(160deg, #27130d 0%, #5c2516 56%, #180c09 100%)', 'poster_ink': '#fff7f3', 'poster_accent': '#ffc7ad'},
    'gemini': {'accent': '#6c7cff', 'accent_light': '#bcc6ff', 'accent_deep': '#3446c9', 'accent_2': '#c084fc',
               'poster_bg': 'linear-gradient(160deg, #111533 0%, #242e73 56%, #0d1024 100%)', 'poster_ink': '#f4f6ff', 'poster_accent': '#bcc6ff'},
    'deepseek': {'accent': '#2979ff', 'accent_light': '#94ccff', 'accent_deep': '#154ec1', 'accent_2': '#00e5ff',
                 'poster_bg': 'linear-gradient(160deg, #07152e 0%, #10326b 56%, #060e1f 100%)', 'poster_ink': '#f0f7ff', 'poster_accent': '#94ccff'},
    'kimi': {'accent': '#3b82f6', 'accent_light': '#93c5fd', 'accent_deep': '#1d4ed8', 'accent_2': '#22d3ee',
             'poster_bg': 'linear-gradient(160deg, #0b162c 0%, #19386b 58%, #070e1c 100%)', 'poster_ink': '#f1f5f9', 'poster_accent': '#93c5fd'},
    'doubao': {'accent': '#00c2ff', 'accent_light': '#8ae5ff', 'accent_deep': '#0274a6', 'accent_2': '#818cf8',
               'poster_bg': 'linear-gradient(160deg, #092033 0%, #114468 58%, #081521 100%)', 'poster_ink': '#f0faff', 'poster_accent': '#8ae5ff'},
    'qwen': {'accent': '#7c6cff', 'accent_light': '#c4bcff', 'accent_deep': '#4b3fd1', 'accent_2': '#38bdf8',
             'poster_bg': 'linear-gradient(160deg, #15123a 0%, #2d2577 58%, #0d0b24 100%)', 'poster_ink': '#f6f5ff', 'poster_accent': '#c4bcff'},
    'yuanbao': {'accent': '#f5b400', 'accent_light': '#ffe08a', 'accent_deep': '#b07d00', 'accent_2': '#38bdf8',
                'poster_bg': 'linear-gradient(160deg, #2a1f05 0%, #5c430a 58%, #1a1303 100%)', 'poster_ink': '#fffaf0', 'poster_accent': '#ffe08a'},
    'generic': {'accent': '#a855f7', 'accent_light': '#e0b3ff', 'accent_deep': '#6b21a8', 'accent_2': '#f43f5e',
                'poster_bg': 'linear-gradient(160deg, #171229 0%, #341d5c 58%, #100c1c 100%)', 'poster_ink': '#faf5ff', 'poster_accent': '#e0b3ff'},
}

AI_NAMES = {
    'chatgpt': ('ChatGPT', 'ChatGPT'), 'claude': ('Claude', 'Claude'), 'gemini': ('Gemini', 'Gemini'),
    'deepseek': ('DeepSeek', 'DeepSeek'), 'kimi': ('Kimi', 'Kimi'), 'doubao': ('豆包', 'Doubao'),
    'qwen': ('千问', 'Qwen'), 'yuanbao': ('元宝', 'Yuanbao'), 'generic': ('AI', 'AI'),
}

THEMES = ('metal', 'ticket', 'poster')
PERSONA_STYLES = ('night', 'researcher', 'creator', 'organizer', 'explorer')
DEFAULT_HOURS = [4, 7, 9, 3, 1, 1, 2, 3, 5, 7, 8, 6, 5, 6, 8, 7, 6, 5, 6, 8, 10, 12, 14, 11]

CARD_KINDS = frozenset({
    'persona', 'conversation_count', 'latest_chat', 'task_duration',
    'active_days', 'frequent_hour', 'message_count', 'discussion_span',
    'github_stars', 'anecdote',
})

PROCESS_METRIC = re.compile(
    r'检索覆盖|覆盖月份|覆盖月数|检索进度|搜索进度|检索完成率|检索成功率|'
    r'检索调用次数|查询次数|检索次数|已检索月份|已搜索月份|已查询月份|'
    r'检索月份数|检索月数|检索了.{0,8}个月|搜索了.{0,8}个月|'
    r'数据完整度|资料完整度|样本完整度|去重率|'
    r'(?:retrieval|search|query|data)[\s-]+(?:coverage|progress|completeness|success\s+rate|call\s+count)|'
    r'months?[\s-]+(?:searched|queried|covered|processed|scanned)|'
    r'(?:searched|queried|processed|scanned)\s+\d+\s+months?|'
    r'(?:deduplication|retrieval)[\s-]+rate',
    re.IGNORECASE,
)

DEFAULT_BEATS = [
    {'zh': '起手 · 随口一句“先搭个小版本看看”', 'en': 'Start · A casual “just a quick draft”'},
    {'zh': '拉扯 · 一轮轮追问细节，连标点都不放过', 'en': 'Middle · Round after round of detail fixes'},
    {'zh': '收官 · 拿到顺手的终版，归档收工', 'en': 'Finish · Landed a version that held up'},
]
RANK_BADGES = (('爆', 'TOP'), ('热', 'HOT'), ('熬', 'LATE'), ('新', 'NEW'))
RANK_NOTES = (('最高频口令', 'Most repeated'), ('去套话执念', 'Anti-fluff rule'), ('深夜习惯', 'Late-night habit'), ('拒绝废话', 'No filler'))


def check_no_process_metric(value, location):
    if PROCESS_METRIC.search(unicodedata.normalize('NFKC', str(value))):
        raise ValueError(
            f'{location}: process metrics cannot be yearbook highlights; '
            'choose a user activity highlight or grounded anecdote. Put methodology in source notes.'
        )


def req_pair(key, pair, limit=600):
    if not isinstance(pair, dict) or any(not isinstance(pair.get(l), str) or not pair[l].strip() for l in ('zh', 'en')):
        raise ValueError(f'{key} requires nonempty zh and en strings')
    if any(len(pair[l]) > limit for l in ('zh', 'en')):
        raise ValueError(f'{key} is too long for a card')
    return {'zh': pair['zh'].strip(), 'en': pair['en'].strip()}


def opt_pair(pair, fb_zh, fb_en, location):
    if isinstance(pair, dict) and all(isinstance(pair.get(l), str) and pair[l].strip() for l in ('zh', 'en')):
        out = {'zh': pair['zh'].strip()[:400], 'en': pair['en'].strip()[:400]}
    else:
        out = {'zh': fb_zh, 'en': fb_en}
    for l in ('zh', 'en'):
        if out[l]:
            check_no_process_metric(out[l], location)
    return out


def choose_platform(data):
    if data.get('platform') is not None:
        plat = str(data['platform']).strip().lower()
        if plat not in PLATFORMS:
            raise ValueError('platform must be one of: ' + ', '.join(PLATFORMS))
        return plat
    heading = data.get('heading')
    probe = ' '.join(str(heading.get(k, '')) for k in ('zh', 'en')).casefold() if isinstance(heading, dict) else ''
    for key, pattern in (('claude', r'claude'), ('gemini', r'gemini'), ('deepseek', r'deepseek'), ('kimi', r'kimi'),
                         ('doubao', r'doubao|豆包'), ('qwen', r'qwen|千问|通义'), ('yuanbao', r'yuanbao|元宝|混元'), ('chatgpt', r'chatgpt|\bgpt\b|openai')):
        if re.search(pattern, probe):
            return key
    return 'generic'


def choose_persona(data, hero):
    if data.get('persona_style') is not None:
        style = data['persona_style']
        if style not in PERSONA_STYLES:
            raise ValueError('persona_style must be one of: ' + ', '.join(PERSONA_STYLES))
        return style
    title = ' '.join(hero['value'][l] for l in ('zh', 'en')).casefold()
    for style, pattern in (
        ('night', r'深夜|夜猫|凌晨|熬夜|星夜|midnight|night|nocturnal|awake'),
        ('researcher', r'较真|研究|追问|刨根|推理|十万个|research|debat|analys|detective|rabbit'),
        ('creator', r'灵感|创作|创造|脑洞|发明|甲方|creat|idea|invent|maker'),
        ('organizer', r'效率|指挥|规划|清单|执行|监工|卷王|organizer|planner|efficien|wrangler'),
    ):
        if re.search(pattern, title):
            return style
    return 'explorer'


def validate_card(card, index):
    if not isinstance(card, dict):
        raise ValueError('Each card must be an object')
    kind = card.get('metric_kind')
    if kind is not None:
        if not isinstance(kind, str) or kind not in CARD_KINDS:
            raise ValueError(f'cards[{index}].metric_kind must describe a user activity or anecdote')
        if (index == 0) != (kind == 'persona'):
            raise ValueError('The first card is persona; the other two are user highlights')
    out = {f: req_pair(f'cards[{index}].{f}', card.get(f)) for f in ('label', 'value', 'body', 'source')}
    for f in ('label', 'value', 'body'):
        for l in ('zh', 'en'):
            check_no_process_metric(out[f][l], f'cards[{index}].{f}.{l}')
    out['kind'] = kind
    return out


def extract_year(data):
    for raw in (data.get('year'),) + tuple(
        (data.get(f) or {}).get(l) for f in ('heading', 'scope') for l in ('zh', 'en') if isinstance(data.get(f), dict)
    ):
        m = re.search(r'\b(20\d{2})\b', str(raw or ''))
        if m:
            return m.group(1)
    return '2026'


def extract_tags(data):
    if data.get('hot_tags') is not None:
        ht = data['hot_tags']
        if not isinstance(ht, dict) or not isinstance(ht.get('zh'), list) or not isinstance(ht.get('en'), list):
            raise ValueError('hot_tags requires zh and en string arrays')
        zh = [str(x).strip() for x in ht['zh'] if str(x).strip()][:5]
        en = [str(x).strip() for x in ht['en'] if str(x).strip()][:5]
        if not zh or not en:
            raise ValueError('hot_tags requires at least one tag in zh and en')
    elif isinstance(data.get('keywords'), dict):
        split = lambda s: [x.strip() for x in re.split(r'[·•,，/|]+', str(s)) if x.strip()][:5]
        zh = [t if t.startswith('#') else f'#{t}#' for t in split(data['keywords'].get('zh', ''))]
        en = [t if t.startswith('#') else f'#{t}' for t in split(data['keywords'].get('en', ''))]
    else:
        return [], []
    for tag in zh + en:
        check_no_process_metric(tag, 'hot_tags')
    return zh, en


def build_model(data):
    """Validate input and return the normalized data model consumed by the card component."""
    language = data.get('language', 'zh')
    if language not in ('zh', 'en'):
        raise ValueError('language must be zh or en')
    theme = data.get('theme', 'metal')
    if theme not in THEMES:
        raise ValueError('theme must be one of: ' + ', '.join(THEMES))
    platform = choose_platform(data)

    cards = data.get('cards')
    if not isinstance(cards, list) or len(cards) != 3:
        raise ValueError('Exactly three cards are required')
    hero, s1, s2 = (validate_card(c, i) for i, c in enumerate(cards))

    heading = req_pair('heading', data.get('heading'))
    scope = req_pair('scope', data.get('scope'))
    year = extract_year(data)
    zh_tags, en_tags = extract_tags(data)
    name_zh, name_en = AI_NAMES[platform]

    dr = data.get('deep_report') if isinstance(data.get('deep_report'), dict) else {}
    clock = next((c for c in (s1, s2) if c['kind'] in ('latest_chat', 'frequent_hour')), s1)
    other = s2 if clock is s1 else s1

    hours = dr.get('night_hours')
    if not (isinstance(hours, list) and len(hours) == 24 and all(isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0 for v in hours)):
        hours = DEFAULT_HOURS

    cx = dr.get('contrast') if isinstance(dr.get('contrast'), dict) else {}
    contrast = {
        'serious_title': opt_pair(cx.get('serious_title'), '白天 · 专注模式', 'DAYTIME · FOCUS', 'contrast'),
        'serious_body': opt_pair(cx.get('serious_body'), other['body']['zh'], other['body']['en'], 'contrast'),
        'casual_title': opt_pair(cx.get('casual_title'), '深夜 · 画风突变', 'MIDNIGHT · PLOT TWIST', 'contrast'),
        'casual_body': opt_pair(cx.get('casual_body'), clock['body']['zh'], clock['body']['en'], 'contrast'),
    }

    camp = dr.get('campaign') if isinstance(dr.get('campaign'), dict) else {}
    raw_beats = camp.get('beats') if isinstance(camp.get('beats'), list) else []
    beats = [opt_pair(b, '', '', 'campaign.beats') for b in raw_beats[:4]]
    beats = [b for b in beats if b['zh'] and b['en']] or DEFAULT_BEATS
    campaign = {
        'title': opt_pair(camp.get('title'), f'{other["label"]["zh"]} · {other["value"]["zh"]}',
                          f'{other["label"]["en"]} · {other["value"]["en"]}', 'campaign'),
        'summary': opt_pair(camp.get('summary'), '', '', 'campaign'),
        'beats': beats,
    }

    rank = []
    if isinstance(dr.get('hot_rank'), list):
        for item in dr['hot_rank'][:4]:
            if isinstance(item, dict):
                term = opt_pair(item.get('term'), '', '', 'hot_rank')
                if term['zh'] and term['en']:
                    i = len(rank)
                    rank.append({'term': term,
                                 'badge': opt_pair(item.get('badge'), *RANK_BADGES[i % 4], 'hot_rank'),
                                 'note': opt_pair(item.get('note'), '', '', 'hot_rank')})
    if not rank:
        pairs = list(zip(zh_tags, en_tags)) or [('#再短一点#', '#Shorter'), ('#说人话#', '#PlainEnglish'), ('#重写一版#', '#Redo')]
        rank = [{'term': {'zh': z.strip('#'), 'en': e.strip('#')},
                 'badge': {'zh': RANK_BADGES[i % 4][0], 'en': RANK_BADGES[i % 4][1]},
                 'note': {'zh': RANK_NOTES[i % 4][0], 'en': RANK_NOTES[i % 4][1]}} for i, (z, e) in enumerate(pairs[:4])]

    fin = dr.get('finale') if isinstance(dr.get('finale'), dict) else {}
    finale = {
        'headline': opt_pair(fin.get('headline'), f'{year} 的算力里，藏着你最认真的一年',
                             'Behind every prompt was a year you refused to settle', 'finale'),
        'sub': opt_pair(fin.get('sub'), '新的一年继续并肩折腾，少熬一点夜', 'Here is to sharper work and a little more sleep', 'finale'),
    }

    tip = None
    if data.get('tip_url'):
        url = str(data['tip_url']).strip()
        if not re.match(r'^https?://', url, re.IGNORECASE):
            raise ValueError('tip_url must start with http:// or https://')
        tip = {'url': url, 'label': opt_pair(data.get('tip_button'), '打赏', 'Tip', 'tip_button')}

    return {
        'lang': language, 'theme': theme, 'platform': platform, 'year': year,
        'ai_name': {'zh': name_zh, 'en': name_en},
        'persona_style': choose_persona(data, hero),
        'palette': PLATFORMS[platform],
        'title': heading,
        'brand': {'zh': f'{year} × {name_en.upper()}', 'en': f'{year} × {name_en.upper()}'},
        'scope': scope,
        'persona': {k: hero[k] for k in ('label', 'value', 'body')},
        'stats': [dict({k: c[k] for k in ('label', 'value', 'body')}, kind=c['kind'] or 'anecdote') for c in (s1, s2)],
        'tags': {'zh': zh_tags, 'en': en_tags},
        'deep': {
            'clock': {'label': clock['label'], 'value': clock['value'],
                      'note': opt_pair(dr.get('night_note'), clock['body']['zh'], clock['body']['en'], 'night_note')},
            'hours': hours, 'contrast': contrast, 'campaign': campaign, 'rank': rank, 'finale': finale,
        },
        'sources': [c['source'] for c in (hero, s1, s2)],
        'tip': tip,
    }


FONT_DIR = Path(__file__).resolve().parents[1] / 'assets' / 'fonts'
# key: (中文名, English name, family name used by the self-hosted H5 page)
FONT_META = {
    'serif': ('思源宋体 Black', 'Noto Serif Black', 'YB Serif'),
    'smiley': ('得意黑', 'Smiley Sans', 'YB Smiley'),
}
DEFAULT_FONT = 'serif'
# body-copy fonts (one weight each)
TEXT_FONT_META = {
    'textsans': ('思源黑体 Medium', 'Noto Sans Medium', 'YB Text Sans'),
}
DEFAULT_TEXT_FONT = 'textsans'
DEFAULT_NUM_FONT = 'smiley'


def _collect_text(node, out):
    if isinstance(node, str):
        out.append(node)
    elif isinstance(node, dict):
        for v in node.values():
            _collect_text(v, out)
    elif isinstance(node, list):
        for v in node:
            _collect_text(v, out)


def font_blob(key, chars):
    """Return woff2 bytes for one display font (all are SIL OFL, renamed subsets).

    With fontTools + brotli, only the glyphs this card uses are kept; otherwise the bundled
    common-character subset is returned unchanged.
    """
    path = FONT_DIR / f'{key}.woff2'
    if not path.exists():
        return None
    try:
        import io
        from fontTools import subset
        from fontTools.ttLib import TTFont
        font = TTFont(str(path))
        opts = subset.Options()
        opts.flavor = 'woff2'
        opts.layout_features = []
        opts.name_IDs = ['*']
        sub = subset.Subsetter(opts)
        sub.populate(text=''.join(sorted(chars)))
        sub.subset(font)
        buf = io.BytesIO()
        font.flavor = 'woff2'
        font.save(buf)
        return buf.getvalue()
    except Exception:
        return path.read_bytes()


def render(data, root_id=None, embed_font=True, fonts=None):
    """Render the component. `fonts` lists the font keys offered in the switcher (default: just the chosen font)."""
    model = build_model(data)
    if isinstance(data.get('pet'), int) and not isinstance(data.get('pet'), bool) and data['pet'] >= 0:
        model['pet'] = data['pet']
    font = data.get('font') or DEFAULT_FONT
    if font not in FONT_META:
        raise ValueError('font must be one of: ' + ', '.join(FONT_META))
    keys = [k for k in (fonts or [font]) if k in FONT_META]
    if font not in keys:
        keys.insert(0, font)
    rid = root_id or 'yearbook-' + uuid.uuid4().hex[:12]
    if not re.match(r'^[A-Za-z][\w-]{0,63}$', rid):
        raise ValueError('root_id must be a simple HTML id')
    template = (Path(__file__).resolve().parents[1] / 'assets' / 'cards.html').read_text(encoding='utf-8')

    faces, entries = [], []
    texts = []
    _collect_text(model, texts)
    chars = set(''.join(texts)) | set(chr(c) for c in range(0x20, 0x7f))
    chars |= set(re.findall(r'[\u3000-\u9fff\uff00-\uffef]', template))
    for k in keys:
        zh, en, h5_family = FONT_META[k]
        family = f'YBD-{rid}-{k}' if embed_font else h5_family
        if embed_font:
            blob = font_blob(k, chars)
            if blob is None:
                continue
            faces.append('@font-face{font-family:"%s";src:url(data:font/woff2;base64,%s) format("woff2");'
                         'font-display:swap;font-weight:400;font-style:normal;}' % (family, base64.b64encode(blob).decode('ascii')))
        entries.append({'key': k, 'label': {'zh': zh, 'en': en}, 'family': family})
    model['font'] = font if any(e['key'] == font for e in entries) else (entries[0]['key'] if entries else '')
    model['fonts'] = entries if len(entries) > 1 else []
    primary = next((e['family'] for e in entries if e['key'] == model['font']), 'PingFang SC')
    text_key = data.get('text_font') or DEFAULT_TEXT_FONT
    if text_key not in TEXT_FONT_META:
        raise ValueError('text_font must be one of: ' + ', '.join(TEXT_FONT_META))
    text_family = TEXT_FONT_META[text_key][2]
    if embed_font:
        blob = font_blob(text_key, chars)
        if blob is not None:
            text_family = f'YBT-{rid}'
            faces.append('@font-face{font-family:"%s";src:url(data:font/woff2;base64,%s) format("woff2");'
                         'font-display:swap;font-weight:100 900;font-style:normal;}' % (text_family, base64.b64encode(blob).decode('ascii')))
        else:
            text_family = 'PingFang SC'
    num_key = data.get('num_font') or DEFAULT_NUM_FONT
    num_family = primary
    if num_key in FONT_META and num_key != model['font']:
        num_family = FONT_META[num_key][2]
        if embed_font:
            nchars = set('0123456789:.,/%-+ ') | set(chr(c) for c in range(0x20, 0x7f))
            nblob = font_blob(num_key, nchars)
            if nblob is not None:
                num_family = f'YBN-{rid}'
                faces.append('@font-face{font-family:"%s";src:url(data:font/woff2;base64,%s) format("woff2");'
                             'font-display:swap;font-weight:400;font-style:normal;}' % (num_family, base64.b64encode(nblob).decode('ascii')))

    payload = (json.dumps(model, ensure_ascii=False, separators=(',', ':'))
               .replace('&', '\\u0026').replace('<', '\\u003c').replace('>', '\\u003e')
               .replace('\u2028', '\\u2028').replace('\u2029', '\\u2029'))
    replacements = {
        '__ROOT__': rid,
        '__LANG__': model['lang'],
        '__THEME__': model['theme'],
        '__PLATFORM__': model['platform'],
        '__DATA_JSON__': payload,
        '__DISPLAY_FAMILY__': primary,
        '__TEXT_FAMILY__': text_family,
        '__NUM_FAMILY__': num_family,
        '__FONT_FACE__': ''.join(faces),
    }
    pattern = re.compile('|'.join(re.escape(k) for k in replacements))
    return pattern.sub(lambda m: replacements[m.group()], template)


def wrap_standalone(fragment, title='AI 年鉴'):
    return (
        '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n<meta charset="UTF-8" />\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
        f'<title>{html.escape(title)}</title>\n'
        '<style>body{margin:0;min-height:100vh;display:grid;place-items:center;padding:28px 16px;'
        'background:radial-gradient(circle at 20% 0%,#f8f6f0 0%,#eceae2 60%,#e4e0d4 100%);}'
        '@media (prefers-color-scheme: dark){body{background:#0e0e12;}}</style>\n'
        f'</head>\n<body>\n{fragment}\n</body>\n</html>\n'
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--standalone', action='store_true', help='Wrap fragment in a standalone HTML document')
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding='utf-8'))
        if not isinstance(data, dict):
            raise ValueError('Input must be an object')
        result = render(data)
        if args.standalone:
            title = data.get('heading', {}).get(data.get('language', 'zh'), 'AI 年鉴')
            result = wrap_standalone(result, title=title)
    except (ValueError, KeyError) as error:
        parser.error(str(error))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(result, encoding='utf-8')
    print(args.output)


if __name__ == '__main__':
    main()
