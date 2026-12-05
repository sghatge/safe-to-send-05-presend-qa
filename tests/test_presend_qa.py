import json
import unittest

from presend_qa import run

with open("examples/deliveries.json", encoding="utf-8") as fh:
    D = {d["market"]: d for d in json.load(fh)}


def failed(market):
    return {r["check"] for r in run(D[market])["results"] if not r["ok"]}


class PresendQaTest(unittest.TestCase):
    def test_clean_delivery_passes(self):
        self.assertEqual(run(D["HR"])["verdict"], "PASS")

    def test_si_missing_unsubscribe(self):
        self.assertEqual(failed("SI"), {"unsubscribe"})

    def test_at_missing_proof(self):
        self.assertEqual(failed("AT"), {"proof"})

    def test_gr_price_and_quiet_hours(self):
        self.assertEqual(failed("GR"), {"price_locale", "quiet_hours"})

    def test_hu_consent_and_subject_warning(self):
        self.assertEqual(failed("HU"), {"consent", "subject_length"})
        self.assertEqual(run(D["HU"])["verdict"], "BLOCK")

    def test_warning_alone_does_not_block(self):
        delivery = dict(D["HR"], subject="x" * 60)
        self.assertEqual(run(delivery)["verdict"], "PASS")

    def test_quiet_hours_accepts_boundaries(self):
        for value in ("08:00", "21:00"):
            with self.subTest(value=value):
                delivery = dict(D["HR"], send_local_time=value)
                self.assertEqual(run(delivery)["verdict"], "PASS")

    def test_quiet_hours_rejects_outside_window(self):
        for value in ("07:59", "21:01"):
            with self.subTest(value=value):
                delivery = dict(D["HR"], send_local_time=value)
                self.assertIn("quiet_hours", {
                    item["check"] for item in run(delivery)["results"] if not item["ok"]
                })

    def test_quiet_hours_rejects_malformed_time(self):
        for value in ("9:00", "25:00", "not-a-time", ""):
            with self.subTest(value=value):
                delivery = dict(D["HR"], send_local_time=value)
                result = run(delivery)
                self.assertEqual(result["verdict"], "BLOCK")
                quiet_result = next(item for item in result["results"] if item["check"] == "quiet_hours")
                self.assertFalse(quiet_result["ok"])

    def test_missing_required_fields_fail_closed(self):
        delivery = {"id": "INCOMPLETE", "market": "HR"}
        result = run(delivery)
        self.assertEqual(result["verdict"], "BLOCK")
        self.assertEqual(len(result["results"]), 9)

    def test_html_attribute_matching_is_case_insensitive(self):
        delivery = dict(
            D["HR"],
            html='<A HREF="https://example.test/UNSUBSCRIBE">Opt out</A><DIV ID="LEGAL-FOOTER">Legal</DIV>',
        )
        result = run(delivery)
        failed_checks = {item["check"] for item in result["results"] if not item["ok"]}
        self.assertNotIn("unsubscribe", failed_checks)
        self.assertNotIn("legal_footer", failed_checks)


if __name__ == "__main__":
    unittest.main()
