"""Regression tests for the AI Yearbook model builder and component renderer."""
import unittest
from render_cards import PLATFORMS, build_model, render


def pair(zh, en=None):
    return {'zh': zh, 'en': en or zh}


def fixture():
    def card(kind, label, value, body='真实对话提炼的行为记录。'):
        return {'metric_kind': kind, 'label': label, 'value': value,
                'body': pair(body, 'Verified user highlight for this test.'), 'source': pair('来源说明', 'Source note')}
    return {
        'language': 'zh', 'platform': 'claude', 'theme': 'metal', 'persona_style': 'night', 'year': '2026',
        'heading': pair('2026 × CLAUDE 年鉴', '2026 × CLAUDE'),
        'scope': pair('截至 2026-12 · 基于本次可回溯对话', 'Through 2026-12 · Based on accessible chats'),
        'hot_tags': {'zh': ['#再短一点#', '#说人话#', '#别用破折号#'], 'en': ['#Shorter', '#PlainEnglish', '#NoDashes']},
        'cards': [
            card('persona', pair('年度人设', '2026 PERSONA'), pair('深夜死磕型赛博甲方', 'Midnight Perfectionist')),
            card('latest_chat', pair('最晚陪熬现场', 'LAST ONE AWAKE'), pair('02:47')),
            card('conversation_count', pair('今年找我救急', 'SOS CALLS'), pair('148 回', '148')),
        ],
    }


class RendererTests(unittest.TestCase):
    def test_all_platforms_and_themes(self):
        for plat in PLATFORMS:
            for theme in ('metal', 'ticket', 'poster'):
                with self.subTest(platform=plat, theme=theme):
                    data = fixture(); data['platform'] = plat; data['theme'] = theme
                    out = render(data)
                    self.assertIn(f'data-platform="{plat}"', out)
                    self.assertIn(f'data-theme="{theme}"', out)
                    self.assertIn('yb-frame', out)
                    model = build_model(data)
                    self.assertEqual(len(model['deep']['hours']), 24)
                    for key in ('clock', 'contrast', 'campaign', 'rank', 'finale'):
                        self.assertIn(key, model['deep'])

    def test_deep_report_custom_content(self):
        data = fixture()
        data['deep_report'] = {
            'contrast': {'serious_body': pair('梯度裁剪与注意力机制', 'Gradient clipping')},
            'hot_rank': [{'term': pair('说人话', 'Plain words'), 'badge': pair('爆', 'TOP')}],
        }
        self.assertIn('梯度裁剪与注意力机制', render(data))
        self.assertEqual(build_model(data)['deep']['rank'][0]['term']['zh'], '说人话')

    def test_clock_uses_latest_chat_card(self):
        data = fixture()
        data['cards'][1], data['cards'][2] = data['cards'][2], data['cards'][1]
        self.assertEqual(build_model(data)['deep']['clock']['value']['zh'], '02:47')

    def test_process_metrics_rejected(self):
        data = fixture(); data['cards'][1]['label']['zh'] = '检索覆盖月份'
        with self.assertRaisesRegex(ValueError, 'process metrics'):
            render(data)
        data = fixture(); data['deep_report'] = {'night_note': pair('本次检索进度 100%', 'Retrieval progress 100%')}
        with self.assertRaisesRegex(ValueError, 'process metrics'):
            render(data)
        data = fixture(); data['hot_tags']['zh'].append('#检索覆盖月份#')
        with self.assertRaisesRegex(ValueError, 'process metrics'):
            render(data)

    def test_legacy_json(self):
        data = fixture()
        for k in ('platform', 'theme', 'hot_tags'):
            data.pop(k)
        data['keywords'] = pair('追问 · 改稿 · 创造', 'Ask · Polish · Create')
        data['heading'] = pair('2026 ChatGPT 年鉴', '2026 ChatGPT')
        out = render(data)
        self.assertIn('data-platform="chatgpt"', out)
        self.assertIn('#追问#', out)

    def test_tip_and_escaping(self):
        data = fixture()
        data['tip_url'] = 'https://mbd.pub/o/demo'
        data['cards'][0]['body']['zh'] = '<script>alert(1)</script>深夜改稿'
        out = render(data)
        self.assertIn('https://mbd.pub/o/demo', out)
        self.assertNotIn('<script>alert(1)</script>', out)
        self.assertIn('\\u003cscript', out)
        bad = fixture(); bad['tip_url'] = 'javascript:alert(1)'
        with self.assertRaisesRegex(ValueError, 'http'):
            render(bad)

    def test_root_id(self):
        self.assertIn('id="yb-main"', render(fixture(), root_id='yb-main'))
        with self.assertRaises(ValueError):
            render(fixture(), root_id='"><x')


if __name__ == '__main__':
    unittest.main()
