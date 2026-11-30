"""Exercise the live demo in Edge on the disposable Windows CI runner."""
from pathlib import Path
from secrets import token_urlsafe

from playwright.sync_api import expect, sync_playwright

from app import app


def main():
    password = token_urlsafe(24)
    cli = app.test_cli_runner()
    created = cli.invoke(args=["create-admin", "demo-ci"], input=f"{password}\n{password}\n")
    if created.exit_code:
        raise RuntimeError("Could not create disposable demo account") from created.exception
    print("Administrator creation verified.")

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="msedge")
        page = browser.new_page(viewport={"width": 1280, "height": 900})
        page.goto("http://127.0.0.1:5000")
        page.locator('[name="username"]').fill("demo-ci")
        page.locator('[name="password"]').fill(password)
        page.locator('button[type="submit"]').click()
        page.get_by_role("link", name="ИИ-помощник").click()
        question = page.get_by_label("Ваш вопрос")
        question.fill("Хочу просто попробовать загрузку. Где взять файл, если своих данных нет?")
        page.get_by_role("button", name="Найти ответ").click()
        answer = page.locator("#help-answer")
        expect(answer.get_by_role("heading")).to_have_text("Попробовать импорт на учебном файле")
        expect(answer).to_contain_text("Ответ из справки, подобранный ИИ")
        page.screenshot(path=str(Path("instance") / "windows-demo.png"), full_page=True)
        answer.get_by_role("link", name="Открыть импорт CSV").click()
        expect(page.get_by_role("heading", name="Импорт обезличенных тестовых показателей (CARD-20)")).to_be_visible()
        download = page.get_by_role("link", name="Скачать пример CSV с синтетическими данными")
        with page.expect_download():
            download.click()
        browser.close()
    print("Windows Edge: login, live local MiniLM response, navigation and sample CSV download verified.")


if __name__ == "__main__":
    main()
