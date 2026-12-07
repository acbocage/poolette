"""Liste les piscines dont les horaires ne sont plus à jour (texte Markdown ; rien si tout va bien).

Utilisé par le workflow pour ouvrir une « issue » GitHub, ce qui prévient par e-mail.
"""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

SITE = Path(__file__).resolve().parent.parent / "site"
RETARD = timedelta(hours=24)   # l'appli passe en « non vérifié » à 48 h : on prévient avant
SAISIE_MAX = timedelta(days=60)  # horaires saisis à la main : à recontrôler


def load(p):
    return json.loads(p.read_text(encoding="utf-8"))


def main():
    now = datetime.now(timezone.utc)
    hours = load(SITE / "data" / "horaires.json")["pools"]
    lines = []
    for p in load(SITE / "pools.json")["pools"]:
        h = hours.get(p["id"], {})
        name = f"**{p['nom']} ({p['commune']})**"
        url = p["source"]["urls"][0]
        checked = h.get("checked_at")
        if h.get("status") != "ok" and (not checked or now - datetime.fromisoformat(checked) > RETARD):
            since = f"dernière lecture réussie le {checked[:10]}" if checked else "jamais lue"
            lines.append(f"- {name} : mise à jour impossible, {since}. [Source]({url})")
        saisie = p["source"].get("saisie")
        if saisie and now - datetime.fromisoformat(saisie).replace(tzinfo=timezone.utc) > SAISIE_MAX:
            lines.append(f"- {name} : horaires saisis à la main le {saisie}, à revérifier. [Source]({url})")
    if lines:
        sys.stdout.reconfigure(encoding="utf-8")
        print("\n".join(lines))


if __name__ == "__main__":
    main()
