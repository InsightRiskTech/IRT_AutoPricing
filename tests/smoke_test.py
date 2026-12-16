"""Smoke test for index.html against a fake monday.com API.

Runs the real page in headless Chrome, answers every call to api.monday.com
with made-up data, and checks the three tabs, formula batching and saving.

    pip install playwright && python -m playwright install chromium   (or use system Chrome)
    python tests/smoke_test.py [--shots DIR]
"""
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGE = (ROOT / "index.html").as_uri()
SHOTS = Path(sys.argv[sys.argv.index("--shots") + 1]) if "--shots" in sys.argv else None
BOARD = "18431174611"

# ---- fake board -----------------------------------------------------------

def col_type(cid):
    if cid.startswith("formula_"):
        return "formula"
    if cid.startswith(("numeric_", "number")):
        return "numbers"
    if cid.startswith("date"):
        return "date"
    if cid.startswith("single_select") or cid.startswith("color_"):
        return "status"
    if cid.startswith("multi_select"):
        return "dropdown"
    if cid.startswith("long_text"):
        return "long_text"
    if cid.startswith("email"):
        return "email"
    if cid.startswith("file"):
        return "file"
    if cid.startswith("location"):
        return "location"
    return "text"


def status_settings(labels):
    return json.dumps({"labels": {str(i): l for i, l in enumerate(labels)},
                       "labels_positions_v2": {str(i): i for i in range(len(labels))}})


SETTINGS = {
    "single_selectgsa9ht1": status_settings(["New", "Renovation", "Addition"]),
    "single_selectqe2ro5q": status_settings(["Apartment", "Condo", "Office", "Hotel"]),
    "single_select34nvm7x": status_settings(["Fire Resistive", "Wood Frame", "Other"]),
    "color_mm8jsdva": status_settings(["Complete", "Blocked", "Proposal Ready", "Ready to Do", "In Progress"]),
    "color_mm9yhv48": status_settings(["New - Not Sent", "New - Sent", "Reviewed - Sent", "Added to Accounts", "Archived"]),
    "multi_selectlzklrpij": json.dumps({"labels": [{"id": i, "name": n} for i, n in enumerate(
        ["Water", "Rate-of-Rise", "Non-camera Motion Detection", "CCTV"])]}),
}

# Values for project 1 (a 5% partner, like the Vox test line).
P1 = {
    "short_text436da0pu": "Example Tower", "emailogysr7qp": "pm@zurich.com",
    "multi_selectlzklrpij": "Water, CCTV", "formula_mm95n2tx": "zurich",
    "dategq49i71s": "2026-03-01", "date3vsq03am": "2028-06-30", "datescch7fn8": "", "datewmgfsjlr": "",
    "number72wp1ls1": "1", "single_select34nvm7x": "Wood Frame", "single_selectqe2ro5q": "Apartment",
    "single_selectgsa9ht1": "New", "numberwsmwegv1": "6", "numberoka11bhf": "1", "numberegu6ec8p": "120000",
    "long_textnk4z5xu8": "Six-storey wood frame over podium.", "long_textc1i7s6na": "",
    "filefwwyuc1m": "https://files.example.com/resource/Builders%20Risk%20Endorsement.pdf",
    "filepdghdkcy": "", "location4l0b5kts": "100 Main St, Boston, MA", "numeric_mm9qf7dn": "0",
    "color_mm8jsdva": "Ready to Do", "long_text_mm9k6rz6": "",
    "color_mm9yhv48": "New - Not Sent", "formula_mm9yx0nk": "Zurich",
    "long_text_mm9yft5x": "Dec 1: priced off schedule v2.", "long_text_mm9yetw8": "", "numeric_mm9qf7dn": "1",
    "numeric_mm9mbpg3": "", "numeric_mm9m5vmm": "35", "numeric_mm9p3vs1": "33", "numeric_mm9p8yrj": "60",
    "numeric_mm9p1dx9": "1100",
    "formula_mm8ysr9a": "8852", "formula_mm8yh79w": "15920", "formula_mm8yca57": "22388",
    "formula_mm8ywzbj": "814", "formula_mm8yzxj9": "925", "formula_mm8y1xxn": "1036",
    "formula_mm8ye832": "2050", "formula_mm8ykb65": "167", "formula_mm8yt1t0": "1855", "formula_mm8yvsge": "120",
    "formula_mm8ypfft": "3012", "formula_mm8ykw4m": "290", "formula_mm9qrhvb": "2203",
    "formula_mm8yawe1": "28", "formula_mm8y643y": "5", "formula_mm8yzbnj": "2", "formula_mm8y31cc": "1",
    "formula_mm8z6xrm": "1", "formula_mm9qz124": "2", "formula_mm8ytgm9": "15", "formula_mm8yfzr3": "13",
    "formula_mm8yn5sa": "1", "formula_mm8y9h2s": "2", "formula_mm9vd03y": "11", "formula_mm9v583e": "15",
    "formula_mm8yx6wm": "Medium", "formula_mm8y88h8": "18000", "formula_mm9p792q": "5",
    "formula_mm9whw0t": "Jul 26, 2027", "formula_mm9wtn2y": "Mar 9, 2027",
    "formula_mm9mtz7y": "MULTIPLE BUILDINGS of different sizes, shapes or types: requires additional review. Tax Rate is blank. ",
    "formula_mm9y6fyk": "Zero count: valves; check this is intended. 5% discount applied for Zurich (pm.x@zurich.com). Extension hardware share at default 2.5%. Modifiers: Sensors set to 15; Gateways set to 2; ",
}
ITEMS = {
    "1001": {"name": "Pat Example", "created_at": "2026-12-10T15:00:00Z", "values": P1},
    "1002": {"name": "Lisa Test", "created_at": "2026-12-09T15:00:00Z",
             "values": {"short_text436da0pu": "Test Park Hotel", "emailogysr7qp": "lisa@insightrisktec.com",
                        "formula_mm8yx6wm": "Large", "color_mm9yhv48": "New - Not Sent"}},
    "1003": {"name": "Old Test", "created_at": "2026-10-01T15:00:00Z",
             "values": {"short_text436da0pu": "Old Archived Job", "color_mm9yhv48": "Archived"}},
}
ALL_COLS = sorted(set(re.findall(r'"((?:formula|numeric|number|date|single_select|multi_select|long_text|email|file|location|short_text|color)[a-z0-9_]*)"',
                                 (ROOT / "index.html").read_text())))

calls = {"formula_batches": [], "mutations": [], "updates": []}
DOCS = {"1001": ["501"], "1002": [], "1003": []}   # DocuGen PDFs in the DocuGENtest column
S3 = "https://files-monday-com.s3.amazonaws.com/19386829/resources/{}/Auto-Quoter%20Form.pdf?response-content-disposition=attachment"
PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj "
       b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 300 200]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF")


def cv(cid, text, item_id=None):
    if cid == "file_mm8j4g1":
        files = [{"name": "Auto-Quoter Form.pdf", "assetId": int(a), "fileType": "ASSET"} for a in DOCS.get(item_id, [])]
        return {"id": cid, "type": "file", "text": "", "value": json.dumps({"files": files}) if files else None}
    t = col_type(cid)
    out = {"id": cid, "type": t, "text": text, "value": None}
    if t == "formula":
        out = {"id": cid, "type": t, "display_value": text}
    elif t == "date" and text:
        out["value"] = json.dumps({"date": text})
    elif t == "email" and text:
        out["value"] = json.dumps({"email": text, "text": text})
    elif t == "long_text":
        out["value"] = json.dumps({"text": text})
    return out


def answer(body):
    q, v = body["query"], body.get("variables", {})
    if "me {" in q:
        return {"me": {"id": "1", "name": "Tester"}}
    if "columns" in q:
        return {"boards": [{"columns": [{"id": c, "title": c, "type": col_type(c), "settings_str": SETTINGS.get(c, "{}")}
                                        for c in ALL_COLS]}]}
    if "items_page" in q:
        return {"boards": [{"items_page": {"cursor": None, "items": [
            {"id": k, "name": it["name"], "created_at": it["created_at"], "group": {"title": "NEW"},
             "column_values": [cv(c, it["values"].get(c, "")) for c in v["c"]]} for k, it in ITEMS.items()]}}]}
    if "assets(ids" in q:
        return {"assets": [{"id": a, "name": "Auto-Quoter Form.pdf", "public_url": S3.format(a),
                            "created_at": "2026-12-11T18:00:00Z"} for a in v["a"]]}
    if "change_multiple_column_values" in q:
        vals = json.loads(v["v"])
        calls["mutations"].append(vals)
        item = ITEMS[v["i"]]["values"]
        if (vals.get("color_mm8jsdva") or {}).get("label") == "Ready to Do":
            DOCS[v["i"]].append(str(600 + len(DOCS[v["i"]])))   # DocuGen makes a new PDF
        for k, x in vals.items():
            item[k] = x if isinstance(x, str) else (x or {}).get("label") or (x or {}).get("date") or (x or {}).get("text") or ""
        # Pretend monday recalculated: a sensor modifier of +4 adds $600 to every option.
        if "numeric_mm8yr2de" in vals:
            for k in ("formula_mm8ysr9a", "formula_mm8yh79w", "formula_mm8yca57"):
                item[k] = str(int(item[k]) + 600)
            item["formula_mm8yawe1"] = "32"
        return {"change_multiple_column_values": {"id": v["i"]}}
    if "create_update" in q:
        calls["updates"].append(v["t"])
        return {"create_update": {"id": "9"}}
    if "items(ids" in q:
        it = ITEMS[v["i"][0]]
        if "board { id }" in q:
            return {"items": [{"id": v["i"][0], "name": it["name"], "created_at": it["created_at"],
                               "updated_at": it["created_at"], "board": {"id": BOARD}, "group": {"title": "NEW"},
                               "column_values": [cv(c, it["values"].get(c, "")) for c in v["c"]]}]}
        if v["c"] != ["file_mm8j4g1"]:
            calls["formula_batches"].append(len(v["c"]))
        return {"items": [{"column_values": [cv(c, it["values"].get(c, ""), v["i"][0]) for c in v["c"]]}]}
    raise AssertionError("unexpected query: " + q[:120])


def handle(route):
    body = json.loads(route.request.post_data)
    assert route.request.headers.get("authorization") == "test-token"
    route.fulfill(status=200, content_type="application/json", body=json.dumps({"data": answer(body)}))


def shot(page, name):
    if SHOTS:
        SHOTS.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=str(SHOTS / f"{name}.png"), full_page=True)


def main():
    with sync_playwright() as p:
        kw = {}
        if Path("/usr/bin/google-chrome").exists():
            kw["executable_path"] = "/usr/bin/google-chrome"
        browser = p.chromium.launch(**kw)
        page = browser.new_page(viewport={"width": 1280, "height": 900}, accept_downloads=True)
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.route("https://api.monday.com/v2", handle)
        page.route("https://forms.monday.com/**", lambda r: r.fulfill(status=200, content_type="text/html",
                                                                        body="<h1 style='font-family:sans-serif'>monday form</h1>"))
        page.route("https://fonts.googleapis.com/**", lambda r: r.fulfill(status=200, body=""))
        page.route("https://files-monday-com.s3.amazonaws.com/**", lambda r: r.fulfill(
            status=200, body=PDF, headers={"Content-Type": "application/pdf", "Access-Control-Allow-Origin": "*"}))
        page.on("dialog", lambda d: d.accept())
        page.add_init_script("try{localStorage.setItem('irt.monday.token','test-token')}catch(e){}")

        page.goto(PAGE + "#review=1001")
        page.wait_for_selector(".card .big")
        assert page.inner_text(".card .big") == "$8,852", page.inner_text(".card .big")
        assert "2 warnings" in page.inner_text("#head .pop.w .badge"), page.inner_text("#head .pop.w .badge")
        assert "4 notes to review" in page.inner_text("#head .pop.n .badge"), page.inner_text("#head .pop.n .badge")
        assert not page.is_visible("#head .pop.w .panel")
        page.hover("#head .pop.w .badge")
        assert page.is_visible("#head .pop.w .panel")
        assert page.locator("#head .pop.w .panel li").count() == 2
        shot(page, "1b-warnings-popup")
        page.mouse.move(5, 5)
        page.click("#head .pop.n .badge")
        assert page.is_visible("#head .pop.n .panel")
        items = page.locator("#head .pop.n .panel li").all_inner_texts()
        assert items[1] == "5% discount applied for Zurich (pm.x@zurich.com).", items
        assert items[3] == "Modifiers: Sensors set to 15; Gateways set to 2", items
        page.keyboard.press("Escape")
        page.mouse.move(5, 5)
        assert not page.is_visible("#head .pop.n .panel")
        page.wait_for_selector("#verChip:has-text('PDF')")
        assert "Version 1" in page.inner_text("#verChip"), page.inner_text("#verChip")
        assert page.inner_text("#head .stage") == "New - Not Sent"
        assert "Template: Zurich" in page.inner_text("#head .facts")
        assert page.is_enabled("#markSent") and page.is_disabled("#moveAccounts")
        opts = page.inner_text("#project")
        assert "Old Archived Job" not in opts and "Test Park Hotel" in opts, opts
        page.check("#showArchived")
        assert "Old Archived Job" in page.inner_text("#project")
        page.uncheck("#showArchived")
        assert page.input_value('#head textarea[data-col="long_text_mm9yft5x"]') == "Dec 1: priced off schedule v2."
        assert calls["formula_batches"] and max(calls["formula_batches"]) <= 5, calls["formula_batches"]
        shot(page, "1-pricing")

        # Edit the sensor modifier and the tax rate, then save.
        page.fill('input[data-col="numeric_mm8yr2de"]', "4")
        page.fill('input[data-col="numeric_mm9mbpg3"]', "6.25")
        assert "2 unsaved changes" in page.inner_text("#saveCount")
        page.fill("#why", "GC asked for rooftop coverage")
        page.click("#save")
        page.wait_for_selector("text=Saved 3 changes")
        m = calls["mutations"][-1]
        assert m["numeric_mm8yr2de"] == "4" and m["numeric_mm9mbpg3"] == "6.25", m
        notes = m["long_text_mm9yft5x"]["text"]
        assert notes.startswith("Dec 1: priced off schedule v2.\n") and "Tester: GC asked for rooftop coverage [Leak sensors modifier: (blank) → 4; Tax rate: (blank) → 6.25]" in notes, notes
        assert page.input_value("#why") == ""
        assert "GC asked for rooftop coverage" in page.input_value('#head textarea[data-col="long_text_mm9yft5x"]')
        assert "Changed in IRT Auto-Pricing" in calls["updates"][-1]
        assert "Leak sensors modifier: (blank) → 4" in calls["updates"][-1], calls["updates"][-1]
        assert page.inner_text(".card .big") == "$9,452"
        assert "was $8,852" in page.inner_text(".card")
        shot(page, "2-after-save")

        # Details and pricing sit side by side and scroll separately; the header stays put.
        page.mouse.move(900, 600)
        page.mouse.wheel(0, 3000)   # page scrolls the brand header away, then the pricing column
        page.wait_for_timeout(300)
        page.mouse.wheel(0, 3000)
        page.wait_for_timeout(300)
        pr = page.eval_on_selector("#colPricing", "e => e.scrollTop")
        de = page.eval_on_selector("#colDetails", "e => e.scrollTop")
        top = page.eval_on_selector("#head .cards", "e => e.getBoundingClientRect().top")
        assert pr > 0 and de == 0, (pr, de)
        assert 0 <= top < 250, top
        if SHOTS:
            page.screenshot(path=str(SHOTS / "2b-split-scrolled.png"))

        # Regenerate the proposal: Status flips to In Progress and back to Ready to Do, rev # goes up,
        # and the new PDF is shown.
        n = len(calls["mutations"])
        page.click("#regen")
        page.wait_for_selector("#pdfBox #pvOpen", timeout=20000)
        new = calls["mutations"][n:]
        assert new[0] == {"color_mm8jsdva": {"label": "In Progress"}}, new
        assert new[1] == {"color_mm8jsdva": {"label": "Ready to Do"}, "numeric_mm9qf7dn": "2"}, new
        assert len(new) == 2, new   # status was already Ready to Do, so nothing to restore
        assert "version 2" in page.inner_text("#pdfBox")
        assert page.get_attribute("#pvOpen", "href") == S3.format(DOCS["1001"][-1])
        assert "Proposal regenerated" in calls["updates"][-1]
        shot(page, "2c-proposal")

        # Email submitter: saves the PDF with a clear name, opens an Outlook draft, then logs the send.
        page.context.route("https://outlook.office.com/**", lambda r: r.fulfill(status=200, body="outlook"))
        with page.context.expect_page() as pop:
            page.click("#pvEmail")
        draft = pop.value.url
        assert "to=pm%40zurich.com" in draft and "Updated%20proposal%3A%20Example%20Tower%20(version%202)" in draft, draft
        assert "Hi%20Pat" in draft, draft
        pop.value.close()
        assert "Draft opened for pm@zurich.com" in page.inner_text("#pdfBox .sendnote")
        page.click("#pvSent")
        page.wait_for_selector("text=Stage is now")
        assert calls["mutations"][-1] == {"color_mm9yhv48": {"label": "Reviewed - Sent"}}, calls["mutations"][-1]
        assert "Proposal version 2 reviewed and sent to pm@zurich.com" in calls["updates"][-1] and "by Tester" in calls["updates"][-1], calls["updates"][-1]
        shot(page, "2d-sent")
        page.click("#pvClose")
        assert page.inner_text("#head .stage") == "Reviewed - Sent"
        assert page.is_disabled("#markSent") and page.is_enabled("#moveAccounts")
        page.click("#moveAccounts")
        page.wait_for_selector("#head .stage:has-text('Added to Accounts')")
        assert calls["mutations"][-1] == {"color_mm9yhv48": {"label": "Added to Accounts"}}, calls["mutations"][-1]
        assert page.is_disabled("#moveAccounts")
        shot(page, "2e-accounts")
        page.click("#viewPdf")
        page.wait_for_selector("#pdfBox #pvOpen")
        assert "Latest proposal, version 2" in page.inner_text("#pdfBox")
        assert "Version 2" in page.inner_text("#verChip")
        page.keyboard.press("Escape")
        page.wait_for_selector("#pdfBox", state="detached")

        # Details: change a status and a date.
        page.select_option('select[data-col="single_selectgsa9ht1"]', "Renovation")
        page.fill('input[data-col="datescch7fn8"]', "2027-05-01")
        page.uncheck('[data-col="multi_selectlzklrpij"] input[value="CCTV"]')
        shot(page, "3-details-editing")
        page.click("#save")
        page.wait_for_selector("text=Saved 3 changes")
        assert calls["mutations"][-1] == {
            "single_selectgsa9ht1": {"label": "Renovation"},
            "datescch7fn8": {"date": "2027-05-01"},
            "multi_selectlzklrpij": {"labels": ["Water"]},
        }, calls["mutations"][-1]
        assert "Builders Risk Endorsement.pdf" in page.inner_text("#details")

        # Bad email is refused before anything is sent.
        n = len(calls["mutations"])
        page.fill('input[data-col="emailogysr7qp"]', "not-an-email")
        page.click("#save")
        page.wait_for_selector("#msg.err")
        assert "Submitter email" in page.inner_text("#msg"), page.inner_text("#msg")
        assert len(calls["mutations"]) == n

        # New Project tab shows the form.
        page.click("#discard")
        page.click("#tab-new")
        page.wait_for_selector("#formFrame[src*='forms.monday.com']")
        assert page.is_hidden("#pickerWrap")
        shot(page, "4-new-project")

        # Phone width.
        page.set_viewport_size({"width": 390, "height": 844})
        page.click("#tab-review")
        shot(page, "5-phone")

        assert not errors, errors
        browser.close()
    print("OK: formula batches", calls["formula_batches"], "| saves", len(calls["mutations"]))


if __name__ == "__main__":
    main()
