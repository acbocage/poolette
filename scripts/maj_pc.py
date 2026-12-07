"""Met à jour les seules piscines de Toulouse depuis le PC (le site de la Métropole refuse GitHub, 403).

Ne touche pas aux autres piscines. Les annonces « En bref » sont enregistrées dans data/en_bref.json
pour que le workflow GitHub (qui a la clé API) en tire les fermetures exceptionnelles.
"""
import sys

import update_data as u


def main():
    pools = [p for p in u.load_json(u.SITE / "pools.json", {"pools": []})["pools"]
             if p["source"]["type"] == "toulouse_annuaire"]
    data = u.load_json(u.DATA / "horaires.json", {"pools": {}})
    blocks, ok = [], 0
    for pool in pools:
        try:
            periods = {}
            for url in pool["source"]["urls"]:
                found, en_bref = u.parse_toulouse_page(u.fetch(url))
                periods.update(found)
                if en_bref:
                    blocks.append(en_bref)
            if not periods and not pool.get("saison"):
                raise ValueError("aucune période d'horaires reconnue (page modifiée ?)")
            data["pools"][pool["id"]] = {"periods": periods, "checked_at": u.now_utc().isoformat(timespec="seconds"),
                                         "status": "ok", "source_urls": pool["source"]["urls"]}
            ok += 1
        except Exception as e:  # noqa: BLE001 - on garde les dernières données connues
            print(f"{pool['id']}: {e}")
    print(f"{ok}/{len(pools)} piscines de Toulouse à jour.")
    if not ok:
        return 1
    data["generated_at"] = u.now_utc().isoformat(timespec="seconds")
    u.save_json(u.DATA / "horaires.json", data)
    u.save_json(u.DATA / "en_bref.json", {"blocks": sorted(set(blocks))})
    return 0


if __name__ == "__main__":
    sys.exit(main())
