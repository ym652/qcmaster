
import re
from pathlib import Path
from playwright.sync_api import sync_playwright

COURSE_URL = "https://nofist.viarezo.fr/course/174"
PDF_DIR = Path("annales_quiz")

KEYWORDS = re.compile(r"quiz|quizz|qcm", re.IGNORECASE)
YEAR_REGEX = re.compile(r"^(19|20)\d{2}$")


def normalize(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto(COURSE_URL)

    print("Connecte-toi si nécessaire.")
    input("Quand la page est chargée, appuie sur Entrée...")

    cards = page.locator("div.rounded-lg.border.bg-card")

    quizzes = []

    for i in range(cards.count()):
        card = cards.nth(i)

        title_link = card.locator('a[href^="/document/"]').first

        if title_link.count() == 0:
            continue

        title = title_link.inner_text().strip()

        if not KEYWORDS.search(title):
            continue

        text_badges = card.locator(
            "div.flex.flex-wrap.gap-1\\.5 span"
        ).all_inner_texts()

        year = next(
            (text.strip() for text in text_badges
             if YEAR_REGEX.fullmatch(text.strip())),
            None
        )

        if year:
            quizzes.append((title, year))
            print(f"[OK] {title} -> {year}")
        else:
            print(f"[!] Année introuvable : {title}")

    browser.close()


# ---------------- RENOMMAGE ----------------

pdf_files = list(PDF_DIR.glob("*.pdf"))

for title, year in quizzes:
    title_norm = normalize(title)

    for pdf in pdf_files:
        filename = pdf.stem
        filename_norm = normalize(filename)

        if title_norm not in filename_norm:
            continue

        # Ne pas toucher aux fichiers qui contiennent déjà une année
        if re.search(r"\b(?:19|20)\d{2}\b", filename):
            print(f"[SKIP] Année déjà présente : {pdf.name}")
            continue

        new_path = pdf.with_name(f"{filename}_{year}.pdf")

        if new_path.exists():
            print(f"[SKIP] Existe déjà : {new_path.name}")
            continue

        pdf.rename(new_path)
        print(f"[RENOMMÉ] {pdf.name} -> {new_path.name}")

print("\nTerminé.")
