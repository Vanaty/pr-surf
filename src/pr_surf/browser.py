"""
browser.py
──────────
Construit un contexte Patchright (Playwright furtif) avec l'extension
PR.surf non empaquetée chargée depuis le dossier ./extensions/.

Points clés
───────────
- ``launch_persistent_context`` est **obligatoire** pour charger des
  extensions Chrome dans Playwright / Patchright.
- headless=False car les extensions MV3 ne fonctionnent pas en mode
  headless standard (un service worker invisible ne tourne pas).
- Le profil persistant conserve la session et les préférences Chrome
  d'une exécution à l'autre.
"""

from __future__ import annotations

from patchright.sync_api import BrowserContext, Playwright

from pr_surf.config import settings
from pr_surf.logger import log


def build_context(pw: Playwright) -> BrowserContext:
    """
    Lance un contexte Chromium persistant avec l'extension PR.surf.

    Returns
    -------
    BrowserContext
        Contexte prêt à l'emploi.

    Raises
    ------
    FileNotFoundError
        Si le dossier de l'extension est introuvable.
    """
    ext_path = settings.extension_dir
    if not ext_path.is_dir():
        raise FileNotFoundError(
            f"Dossier de l'extension introuvable : {ext_path}\n"
            f"Vérifiez que extensions/pr-surf-ext-1.0.5/ existe dans le projet."
        )

    profile = str(settings.chrome_profile_dir)
    log.info(f"Profil Chrome        : {profile}")
    log.info(f"Extension PR.surf    : {ext_path}")
    if settings.http_proxy:
        log.info(f"Proxy HTTP           : {settings.http_proxy}")

    context = pw.chromium.launch_persistent_context(
        user_data_dir=profile,
        headless=False,          # obligatoire avec les extensions MV3
        no_viewport=True,        # utilise la taille réelle de la fenêtre
        proxy={
            "server": settings.http_proxy,
            "username": settings.http_proxy_username,
            "password": settings.http_proxy_password,
        } if settings.http_proxy else None,
        args=[
            # Charge l'extension non empaquetée
            f"--load-extension={ext_path}",
            f"--disable-extensions-except={ext_path}",
            # Compatibilité conteneur / exécution root
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--disable-gpu",
            # Ergonomie
            "--start-maximized",
            "--no-first-run",
            "--no-default-browser-check",
            "--disable-popup-blocking",
        ],
        permissions=["notifications"],
        user_agent="Mozilla/5.0 (iPhone; CPU iPhone OS 18_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1", # Mobile user agent
    )


    log.info("Contexte navigateur lancé.")
    return context
