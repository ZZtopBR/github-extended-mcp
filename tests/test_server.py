"""Offline tests: the GitHub API is replaced by a fake, no token or network needed.

Run: python -m unittest discover -s tests -v
"""

import json
import os
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from github_extended_mcp import server as s  # noqa: E402


class FakeResponse:
    def __init__(self, status, body=None, text=""):
        self.status_code = status
        self._body = body
        self.text = text or (json.dumps(body) if body is not None else "")

    def json(self):
        if self._body is None:
            raise ValueError("no json")
        return self._body


@mock.patch.dict(os.environ, {"GITHUB_TOKEN": "test-token"})
class ServerTest(unittest.TestCase):
    def fake(self, response):
        return mock.patch.object(s.requests, "request", return_value=response)

    def test_missing_token(self):
        with mock.patch.dict(os.environ, {"GITHUB_TOKEN": ""}):
            with self.assertRaises(RuntimeError):
                s._api("get", "/user")

    def test_request_shape(self):
        with self.fake(FakeResponse(200, {"login": "octo"})) as req:
            s._api("get", "/user")
        method, url = req.call_args.args
        self.assertEqual((method, url), ("GET", "https://api.github.com/user"))
        self.assertEqual(req.call_args.kwargs["headers"]["Authorization"], "token test-token")
        self.assertEqual(req.call_args.kwargs["timeout"], s.TIMEOUT)

    def test_create_gist(self):
        body = {"html_url": "https://gist.github.com/x/1", "id": "1"}
        with self.fake(FakeResponse(201, body)) as req:
            out = json.loads(s.create_gist(s.CreateGistIn(filename="a.py", content="print(1)", public=False)))
        self.assertEqual(out, {"status": "ok", "url": body["html_url"], "id": "1"})
        sent = req.call_args.kwargs["json"]
        self.assertEqual(sent["files"], {"a.py": {"content": "print(1)"}})
        self.assertFalse(sent["public"])

    def test_error_is_returned_not_raised(self):
        with self.fake(FakeResponse(404, text="Not Found")):
            out = json.loads(s.get_gist(s.GistIdIn(gist_id="nope")))
        self.assertEqual(out["status"], "error")
        self.assertEqual(out["code"], 404)

    def test_no_content_is_ok(self):
        with self.fake(FakeResponse(204)):
            out = json.loads(s.star_repo(s.StarRepoIn(owner="a", repo="b")))
        self.assertEqual(out, {"status": "ok"})

    def test_non_json_body(self):
        with self.fake(FakeResponse(200, text="plain")):
            self.assertEqual(s._api("get", "/x"), {"status": "ok", "body": "plain"})

    def test_update_profile_needs_a_field(self):
        with self.fake(FakeResponse(200, {})) as req:
            out = json.loads(s.update_profile(s.UpdateProfileIn()))
        self.assertEqual(out["status"], "error")
        req.assert_not_called()

    def test_update_profile_sends_only_given_fields(self):
        with self.fake(FakeResponse(200, {"login": "octo", "html_url": "u", "bio": "hi"})) as req:
            s.update_profile(s.UpdateProfileIn(bio="hi"))
        self.assertEqual(req.call_args.kwargs["json"], {"bio": "hi"})

    def test_list_notifications(self):
        n = {"id": "9", "reason": "mention", "subject": {"title": "T", "type": "Issue"},
             "repository": {"full_name": "a/b"}}
        with self.fake(FakeResponse(200, [n])):
            out = json.loads(s.list_notifications())
        self.assertEqual(out["notifications"][0]["repo"], "a/b")

    def test_ten_tools(self):
        import asyncio
        tools = asyncio.run(s.mcp.list_tools())
        self.assertEqual(len(tools), 10)


if __name__ == "__main__":
    unittest.main()