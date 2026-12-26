import sys
import json
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import publish


class PublishTests(unittest.TestCase):
    def test_parse_feed_keeps_source_link_but_marks_feed_text_private(self):
        xml = """<?xml version="1.0"?>
        <rss version="2.0"><channel><item>
          <title>Robótica na escola</title>
          <link>https://example.org/noticia</link>
          <pubDate>Mon, 02 Mar 2026 12:00:00 GMT</pubDate>
          <description>&lt;p&gt;Uma atividade de robótica educativa.&lt;/p&gt;</description>
        </item></channel></rss>""".encode("utf-8")
        result = publish.parse_feed(xml, "Fonte de teste", True)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["source"], "Fonte de teste")
        self.assertEqual(result[0]["_feed_text"], "Uma atividade de robótica educativa.")
        self.assertTrue(publish.is_relevant(result[0]))

    def test_parse_feed_does_not_keep_feed_text_when_source_disallows_it(self):
        xml = """<rss><channel><item>
        <title>Educação maker</title><link>https://example.org/maker</link>
        <pubDate>Mon, 02 Mar 2026 12:00:00 GMT</pubDate>
        <description>Trecho protegido.</description>
        </item></channel></rss>""".encode("utf-8")
        result = publish.parse_feed(xml, "Fonte", False)
        self.assertEqual(result[0]["_feed_text"], "")

    def test_summary_validator_rejects_an_eight_word_verbatim_copy(self):
        source = "Professores podem usar atividades maker para explorar problemas reais em sala de aula."
        copied = "Professores podem usar atividades maker para explorar problemas reais."
        self.assertTrue(publish.has_verbatim_overlap(copied, source))
        self.assertFalse(publish.has_verbatim_overlap(
            "A proposta aproxima a construção prática de questões do cotidiano dos alunos.", source
        ))

    def test_news_uses_original_article_link_and_only_the_generated_summary(self):
        article = {
            "title": "Projeto educativo amplia acesso a tecnologia",
            "url": "https://example.org/reportagem",
            "date": "2026-03-06",
            "source": "Fonte",
            "_feed_text": "Trecho de feed que não deve ser publicado.",
        }
        source = (
            "A reportagem descreve uma iniciativa de formação para professores. "
            "O projeto oferece atividades de tecnologia e apoio a escolas públicas."
        )
        response = json.dumps({
            "summaries": [{
                "index": 1,
                "summary": "Uma iniciativa oferece formação tecnológica e recursos pedagógicos a educadores de escolas públicas.",
            }]
        })
        with patch.object(publish, "fetch_article_content", return_value=source), \
                patch.object(publish, "ask_gemini", return_value=response):
            result = publish.summarize_news_articles([article])
        self.assertEqual(result[0]["url"], article["url"])
        self.assertIn("summary", result[0])
        self.assertNotIn("_feed_text", result[0])
        self.assertNotIn("excerpt", result[0])

    def test_news_omits_a_copied_summary_without_discarding_other_valid_items(self):
        articles = [
            {
                "title": "Matéria um",
                "url": "https://example.org/um",
                "date": "2026-03-06",
                "source": "Fonte",
            },
            {
                "title": "Matéria dois",
                "url": "https://example.org/dois",
                "date": "2026-03-06",
                "source": "Fonte",
            },
        ]
        sources = [
            "Professores podem usar atividades maker para explorar problemas reais em sala de aula.",
            "A notícia apresenta formação digital e novos recursos didáticos para educadores.",
        ]
        response = json.dumps({
            "summaries": [
                {
                    "index": 1,
                    "summary": "Professores podem usar atividades maker para explorar problemas reais.",
                },
                {
                    "index": 2,
                    "summary": "Educadores terão acesso a formação tecnológica e materiais para apoiar novas práticas.",
                },
            ]
        })
        with patch.object(publish, "fetch_article_content", side_effect=sources), \
                patch.object(publish, "ask_gemini", return_value=response):
            result = publish.summarize_news_articles(articles)
        self.assertEqual([item["url"] for item in result], ["https://example.org/dois"])

    def test_scheduled_topics_follow_monday_wednesday_friday(self):
        zone = publish.TIME_ZONE
        self.assertEqual(publish.select_job(datetime(2026, 3, 2, 18, tzinfo=zone))[:2],
                         ("ia", "IA na Educação"))
        self.assertEqual(publish.select_job(datetime(2026, 3, 4, 18, tzinfo=zone))[:2],
                         ("maker", "Maker e Robótica"))
        self.assertEqual(publish.select_job(datetime(2026, 3, 6, 18, tzinfo=zone))[:2],
                         ("noticias", "Geral"))

    def test_telegram_news_links_to_blog_and_group(self):
        post = {
            "id": "2026-03-06",
            "title": "Radar da semana",
            "items": [{
                "title": "Notícia de educação",
                "source": "Agência Brasil",
                "url": "https://example.org/noticia",
                "summary": "Uma síntese original sem copiar a matéria.",
            }],
        }
        text = publish.telegram_news_text(
            post, "https://example.github.io/lab", "https://t.me/lab"
        )
        self.assertIn("https://example.github.io/lab/#2026-03-06", text)
        self.assertIn("https://t.me/lab", text)
        self.assertIn("Agência Brasil", text)
        self.assertIn("Resumo: Uma síntese original sem copiar a matéria.", text)
        self.assertIn("https://example.org/noticia", text)

    def test_external_article_url_must_be_http_or_https(self):
        self.assertFalse(publish.is_safe_http_url("javascript:alert(1)"))
        self.assertTrue(publish.is_safe_http_url("https://example.org/article"))


if __name__ == "__main__":
    unittest.main()
