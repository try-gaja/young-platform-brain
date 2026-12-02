import json, os, subprocess, unittest, urllib.error
from unittest import mock
from hs import Client, HubSpotError, NoKey, NoRedirect, read_token

class Fake:
    def __init__(self, answers):
        self.answers, self.calls = list(answers), []
    def __call__(self, method, url, body):
        self.calls.append((method, url, body))
        answer = self.answers.pop(0)
        if isinstance(answer, Exception):
            raise answer
        status, payload, headers = answer
        return status, headers, json.dumps(payload).encode()

def client(answers, sleeps=None, gap=0):
    fake = Fake(answers)
    record = sleeps.append if sleeps is not None else (lambda s: None)
    return Client(transport=fake, sleep=record, token="secret-token", gap=gap), fake

class ClientTest(unittest.TestCase):
    def test_get_returns_json(self):
        c, _ = client([(200, {"ok": 1}, {})])
        self.assertEqual(c.get("/x"), {"ok": 1})

    def test_search_total_asks_for_id_only(self):
        c, fake = client([(200, {"total": 42, "results": [{"id": "1"}]}, {})])
        self.assertEqual(c.search_total("contacts"), 42)
        body = json.loads(fake.calls[0][2])
        self.assertEqual(body["properties"], ["hs_object_id"])
        self.assertEqual(body["limit"], 1)

    def test_paged_follows_after(self):
        c, fake = client([
            (200, {"results": [1, 2], "paging": {"next": {"after": "2"}}}, {}),
            (200, {"results": [3]}, {}),
        ])
        self.assertEqual(c.paged("/crm/v3/owners", {"limit": 100}), [1, 2, 3])
        self.assertIn("after=2", fake.calls[1][1])

    def test_429_is_retried_then_raises(self):
        sleeps = []
        c, fake = client([(429, {}, {"Retry-After": "1"})] * 6, sleeps)
        with self.assertRaises(HubSpotError) as e:
            c.get("/crm/v3/objects/contacts")
        self.assertEqual(e.exception.status, 429)
        self.assertEqual(len(fake.calls), 6)
        self.assertEqual(sleeps, [1.0] * 5)

    def test_429_without_retry_after_waits_ten(self):
        sleeps = []
        c, _ = client([(429, {}, {}), (200, {"ok": 1}, {})], sleeps)
        c.get("/x")
        self.assertEqual(sleeps, [10.0])

    def test_5xx_is_retried(self):
        c, _ = client([(503, {}, {}), (200, {"ok": 1}, {})])
        self.assertEqual(c.get("/x"), {"ok": 1})

    def test_transport_error_is_retried(self):
        c, _ = client([urllib.error.URLError("reset"), (200, {"ok": 1}, {})])
        self.assertEqual(c.get("/x"), {"ok": 1})

    def test_transport_error_cap_raises(self):
        c, fake = client([TimeoutError("slow")] * 6)
        with self.assertRaises(HubSpotError) as e:
            c.get("/x")
        self.assertEqual(e.exception.status, 0)
        self.assertEqual(len(fake.calls), 6)

    def test_redirect_is_an_error(self):
        c, _ = client([(302, {}, {"Location": "https://elsewhere.example/"})])
        with self.assertRaises(HubSpotError) as e:
            c.get("/x")
        self.assertEqual(e.exception.status, 302)

    def test_redirect_handler_refuses(self):
        self.assertIsNone(NoRedirect().redirect_request(None, None, 302, "Found", {}, "https://elsewhere.example/"))

    def test_429_then_success(self):
        c, _ = client([(429, {}, {}), (200, {"total": 3}, {})])
        self.assertEqual(c.search_total("deals"), 3)

    def test_error_message_has_no_token(self):
        c, _ = client([(403, {"message": "token secret-token lacks scopes"}, {})])
        with self.assertRaises(HubSpotError) as e:
            c.get("/crm/v3/properties/leads")
        self.assertNotIn("secret-token", str(e.exception))
        self.assertEqual(e.exception.status, 403)

    def test_post_sends_body(self):
        c, fake = client([(200, {"lists": []}, {})])
        self.assertEqual(c.post("/crm/v3/lists/search", {"count": 500, "offset": 0}), {"lists": []})
        self.assertEqual(fake.calls[0][0], "POST")
        self.assertEqual(json.loads(fake.calls[0][2])["count"], 500)

    def test_calls_are_spaced(self):
        sleeps = []
        c, _ = client([(200, {"ok": 1}, {})], sleeps, gap=0.11)
        c.get("/x")
        self.assertEqual(sleeps, [0.11])

    def test_search_ids_windows_by_id(self):
        first = [{"id": str(i)} for i in range(1, 201)]
        c, fake = client([(200, {"results": first}, {}), (200, {"results": [{"id": "201"}, {"id": "202"}]}, {})])
        ids = c.search_ids("contacts", [{"propertyName": "x", "operator": "EQ", "value": "y"}])
        self.assertEqual(len(ids), 202)
        second = json.loads(fake.calls[1][2])
        filters = second["filterGroups"][0]["filters"]
        self.assertIn({"propertyName": "hs_object_id", "operator": "GT", "value": "200"}, filters)
        self.assertIn({"propertyName": "x", "operator": "EQ", "value": "y"}, filters)
        self.assertEqual(second["sorts"], [{"propertyName": "hs_object_id", "direction": "ASCENDING"}])
        self.assertNotIn("after", second)
        self.assertEqual(second["limit"], 200)

VAR = "ACME_CRM_KEY"

def without_var():
    return {k: v for k, v in os.environ.items() if k != VAR}

class TokenTest(unittest.TestCase):
    def test_token_read_from_the_variable_the_scope_names(self):
        with mock.patch.dict(os.environ, {VAR: "k-env"}), mock.patch("hs.keychain_token") as keychain:
            self.assertEqual(read_token({"token_env": VAR, "keychain_service": "acme-crm"}), "k-env")
            keychain.assert_not_called()

    def test_keychain_only_when_the_variable_is_absent(self):
        with mock.patch.dict(os.environ, without_var(), clear=True), mock.patch("hs.keychain_token", return_value="k-chain") as keychain:
            self.assertEqual(read_token({"token_env": VAR, "keychain_service": "acme-crm"}), "k-chain")
            keychain.assert_called_once_with("acme-crm")
        failed = subprocess.CalledProcessError(44, ["security"])
        with mock.patch.dict(os.environ, without_var(), clear=True), mock.patch("hs.keychain_token", side_effect=failed):
            with self.assertRaises(NoKey) as e:
                read_token({"token_env": VAR, "keychain_service": "acme-crm"})
            self.assertIn(VAR, str(e.exception))

    def test_no_key_names_the_variable(self):
        with mock.patch.dict(os.environ, without_var(), clear=True), mock.patch("hs.keychain_token") as keychain:
            with self.assertRaises(NoKey) as e:
                read_token({"token_env": VAR, "keychain_service": None})
            self.assertIn(VAR, str(e.exception))
            keychain.assert_not_called()
            with self.assertRaises(NoKey):
                Client()

if __name__ == "__main__":
    unittest.main()
