"""Nine deterministic pre-send QA checks for humans and agents.

Synthetic/test metadata only. This module has no CRM integration or activation capability.
The rule set remains the source of truth; UI layers must not duplicate decision logic.
"""
import json
import re
import sys
from datetime import datetime

ENGLISH_PRICE = re.compile(r"€\\s?\\d{1,3}(,\\d{3})*\\.\\d{2}")
LOCAL_PRICE = re.compile(r"\\d{1,3}(\\.\\d{3})*,\\d{2}\\s?€")
MARKET_RULES = {
    # Local quiet hours (send window) and whether English price formatting is acceptable.
    "default": {"window": ("08:00", "21:00"), "english_price_ok": False},
    "IE": {"window": ("08:00", "21:00"), "english_price_ok": True},
}


def rules_for(market):
    return MARKET_RULES.get(str(market).upper(), MARKET_RULES["default"])


def check_unsubscribe(d):
    html = str(d.get("html", ""))
    ok = bool(re.search(r'href\\s*=\\s*["\'][^"\']*unsubscribe[^"\']*["\']', html, re.I))
    return ok, "unsubscribe link present" if ok else "no unsubscribe link"


def check_legal_footer(d):
    html = str(d.get("html", ""))
    ok = bool(re.search(r'id\\s*=\\s*["\']legal-footer["\']', html, re.I))
    return ok, "legal footer present" if ok else "no market legal footer"


def check_price_locale(d):
    r = rules_for(d.get("market", ""))
    if ENGLISH_PRICE.search(str(d.get("html", ""))) and not r["english_price_ok"]:
        return False, "English price format in a local-format market"
    return True, "price format matches market"


def check_consent(d):
    ok = "marketing_optin" in d.get("audience_filters", [])
    return ok, "consent filter applied" if ok else "no marketing-consent filter"


def check_proof(d):
    ok = bool(d.get("proof_approved_by"))
    return ok, "proof signed off" if ok else "no proof sign-off"


def check_quiet_hours(d):
    start, end = rules_for(d.get("market", "") )["window"]
    raw_time = str(d.get("send_local_time", ""))
    try:
        # Strict HH:MM parsing prevents malformed values from passing via string comparison.
        send_time = datetime.strptime(raw_time, "%H:%M").time()
        start_time = datetime.strptime(start, "%H:%M").time()
        end_time = datetime.strptime(end, "%H:%M").time()
    except ValueError:
        return False, f"invalid local send time '{raw_time}'; expected HH:MM"
    ok = start_time <= send_time <= end_time
    return ok, f"sends at {raw_time} local" if ok else f"{raw_time} local is outside {start}-{end}"


def check_typology(d):
    ok = d.get("typology") not in (None, "", "none")
    return ok, "typology set" if ok else "no marketing typology"


def check_seeds(d):
    ok = len(d.get("seed_list", [])) > 0
    return ok, "seed list present" if ok else "no seed addresses"


def check_subject(d):
    subject = str(d.get("subject", ""))
    n = len(subject)
    return n <= 50, f"subject {n} chars" + ("" if n <= 50 else " (over 50: warning)")


CHECKS = [
    ("unsubscribe", check_unsubscribe, "error"),
    ("legal_footer", check_legal_footer, "error"),
    ("price_locale", check_price_locale, "error"),
    ("consent", check_consent, "error"),
    ("proof", check_proof, "error"),
    ("quiet_hours", check_quiet_hours, "error"),
    ("typology", check_typology, "error"),
    ("seeds", check_seeds, "error"),
    ("subject_length", check_subject, "warning"),
]


def run(delivery):
    results = []
    for name, fn, level in CHECKS:
        try:
            ok, msg = fn(delivery)
        except (KeyError, TypeError, AttributeError) as exc:
            # Missing/malformed required input must fail closed, never produce a PASS.
            ok, msg = False, f"invalid or missing input: {type(exc).__name__}"
        results.append({"check": name, "ok": ok, "level": level, "message": msg})
    blocking = [r for r in results if not r["ok"] and r["level"] == "error"]
    return {
        "delivery": delivery.get("id", "UNNAMED"),
        "market": delivery.get("market", "UNKNOWN"),
        "verdict": "BLOCK" if blocking else "PASS",
        "results": results,
    }


def main(path):
    with open(path, encoding="utf-8") as fh:
        deliveries = json.load(fh)
    exit_code = 0
    for delivery in deliveries:
        result = run(delivery)
        fails = [item["message"] for item in result["results"] if not item["ok"]]
        print(
            f"{result['market']}  {result['delivery']:<10} {result['verdict']:<5} "
            + ("; ".join(fails) or "all 9 checks passed")
        )
        exit_code |= result["verdict"] == "BLOCK"
    return int(exit_code)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "examples/deliveries.json"))
