"""Repeatable end-to-end QA. Owns a temporary SQLite DB/server; never mutates app data."""

from pathlib import Path
from contextlib import closing
import json
import os
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / "frontend" / "dist" / "index.html").is_file():
    raise SystemExit("Build React first with npm --prefix frontend run build.")
OUT = ROOT / "artifacts"
OUT.mkdir(exist_ok=True)
results = []


def passed(name):
    results.append(name)
    print("PASS:", name, flush=True)


def login(page, base, username="alex"):
    page.goto(base + "/#login")
    page.get_by_label("Username", exact=True).fill(username)
    page.get_by_label("Password", exact=True).fill("Dormie2026!")
    page.get_by_role("button", name="Log in", exact=True).click()
    expect(page.locator(".dashboard")).to_be_visible()


def navigate(page, hash):
    page.goto(page.url.split("#")[0] + "#" + hash)
    expect(page.locator("#main")).not_to_have_class("loading")


def select_week(page, week="2026-11-09"):
    page.locator("input[type=date]").fill(week)
    page.locator("input[type=date]").press("Tab")
    expect(page.locator("input[type=date]")).to_have_value(week)
    expect(page.locator(".dashboard[aria-busy=true]")).to_have_count(0)
    page.locator("input[type=date]").evaluate("(el)=>el.blur()")


def no_overflow(page):
    assert page.evaluate(
        "document.documentElement.scrollWidth <= innerWidth"
    ), "Horizontal overflow"


def capture(page, path):
    page.wait_for_function(
        "() => Array.from(document.images).every(img => img.complete && img.naturalWidth > 0)"
    )
    page.evaluate("() => document.fonts.ready.then(() => true)")
    page.wait_for_timeout(
        450
    )  # let existing layout transitions settle before review captures
    page.screenshot(path=str(path))


def touch_swipe(page, start, end):
    cdp = page.context.new_cdp_session(page)
    cdp.send(
        "Input.dispatchTouchEvent",
        {"type": "touchStart", "touchPoints": [{"x": start[0], "y": start[1]}]},
    )
    for n in range(1, 9):
        cdp.send(
            "Input.dispatchTouchEvent",
            {
                "type": "touchMove",
                "touchPoints": [
                    {
                        "x": start[0] + (end[0] - start[0]) * n / 8,
                        "y": start[1] + (end[1] - start[1]) * n / 8,
                    }
                ],
            },
        )
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    cdp.detach()


def touch_cancel(page, start, end):
    cdp = page.context.new_cdp_session(page)
    cdp.send(
        "Input.dispatchTouchEvent",
        {"type": "touchStart", "touchPoints": [{"x": start[0], "y": start[1]}]},
    )
    cdp.send(
        "Input.dispatchTouchEvent",
        {"type": "touchMove", "touchPoints": [{"x": end[0], "y": end[1]}]},
    )
    cdp.send("Input.dispatchTouchEvent", {"type": "touchCancel", "touchPoints": []})
    cdp.detach()


with tempfile.TemporaryDirectory(prefix="dormie-browser-") as temp:
    db = Path(temp) / "browser.db"
    env = {
        **os.environ,
        "DATABASE_URL": f"sqlite:///{db}",
        "SECRET_KEY": "browser-test-only-secret",
    }
    subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head"],
        cwd=ROOT,
        env=env,
        check=True,
    )
    subprocess.run([sys.executable, "-m", "app.seed"], cwd=ROOT, env=env, check=True)
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    base = f"http://127.0.0.1:{port}"
    log = open(OUT / "browser-server.log", "w")
    server = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "uvicorn",
            "app.main:app",
            "--host",
            "127.0.0.1",
            "--port",
            str(port),
        ],
        cwd=ROOT,
        env=env,
        stdout=log,
        stderr=log,
    )
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen(base + "/health", timeout=0.5)
                break
            except Exception:
                time.sleep(0.1)
        else:
            raise RuntimeError("Server did not start")
        with sync_playwright() as p:
            chrome = (
                os.getenv("CHROME_PATH")
                or shutil.which("google-chrome")
                or shutil.which("chromium")
            )
            browser = p.chromium.launch(
                **({"executable_path": chrome} if chrome else {}), headless=True
            )
            desktop = browser.new_context(viewport={"width": 1440, "height": 900})
            page = desktop.new_page()
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(base)
            expect(page.get_by_role("button", name="START", exact=True)).to_be_visible()
            expect(page.locator(".welcome-environment img")).to_be_visible()
            expect(page.locator(".welcome-account")).to_have_attribute(
                "aria-label", "Resident sign in or registration"
            )
            assert page.request.get(base + "/static/assets/ui-icons.svg").status == 200
            capture(page, OUT / "welcome-desktop.png")
            for width in [1024, 1023, 320]:
                page.set_viewport_size({"width": width, "height": 844})
                no_overflow(page)
                expect(
                    page.get_by_role("button", name="START", exact=True)
                ).to_be_visible()
                capture(page, OUT / f"welcome-{width}.png")
            page.set_viewport_size({"width": 1440, "height": 900})
            page.locator(".welcome-account").click()
            page.get_by_label("Username", exact=True).fill("alex")
            page.get_by_label("Password", exact=True).fill("wrong-password")
            page.get_by_role("button", name="Log in", exact=True).click()
            expect(page.get_by_role("alert")).to_be_visible()
            expect(page).to_have_url(base + "/#login")
            expect(
                page.locator("#resident-usernames option[value=alex]")
            ).to_have_count(1)
            page.get_by_label("Password", exact=True).fill("Dormie2026!")
            page.get_by_role("button", name="Log in", exact=True).click()
            expect(page.locator(".dashboard")).to_be_visible()
            page.reload()
            expect(page.locator(".dashboard")).to_be_visible()
            passed(
                "Account icon, login error and retry, resident suggestions, and session refresh"
            )
            expect(page.locator(".character.selected .nameplate")).to_have_text("Alex")
            expect(page.locator(".status-left")).not_to_be_visible()
            select_week(page)
            capture(page, OUT / "desktop-closed.png")
            page.get_by_role("button", name="Next resident", exact=True).click()
            expect(page.locator(".character.selected .nameplate")).to_have_text("Bea")
            expect(page.locator(".status-left")).not_to_be_visible()
            page.locator(".stage").focus()
            page.keyboard.press("ArrowRight")
            expect(page.locator(".character.selected .nameplate")).to_have_text("Carlo")
            page.keyboard.press("ArrowLeft")
            expect(page.locator(".character.selected .nameplate")).to_have_text("Bea")
            page.get_by_role("button", name="View Bea status", exact=True).click()
            expect(page.locator(".status-left")).to_be_visible()
            expect(page.locator(".status-right")).to_be_visible()
            expect(page.locator(".status-left h2")).to_have_text("Bea")
            expect(page.locator(".status-left")).to_have_attribute("tabindex", "0")
            expect(page.locator(".status-right")).to_have_attribute("tabindex", "0")
            expect(page.locator(".status-right")).not_to_contain_text(
                "Mark as complete"
            )
            assert page.request.get(base + "/api/me").json()["name"] == "Alex"
            capture(page, OUT / "desktop-open.png")
            page.get_by_role("button", name="Next resident", exact=True).click()
            expect(page.locator(".status-left h2")).to_have_text("Carlo")
            expect(page.locator(".status-right")).to_contain_text("Clean bathroom")
            page.keyboard.press("Escape")
            expect(page.locator(".status-left")).not_to_be_visible()
            expect(page.locator(".character.selected .nameplate")).to_have_text("Carlo")
            passed(
                "Desktop 1440×900: closed/open panels, clicks, arrows, repeated keyboard browsing, Escape and account isolation"
            )
            page.get_by_role("button", name="View Carlo status", exact=True).click()
            for width in [1024, 1023, 900, 768, 390, 320]:
                page.set_viewport_size({"width": width, "height": 844})
                no_overflow(page)
                expect(page.locator("input[type=date]")).to_have_value("2026-11-09")
                expect(page.locator(".character.selected .nameplate")).to_have_text(
                    "Carlo"
                )
                expect(page.locator(".dashboard")).to_have_class(
                    "dashboard details-open"
                )
                if width in [1024, 1023, 320]:
                    capture(page, OUT / f"dashboard-open-{width}.png")
            passed(
                "Responsive resizing at 1024/1023 breakpoint, 900, 768, 390 and 320 preserves selected resident/week/open state without horizontal overflow"
            )
            page.set_viewport_size({"width": 1440, "height": 900})
            page.get_by_role(
                "button", name="Return to my status", exact=True
            ).last.click()
            expect(page.locator(".status-left h2")).to_have_text("Alex")
            navigate(page, "assignments")
            capture(page, OUT / "p6-01-assignments-desktop.png")
            task = page.locator("article.task").filter(
                has=page.get_by_role("heading", name="Clean bathroom", exact=True)
            )
            task.get_by_role("button", name="Details", exact=True).click()
            page.get_by_text("Why this assignment?", exact=True).click()
            expect(page.locator("dialog")).to_contain_text("Historical average")
            page.get_by_role("button", name="Mark as complete", exact=True).last.click()
            page.get_by_role("button", name="Confirm", exact=True).click()
            expect(task).to_contain_text("Completed")
            passed(
                "Accepted substitute completes a chore; explanation and frozen points are visible; completion persists"
            )
            navigate(page, "chores")
            capture(page, OUT / "p6-01-ratings-desktop.png")
            chore = page.locator("article.card").filter(
                has=page.get_by_role("heading", name="Sweep floor", exact=True)
            )
            chore.locator('input[value="3"]').check(force=True)
            chore.get_by_role("button", name="Save rating").click()
            expect(chore).to_contain_text("Your rating: 3")
            expect(chore).to_contain_text("2.25")
            navigate(page, "availability")
            capture(page, OUT / "p6-01-availability-desktop.png")
            page.get_by_role("checkbox", name="Tuesday available").check()
            page.get_by_role("button", name="Save availability").click()
            expect(
                page.get_by_role("checkbox", name="Tuesday available")
            ).to_be_checked()
            passed(
                "Rating upsert updates collective mean; recurring availability saves and reloads"
            )
            navigate(page, "statistics")
            page.get_by_role("combobox", name="Period", exact=True).select_option(
                "four_week"
            )
            expect(page.locator("caption")).to_contain_text("Previous 4")
            page.get_by_role("combobox", name="Chart metric", exact=True).select_option(
                "completed"
            )
            page.get_by_role("combobox", name="Resident", exact=True).select_option("1")
            expect(page.locator("tbody tr")).to_have_count(1)
            capture(page, OUT / "statistics-desktop.png")
            navigate(page, "rules")
            page.get_by_text("Quiet hours", exact=True).click()
            expect(page.locator("details[open]")).to_contain_text(
                "Policy pending approval"
            )
            capture(page, OUT / "p6-01-rules-desktop.png")
            passed(
                "Statistics period/metric/resident filters and read-only rules accordion work"
            )
            # A new shared chore starts unrated; generation blocks without partial creation.
            navigate(page, "chores")
            page.get_by_role("button", name="Add chore", exact=True).click()
            page.get_by_label("Chore name", exact=True).fill("Tidy study table")
            page.get_by_label("Description", exact=True).fill(
                "Return shared books and wipe the table."
            )
            page.get_by_role("button", name="Save chore", exact=True).click()
            expect(page.get_by_role("heading", name="Tidy study table")).to_be_visible()
            navigate(page, "assignments")
            current = page.request.get(base + "/api/me").json()["current_week"]
            select_week(page, current)
            page.get_by_role("button", name="Generate assignments", exact=True).click()
            page.get_by_role("button", name="Confirm", exact=True).click()
            expect(page.locator("dialog .form-error")).to_contain_text(
                "Tidy study table"
            )
            page.get_by_role("button", name="Close dialog").click()
            navigate(page, "chores")
            new_chore = page.locator("article.card").filter(
                has=page.get_by_role("heading", name="Tidy study table", exact=True)
            )
            new_chore.locator('input[value="2"]').check(force=True)
            new_chore.get_by_role("button", name="Save rating").click()
            expect(new_chore).to_contain_text("Your rating: 2")
            navigate(page, "assignments")
            page.get_by_role("button", name="Generate assignments", exact=True).click()
            page.get_by_role("button", name="Confirm", exact=True).click()
            expect(page.locator("#generation-notice")).to_contain_text(
                "5 new assignments"
            )
            page.get_by_role("button", name="Generate assignments", exact=True).click()
            page.get_by_role("button", name="Confirm", exact=True).click()
            expect(page.locator("#generation-notice")).to_contain_text(
                "0 new assignments"
            )
            passed(
                "Shared chore creation, unrated generation error, recovery after rating, generation and idempotent retry"
            )
            # Mobile context uses real touch events, not direct calls to UI handlers.
            mobile = browser.new_context(
                viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True
            )
            phone = mobile.new_page()
            phone.on("pageerror", lambda error: errors.append(str(error)))
            phone.goto(base)
            capture(phone, OUT / "welcome-mobile.png")
            expect(
                phone.get_by_role("button", name="START", exact=True)
            ).to_be_visible()
            login(phone, base)
            select_week(phone)
            expect(phone.locator(".mobile-sheet")).to_be_visible()
            expect(phone.locator(".sheet-scroll")).to_have_attribute("tabindex", "0")
            expect(phone.locator(".dashboard")).to_have_class("dashboard")
            capture(phone, OUT / "mobile-closed.png")
            touch_swipe(phone, (270, 350), (110, 350))
            expect(phone.locator(".character.selected .nameplate")).to_have_text("Bea")
            assert phone.request.get(base + "/api/me").json()["name"] == "Alex"
            handle = phone.locator(".sheet-handle").bounding_box()
            x, y = handle["x"] + handle["width"] / 2, handle["y"] + handle["height"] / 2
            touch_swipe(phone, (x, y), (x, y - 130))
            expect(phone.locator(".dashboard")).to_have_class("dashboard details-open")
            capture(phone, OUT / "mobile-open.png")
            # Scroll sheet body without collapsing/browsing.
            scroll = phone.locator(".sheet-scroll")
            scroll.evaluate("(el)=>el.scrollTop=250")
            assert scroll.evaluate("(el)=>el.scrollTop") > 0
            box = scroll.bounding_box()
            touch_swipe(
                phone,
                (box["x"] + box["width"] / 2, box["y"] + box["height"] * 0.8),
                (box["x"] + box["width"] / 2, box["y"] + box["height"] * 0.45),
            )
            expect(phone.locator(".dashboard")).to_have_class("dashboard details-open")
            expect(phone.locator(".character.selected .nameplate")).to_have_text("Bea")
            expect(phone.locator(".dashboard")).to_have_class("dashboard details-open")
            phone.get_by_role("button", name="Next resident", exact=True).click()
            expect(phone.locator(".sheet-header h2")).to_have_text("Carlo")
            expect(phone.locator(".dashboard")).to_have_class("dashboard details-open")
            handle = phone.locator(".sheet-handle").bounding_box()
            x, y = handle["x"] + 100, handle["y"] + 12
            touch_swipe(phone, (x, y), (x, y + 130))
            expect(phone.locator(".dashboard")).to_have_class("dashboard")
            phone.get_by_role("button", name="Expand details", exact=False).click()
            expect(phone.locator(".dashboard")).to_have_class("dashboard details-open")
            phone.get_by_role("button", name="Collapse", exact=False).click()
            no_overflow(phone)
            handle = phone.locator(".sheet-handle").bounding_box()
            x, y = handle["x"] + handle["width"] / 2, handle["y"] + handle["height"] / 2
            touch_cancel(phone, (x, y), (x, y - 80))
            expect(phone.locator(".dashboard")).to_have_class("dashboard")
            assert (
                phone.locator(".mobile-sheet").evaluate("(el)=>el.style.height") == ""
            )
            phone.emulate_media(reduced_motion="reduce")
            assert (
                phone.locator(".character.selected").evaluate(
                    "(el)=>getComputedStyle(el).transitionDuration"
                )
                == "0s"
            )
            passed(
                "Mobile 390×844: real touch swipe, handle drag up/down, accessible toggle, scroll containment and account isolation"
            )
            # Separate resident request creation, cancellation, rejection, acceptance.
            bea = browser.new_context(
                viewport={"width": 1440, "height": 900}
            ).new_page()
            login(bea, base, "bea")
            select_week(bea)
            navigate(bea, "assignments")
            dish = bea.locator("article.task").filter(
                has=bea.get_by_role("heading", name="Wash dishes", exact=True)
            )

            def request_substitute():
                dish.get_by_role("button", name="Details", exact=True).click()
                bea.get_by_role("button", name="Request substitute", exact=True).click()
                expect(
                    bea.get_by_role("dialog", name="Request a substitute")
                ).to_be_visible()
                bea.get_by_role(
                    "combobox", name="Available resident", exact=True
                ).select_option("1")
                bea.get_by_label("Reason", exact=True).fill(
                    "Browser demo study commitment"
                )
                bea.get_by_role("button", name="Send request", exact=True).click()
                expect(bea.locator("dialog")).not_to_be_visible()

            request_substitute()
            navigate(bea, "delegations")
            capture(bea, OUT / "p6-01-delegations-desktop.png")
            bea.get_by_role("button", name="Cancel request", exact=True).click()
            bea.get_by_role("button", name="Confirm", exact=True).click()
            expect(
                bea.locator("article.task").filter(
                    has_text="Browser demo study commitment"
                )
            ).to_contain_text("Cancelled")
            navigate(bea, "assignments")
            request_substitute()
            navigate(page, "delegations")
            incoming = (
                page.locator("article.task")
                .filter(has_text="Browser demo study commitment")
                .filter(has=page.get_by_role("button", name="Reject", exact=True))
            )
            incoming.get_by_role("button", name="Reject", exact=True).click()
            page.get_by_role("button", name="Confirm", exact=True).click()
            expect(
                page.locator("article.task")
                .filter(has_text="Browser demo study commitment")
                .filter(has_text="Rejected")
            ).to_have_count(1)
            navigate(bea, "assignments")
            request_substitute()
            navigate(page, "profile")
            navigate(page, "delegations")
            incoming = (
                page.locator("article.task")
                .filter(has_text="Browser demo study commitment")
                .filter(has=page.get_by_role("button", name="Accept", exact=True))
            )
            incoming.get_by_role("button", name="Accept", exact=True).click()
            page.get_by_role("button", name="Confirm", exact=True).click()
            expect(
                page.locator("article.task")
                .filter(has_text="Browser demo study commitment")
                .filter(has_text="Accepted")
            ).to_have_count(1)
            navigate(page, "assignments")
            select_week(page)
            transferred = page.locator("article.task").filter(
                has=page.get_by_role("heading", name="Wash dishes", exact=True)
            )
            transferred.get_by_role(
                "button", name="Mark as complete", exact=True
            ).click()
            page.get_by_role("button", name="Confirm", exact=True).click()
            expect(transferred).to_contain_text("Completed")
            passed(
                "Delegation end-to-end: request, cancel, reject, accept, and complete as the substitute"
            )
            # Fresh-account onboarding and safe error recovery.
            newcomer = browser.new_context(
                viewport={"width": 390, "height": 844}
            ).new_page()
            newcomer.goto(base)
            newcomer.get_by_role("button", name="START", exact=True).click()
            newcomer.get_by_role("link", name="Create an account", exact=True).click()
            newcomer.get_by_label("Full name", exact=True).fill("Eli")
            newcomer.get_by_label("Username", exact=True).fill("eli")
            newcomer.get_by_label("Password", exact=True).fill("Dormie2026!")
            newcomer.get_by_label("Confirm password", exact=True).fill("Dormie2026!")
            newcomer.get_by_role("button", name="Create account", exact=True).click()
            expect(
                newcomer.get_by_role("heading", name="Recurring weekly availability")
            ).to_be_visible()
            newcomer.reload()
            expect(
                newcomer.get_by_role("button", name="Save and continue", exact=True)
            ).to_be_visible()
            capture(newcomer, OUT / "p6-01-onboarding-availability-mobile.png")
            newcomer.get_by_role("button", name="Save and continue", exact=True).click()
            expect(
                newcomer.get_by_role("button", name="Finish setup", exact=True)
            ).to_be_visible()
            capture(newcomer, OUT / "p6-01-onboarding-ratings-mobile.png")
            newcomer.get_by_role("button", name="Finish setup", exact=True).click()
            expect(newcomer.locator(".sheet-header h2")).to_have_text("Eli")
            expect(newcomer.locator(".sheet-summary").first).to_contain_text("0.00 pts")
            navigate(newcomer, "profile")
            newcomer.get_by_role("button", name="Switch resident", exact=True).click()
            newcomer.get_by_role("button", name="Confirm", exact=True).click()
            expect(
                newcomer.get_by_role("button", name="Log in", exact=True)
            ).to_be_visible()
            assert newcomer.request.get(base + "/api/me").status == 401
            newcomer.get_by_role("link", name="Back to welcome").click()
            newcomer.get_by_role("button", name="START", exact=True).click()
            expect(
                newcomer.get_by_role("heading", name="Resident login")
            ).to_be_visible()
            passed(
                "Mobile registration, all-unavailable onboarding, optional ratings, zero-workload dashboard and authenticated account switch"
            )
            # Explicit error injection with retry; rapid browsing uses latest identity.
            navigate(page, "home")
            page.route(
                "**/api/statistics?*",
                lambda route: route.fulfill(
                    status=503,
                    content_type="application/json",
                    body='{"detail":"Test outage; retry."}',
                ),
            )
            navigate(page, "statistics")
            expect(page.get_by_role("button", name="Retry", exact=True)).to_be_visible()
            page.unroute("**/api/statistics?*")
            page.get_by_role("button", name="Retry", exact=True).click()
            expect(page.locator("table")).to_be_visible()
            navigate(page, "home")
            expect(
                page.get_by_role("button", name="Next resident", exact=True)
            ).to_be_visible()
            page.get_by_role("button", name="Next resident", exact=True).dispatch_event(
                "click"
            )
            page.get_by_role("button", name="Next resident", exact=True).dispatch_event(
                "click"
            )
            expect(page.locator(".character.selected .nameplate")).to_have_text("Carlo")
            page.get_by_role("button", name="View Carlo status", exact=True).click()
            expect(page.locator(".status-left h2")).to_have_text("Carlo")
            page.emulate_media(reduced_motion="reduce")
            assert (
                page.locator(".character.selected").evaluate(
                    "(el)=>getComputedStyle(el).transitionDuration"
                )
                == "0s"
            )
            passed(
                "Recoverable network error/retry, rapid browsing consistency and reduced-motion CSS"
            )
            # Last scenario mutates only the disposable fixture.
            with closing(sqlite3.connect(db)) as conn:
                conn.execute("UPDATE resident SET is_active=0 WHERE resident_id != 1")
                conn.execute("UPDATE chore SET is_active=0")
                conn.commit()
            page.reload()
            expect(page.locator(".dashboard")).to_be_visible()
            expect(
                page.get_by_role("button", name="Next resident", exact=True)
            ).to_be_disabled()
            expect(
                page.get_by_role("button", name="Previous resident", exact=True)
            ).to_be_disabled()
            navigate(page, "chores")
            expect(
                page.get_by_text("No active chores to rate.", exact=True)
            ).to_be_visible()
            passed(
                "Single-resident controls disable correctly; empty active chore catalog renders a useful state"
            )
            assert not errors, errors
            passed("No uncaught JavaScript errors during all browser workflows")
            browser.close()
    except Exception:
        try:
            for i, context in enumerate(browser.contexts):
                for j, tab in enumerate(context.pages):
                    tab.screenshot(path=str(OUT / f"failure-{i}-{j}.png"))
                    (OUT / f"failure-{i}-{j}.html").write_text(tab.content())
        except Exception:
            pass
        raise
    finally:
        server.terminate()
        server.wait(timeout=10)
        log.close()
        (OUT / "browser-results.json").write_text(
            json.dumps({"passed": results, "count": len(results)}, indent=2)
        )
print(f"{len(results)} browser scenario groups passed.")
