import re
import requests
from pathlib import Path
from playwright.sync_api import sync_playwright

COURSE_URL = "https://nofist.viarezo.fr/course/174"
PDF_DIR = Path("annales_quiz")

KEYWORDS = re.compile(r"quiz|quizz|qcm", re.IGNORECASE)
YEAR_REGEX = re.compile(r"^(19|20)\d{2}$")

PDF_DIR.mkdir(exist_ok=True)


def clean_filename(name):
    """Nettoie un nom pour en faire un nom de fichier Windows valide."""
    name = re.sub(r'[<>:"/\\|?*]', "_", name)
    name = re.sub(r"\s+", " ", name)
    return name.strip()


def get_year(card):
    """Récupère l'année parmi les badges de la carte."""
    badges = card.locator(
        "div.flex.flex-wrap.gap-1\\.5 span"
    ).all_inner_texts()

    for badge in badges:
        badge = badge.strip()

        if YEAR_REGEX.fullmatch(badge):
            return badge

    return None


with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()

    page.goto(COURSE_URL)

    print("Connecte-toi si nécessaire.")
    input("Quand la page est chargée, appuie sur Entrée...")

    # Récupération des cookies de session pour requests
    cookies = {
        cookie["name"]: cookie["value"]
        for cookie in context.cookies()
    }

    session = requests.Session()
    session.cookies.update(cookies)

    # Cartes de documents du cours
    cards = page.locator("div.rounded-lg.border.bg-card")

    for i in range(cards.count()):
        card = cards.nth(i)

        title_link = card.locator('a[href^="/document/"]').first

        if title_link.count() == 0:
            continue

        title = title_link.inner_text().strip()

        # Ne garder que les quiz / QCM / quizz
        if not KEYWORDS.search(title):
            continue

        # Récupérer l'année sur la carte
        year = get_year(card)

        if year is None:
            print(f"[!] Année introuvable : {title}")
            year = "annee_inconnue"

        print(f"\nDocument : {title} ({year})")

        # Trouver les boutons Sujet / Correction
        download_links = card.locator(
            'a[href*="/download_document/"], '
            'a[href*="/download_correction/"]'
        )

        links = []

        for j in range(download_links.count()):
            link = download_links.nth(j)

            href = link.get_attribute("href")
            text = link.inner_text().strip().lower()

            if "correction" in text or "corrigé" in text:
                links.append(("Correction", href))

            elif "sujet" in text:
                links.append(("Sujet", href))

        # Correction en priorité, sujet en secours
        links.sort(key=lambda x: 0 if x[0] == "Correction" else 1)

        for file_type, href in links:
            url = "https://nofist.viarezo.fr" + href

            filename = clean_filename(
                f"{title}_{file_type}_{year}.pdf"
            )

            filepath = PDF_DIR / filename

            if filepath.exists():
                print(f"[SKIP] Déjà téléchargé : {filename}")
                continue

            print(f"Téléchargement : {filename}")

            try:
                response = session.get(url, timeout=60)

                if response.status_code != 200:
                    print(f"[ERREUR HTTP] {response.status_code}")
                    continue

                # Vérifier que le serveur renvoie bien un PDF
                if not response.content.startswith(b"%PDF"):
                    print("[ERREUR] Le fichier reçu n'est pas un PDF.")
                    continue

                filepath.write_bytes(response.content)
                print(f"[OK] {filename}")

            except requests.RequestException as e:
                print(f"[ERREUR] {e}")

    browser.close()

print("\nTéléchargements terminés.")