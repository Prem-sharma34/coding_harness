import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tools import web_search as search_tool

FAKE_HTML = """
<a class="result__a" href="https://example.com/docs">Example Docs</a>
<a class="result__snippet">Official documentation for Example.</a>
<a class="result__a" href="https://example.com/blog">Example Blog</a>
<a class="result__snippet">A blog post about Example.</a>
"""


class WebSearchTests(unittest.TestCase):
    def test_empty_query_is_an_error(self):
        result = search_tool.web_search("")
        self.assertTrue(result.startswith("Error:"))

    @patch("tools.web_search.requests.post")
    def test_returns_title_url_and_snippet(self, post):
        response = Mock()
        response.text = FAKE_HTML
        response.raise_for_status = Mock()
        post.return_value = response

        result = search_tool.web_search("example docs")

        self.assertIn("Example Docs", result)
        self.assertIn("https://example.com/docs", result)
        self.assertIn("Official documentation", result)
        self.assertIn("Example Blog", result)

    @patch("tools.web_search.requests.post")
    def test_no_hits_returns_no_results(self, post):
        response = Mock()
        response.text = "<html><body>no hits</body></html>"
        response.raise_for_status = Mock()
        post.return_value = response

        result = search_tool.web_search("zzzz")

        self.assertIn("No results found", result)

    @patch("tools.web_search.requests.post")
    def test_http_failure_is_an_error(self, post):
        post.side_effect = requests.RequestException("timeout")

        result = search_tool.web_search("example")

        self.assertTrue(result.startswith("Error:"))

    @patch("tools.web_search.requests.post")
    def test_timeout_error_is_an_error(self, post):
        post.side_effect = requests.Timeout("Connection timed out")

        result = search_tool.web_search("example")

        self.assertTrue(result.startswith("Error:"))
        self.assertIn("timed out", result)


if __name__ == "__main__":
    unittest.main()
