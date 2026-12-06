import os
import re

from playwright.sync_api import expect, sync_playwright


def test_dashboard_consumes_the_live_backend():
    base_url = os.getenv("SLEEP_BASE_URL", "http://127.0.0.1:8000")
    channel = os.getenv("PLAYWRIGHT_CHANNEL") or None

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel)
        page = browser.new_page(viewport={"width": 390, "height": 844})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(base_url, wait_until="networkidle")
        expect(page.locator("#health")).to_contain_text("Servicio operativo")
        expect(page.locator("#total-rows")).to_have_text(re.compile(r"8[.\s]500"))
        expect(page.locator("#distribution li")).to_have_count(4)
        expect(page.locator("#per-class tr")).to_have_count(4)
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")

        with page.expect_response("**/api/example") as example:
            page.get_by_role("button", name="Cargar ejemplo").click()
        assert example.value.ok
        expect(page.locator("#age")).to_have_value(str(example.value.json()["age"]))

        with page.expect_response("**/api/predict") as prediction:
            page.get_by_role("button", name="Predecir categoría").click()
        assert prediction.value.ok
        assert prediction.value.request.method == "POST"
        category = prediction.value.json()["category"]
        expect(page.locator("#prediction-result")).to_have_text("Categoría estimada: " + category)

        page.locator("#limit").select_option("50")
        with page.expect_response("**/api/analyze") as analysis:
            page.get_by_role("button", name="Analizar muestra").click()
        assert analysis.value.ok
        assert analysis.value.request.post_data_json == {"limit": 50}
        summary = analysis.value.json()
        assert summary["rows_predicted"] == 50
        expect(page.locator("#batch-status")).to_have_text("50 predicciones generadas.")
        expect(page.locator("#batch-summary")).to_have_text(summary["ai_summary"]["text"])
        expect(page.locator("#batch-distribution li")).to_have_count(len(summary["predictions_by_category"]))
        assert not errors

        screenshot = os.getenv("SLEEP_SCREENSHOT")
        if screenshot:
            page.screenshot(path=screenshot, full_page=True)
        browser.close()
