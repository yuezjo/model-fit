"""Additional synthetic permission, provenance and consistency cases."""
import asyncio
import json
from itertools import permutations
import unittest

from test_discover import discover, model, page


class CatalogTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.thread = dict(id="here", model="Selected", reasoningEffort="medium",
                           accountId="account-X", modelProvider="home")

    async def query(self, *pages, thread=None):
        batch = iter(pages)

        async def stub(method, params):
            if method == "thread/read":
                return {"thread": self.thread} if thread is None else thread
            if method == "model/list":
                self.assertNotIn("accountId", params)
                return next(batch)
            self.assertIn(method, ["initialize", "initialized"])
            return {}

        out = await discover.inspect(stub, "here")
        self.assertNotIn("account-", json.dumps(out))
        return out

    async def test_malformed_envelopes_cannot_invent_a_catalog(self):
        for malformed in (False, [], "unusable"):
            with self.subTest(response=malformed):
                self.assertEqual(await self.query(thread=malformed), discover.empty())
                self.assertEqual((await self.query(malformed))["coverage"], "unknown")
                partial = await self.query(page(model("Good", "low"), cursor="c"), malformed)
                self.assertEqual(partial["coverage"], "partial")
                self.assertEqual(partial["models"], [dict(model="Good", efforts=["low"])])

    async def test_wrong_or_unknown_account_and_wrong_provider(self):
        for mismatch in ({"modelProvider": "foreign"}, {"accountId": "account-Y"}):
            out = await self.query(page(model("Local", "low"),
                                        model("External", "medium", **mismatch)))
            self.assertEqual(out["models"], [dict(model="Local", efforts=["low"])])
            self.assertEqual(out["coverage"], "partial")
            second = dict(page(model("Other", "high")), **mismatch)
            mixed = await self.query(page(model("Home", "medium"), cursor="more"), second)
            self.assertEqual(mixed["models"], [dict(model="Home", efforts=["medium"])])
            self.assertEqual(mixed["coverage"], "partial")
        self.thread.pop("accountId")
        out = await self.query(page(model("Other", "high", accountId="account-X")))
        self.assertFalse(out["models"])

    async def test_denied_duplicates_do_not_reappear_on_another_page(self):
        for flags in ({"hidden": True}, {"disabled": True}, {"available": False},
                      {"enabled": False}, {"blocked": True}, {"available": None}):
            for a, b in permutations([model("D", "high", **flags), model("D", "medium")]):
                with self.subTest(flags=flags):
                    out = await self.query(page(a, cursor="again"), page(b, model("Safe", "low")))
                    self.assertEqual(out["models"], [dict(model="Safe", efforts=["low"])])
                    self.assertEqual(out["coverage"], "partial")

    async def test_a_blocked_effort_does_not_disable_another_effort(self):
        choices = model("Lake", "low", "high")
        choices["supportedReasoningEfforts"][1]["disabled"] = True
        for a, b in permutations([choices, model("Lake", "high")]):
            out = await self.query(page(a, b, model("Rock", "high")))
            self.assertEqual(out["models"], [
                dict(model="Lake", efforts=["low"]), dict(model="Rock", efforts=["high"])])
            self.assertEqual(out["coverage"], "partial")

    async def test_unavailable_efforts_are_distinct_from_unknown_efforts(self):
        item = model("Lake", "low")
        item["supportedReasoningEfforts"][0]["available"] = False
        out = await self.query(page(item, model("Unknown"), model("Other", "high")))
        self.assertEqual(out["models"], [
            dict(model="Unknown", efforts=[]), dict(model="Other", efforts=["high"])])
        self.assertEqual(out["coverage"], "partial")

    async def test_associated_id_is_not_a_fallback_for_malformed_model(self):
        bad = model("untrusted\nmetadata", "medium", id="fallback")
        valid = model("right", "low", id="valid")
        del valid["model"]
        out = await self.query(page(bad, valid))
        self.assertEqual(out["models"], [dict(model="valid", efforts=["low"])])
        self.assertEqual(out["coverage"], "partial")

    async def test_partial_or_stale_pages_cannot_be_complete(self):
        for signal in ({"partial": True}, {"complete": False}):
            out = await self.query(dict(page(model("Available", "low")), **signal))
            self.assertEqual(out["coverage"], "partial")
            self.assertEqual(out["models"], [dict(model="Available", efforts=["low"])])
        out = await self.query(dict(page(model("Old", "low")), stale=True))
        self.assertFalse(out["models"])
        self.assertEqual(out["coverage"], "unknown")

    async def test_hidden_unauthorized_and_malformed_effort_labels_are_excluded(self):
        item = model("Visible", "low", "high", "max", "medium", "invalid\nlabel")
        for opt, flags in zip(item["supportedReasoningEfforts"][1:],
                              [{"hidden": True}, {"accountId": "account-Y"}, {"blocked": True}]):
            opt.update(flags)
        out = await self.query(page(item))
        self.assertEqual(out["models"], [dict(model="Visible", efforts=["low"])])
        self.assertEqual(out["coverage"], "partial")
        self.assertEqual(out["current"], dict(model="Selected", effort="medium"))

    async def test_default_does_not_fill_an_unknown_field(self):
        self.thread.pop("reasoningEffort")
        out = await self.query(page(model("Selected", "high", isDefault=True,
                                          defaultReasoningEffort="high")))
        self.assertEqual(out["current"], dict(model="Selected", effort=None))


if __name__ == "__main__":
    unittest.main()
