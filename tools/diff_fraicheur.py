"""Comparaison des signaux du détecteur, confirmations et preuves de changement LEGI."""
from collections import Counter
import csv
import json
from refs import norm

CAS = {
    ("LEGIARTI000051762558", "220 quater"): "T04",
    ("LEGIARTI000006298592", "244 quater M"): "T08",
    ("LEGIARTI000032362648", "220 N"): "T16",
}
STATUTS = ("inchangé", "corrigé_depuis", "nouveau", "modifié")


def resume(v):
    if not v:
        return None
    return {k: v[k] for k in ("id", "num", "etat", "debut", "fin", "path", "sha256")}


def acte(v, type_lien):
    if not v:
        return None
    candidats = [l for l in v["liens"] if l["sens"] == "cible" and l["type"] == type_lien]
    return max(candidats, key=lambda l: l["date"] or "", default=None)


def variations(avant, apres, cle):
    """Séparer une fin de version attestée d'un simple retrait du fichier."""
    v0, v1 = avant["actifs"].get(cle), apres["actifs"].get(cle)
    anciennes = avant["versions"].get(cle, {})
    nouvelles = apres["versions"].get(cle, {})
    cloture = nouvelles.get(v0["id"]) if v0 else None
    changement = (v0 or {}).get("id") != (v1 or {}).get("id")
    date, lien = None, None
    if changement and v1:
        date = v1["debut"]
        lien = acte(v1, "MODIFIE") or acte(v1, "CREE")
    elif changement and cloture and cloture["fin"] <= apres["date"]:
        date = cloture["fin"]
        lien = acte(cloture, "ABROGE")
    posterieures = [v["id"] for v in nouvelles.values()
                    if v["debut"] > avant["date"] and v["id"] not in anciennes]
    return dict(changement=changement, date=date, acte=lien, cloture=cloture,
                posterieures=sorted(posterieures), avant=v0, apres=v1)


def ligne(avant, apres, ident):
    a, b = avant["defauts"].get(ident), apres["defauts"].get(ident)
    f = b or a
    cle = f["code"], f["stem"]
    s = variations(avant, apres, cle)
    t = variations(avant, apres, (f.get("target_code"), norm(f.get("target", ""))))
    v0, v1 = s["avant"], s["apres"]
    responsable = s if s["changement"] else t
    date, lien = responsable["date"], responsable["acte"]
    if not a:
        statut, motif = "nouveau", "Signal détecté uniquement à l’arrivée"
    elif not b:
        if lien and date and avant["date"] < date <= apres["date"]:
            statut = "corrigé_depuis"
            motif = ("Abrogation de la source" if not v1 else
                     "Renvoi retiré de la source" if s["changement"] else "Cible en vigueur")
        else:
            statut = "modifié"
            motif = ("XML source retiré sans acte de clôture" if not v1
                     else "Signal disparu sans changement de version attesté")
    elif (s["changement"] or t["changement"]
          or any(a.get(k) != b.get(k) for k in ("screen", "legi_evidence", "occurrences", "strength"))
          or (a.get("quote") or "").split() != (b.get("quote") or "").split()):
        statut, motif = "modifié", "Version, constat ou verdict différent"
    else:
        statut, motif = "inchangé", "Même signal et même verdict"
    src0 = (v0 or {}).get("id")
    src1 = (v1 or {}).get("id")
    signal = CAS.get((src0, f.get("target")))
    suivi = apres.get("suivi", {})
    archives = sorted({nom for v in (v0, v1) if v for nom in suivi.get(v.get("path"), [])})
    origine = "changement" if date else "version_source"
    xml_final = s["cloture"] or v1
    return dict(id=ident, id_historique=f.get("id_historique"), cas=signal,
                famille=f["family"], type=f["kind"], code=f["code"], article=f["article"],
                code_cible=f.get("target_code"), cible=f.get("target"),
                citation=f.get("quote"), subdivision=f.get("subdiv"), lacune=f.get("gap"),
                statut=statut, motif=motif, verdict_avant=(a or {}).get("screen"),
                verdict_apres=(b or {}).get("screen"), source_avant=src0, source_apres=src1,
                etat_source_au_terme=(s["cloture"] or {}).get("etat"),
                date_effet=date or (v1 or v0)["debut"], origine_date_effet=origine,
                date_effet_changement=date, increments_source=archives,
                debut_source=(v1 or v0)["debut"],
                version_legi=(responsable["apres"] or responsable["cloture"] or {}).get("id") if lien else None,
                texte_modificateur=lien, versions_posterieures=s["posterieures"],
                cibles_posterieures=t["posterieures"],
                texte_source_change=bool(v0 and v1 and v0["texte"] != v1["texte"]),
                xml_source_change=bool(v0 and (not xml_final or v0["sha256"] != xml_final["sha256"])),
                version_source_changee=s["changement"], version_cible_changee=t["changement"],
                fraicheur_initiale=avant["fraicheur"], fraicheur=apres["fraicheur"])


def compteurs(lignes):
    def total(lot):
        c = Counter(x["statut"] for x in lot)
        return {k: c[k] for k in STATUTS}

    def par(champ):
        return {k: total(x for x in lignes if x[champ] == k) for k in sorted({x[champ] for x in lignes})}
    return dict(total=total(lignes), par_famille=par("famille"), par_code=par("code"))


def comparer(avant, apres):
    ids = sorted(avant["defauts"].keys() | apres["defauts"].keys())
    lignes = [ligne(avant, apres, ident) for ident in ids]
    confirmes = [x for x in lignes if any((x[k] or "").startswith("confirme")
                                         for k in ("verdict_avant", "verdict_apres"))]
    return dict(fraicheur_initiale=avant["fraicheur"], fraicheur=apres["fraicheur"],
                compteurs=compteurs(lignes), confirmes=compteurs(confirmes), defauts=lignes)


def csv_diff(path, lignes):
    with path.open("w", encoding="utf-8", newline="") as fp:
        table = csv.DictWriter(fp, fieldnames=lignes[0], lineterminator="\n")
        table.writeheader()
        for ligne in lignes:
            table.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v
                            for k, v in ligne.items()})


def verifier_cas(diff, avant, apres):
    """Empêcher une publication silencieuse si un renvoi témoin est perdu ou mal attribué."""
    cas = [x for x in diff["defauts"] if x["cas"]]
    if sorted(x["cas"] for x in cas) != sorted(CAS.values()):
        raise ValueError("Cas de contrôle absents ou dupliqués")
    for x in cas:
        a = avant["defauts"][x["id"]]
        cle = a["code"], a["stem"]
        nouvelle = apres["actifs"].get(cle)
        lien = x["texte_modificateur"] or {}
        if not (x["statut"] == "corrigé_depuis" and x["date_effet"] == "2026-11-23"
                and x["cible"] in avant["actifs"][cle]["texte"]
                and lien.get("numtexte") == "2026-1073" and lien.get("date") == "2026-11-19"
                and (not nouvelle or x["cible"] not in nouvelle["texte"])):
            raise ValueError(f"Contrôle de la transition impossible pour {x['cas']}")
        if x["cas"] == "T04":
            if x["source_apres"] != "LEGIARTI000055125024" or x["etat_source_au_terme"] != "MODIFIE":
                raise ValueError("Succession de versions inattendue")
        elif nouvelle or x["etat_source_au_terme"] != "ABROGE":
            raise ValueError(f"Abrogation absente pour {x['cas']}")


def page(diff, initial, final, *, avec_relecture=True):
    """Sans la légende, reproduire la page des deux rejeux historiques."""
    from html import escape
    suffixe = final["fraicheur"][:10].replace("-", "")
    note_titre = ""
    relecture = ""
    if avec_relecture and final["fraicheur"] == "2026-12-13T21:27:49":
        note_titre = (
            "<p><strong>Colonne <code>title</code> de <code>confirmed.csv</code></strong> · "
            "titre généré par le détecteur, pas une qualification juridique ; voir le statut dans le catalogue.</p>\n"
        )
        ecartes = ("REF-01-0024", "REF-01-0059", "REF-01-0064", "REF-01-0164")
        retenus = final["confirmes"] - len(ecartes)
        relecture = f"""<p>Sur les {final['confirmes']} défauts confirmés avant relecture, <strong>{retenus} sont retenus</strong>.
La relecture a écarté {len(ecartes)} cas ({", ".join(ecartes[:-1])} et {ecartes[-1]}).
Dans le <a href="../../catalogue/defauts.csv">catalogue (CSV)</a>, filtrez la colonne
<code>statut</code> sur <code>actif</code> ou <code>vigueur_differee</code> pour retrouver les {retenus} cas retenus.</p>
"""
    changements = [x for x in diff["defauts"] if x["statut"] != "inchangé"]
    lignes = []
    for x in sorted(changements, key=lambda x: (x["cas"] or "Z", x["statut"], x["id"])):
        detail = x["cible"] or x["subdivision"] or x["citation"] or ""
        colonnes = [x["cas"] or "", x["id"], x["code"].upper() + " " + x["article"],
                    detail, x["statut"], x["verdict_avant"] or "", x["verdict_apres"] or "",
                    (x["texte_modificateur"] or {}).get("label", x["motif"]), x["date_effet_changement"] or ""]
        lignes.append("<tr>" + "".join(f"<td>{escape(v)}</td>" for v in colonnes) + "</tr>")
    return f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>CGI Lean | Évolution des défauts au {final['fraicheur'][:10]}</title>
<style>
body{{font:16px/1.5 system-ui,sans-serif;color:#142e38;margin:auto;padding:3vw;max-width:90rem}}
a{{color:#005a68}}h1,h2{{line-height:1.2}}section{{overflow-x:auto}}
table{{border-collapse:collapse;font-size:.88rem}}th,td{{text-align:left;padding:.6rem;vertical-align:top}}
th{{background:#163b49;color:white}}tr:nth-child(even){{background:#eef5f5}}td:nth-child(2){{font-family:monospace}}
</style></head><body>
<p>CGI Lean · Données LEGI de la DILA · Licence Ouverte 2.0</p>
<h1>Évolution des défauts</h1>
{note_titre}<p>Du {initial['fraicheur'].replace('T', ' à ')} au <strong>{final['fraicheur'].replace('T', ' à ')}</strong>.</p>
<p>{'Avant relecture, le' if relecture else 'Le'} nombre de défauts confirmés passe de {initial['confirmes']} à {final['confirmes']}.
Parmi eux, {diff['confirmes']['total']['corrigé_depuis']} renvois ont été retirés ou leur source a été abrogée.
Le contrôle porte sur {final['articles']} articles et {final['renvois']} renvois au terme de la période.</p>
{relecture}<p><a href="confirmed.csv">Défauts confirmés{' avant relecture (CSV)' if relecture else ''}</a> · <a href="faults.xlsx">Tous les candidats</a> ·
<a href="../diff_fraicheur_{suffixe}.csv">Diff CSV</a> · <a href="../diff_fraicheur_{suffixe}.json">Diff JSON</a> ·
<a href="archives.json">Archives et empreintes</a> · <a href="bilan.json">Bilan et versions XML</a></p>
<h2>Les {len(changements)} changements détectés</h2>
<p>Les {diff['compteurs']['total']['inchangé']} autres signaux restent inchangés.
Un signal rejeté est exclu des défauts confirmés. Une date de changement vide indique
que les XML ne permettent pas d’attribuer un effet juridique au changement détecté.</p>
{note_titre}<section><table><thead><tr><th>Cas</th><th>Identifiant</th><th>Source</th><th>Cible ou subdivision</th>
<th>Statut</th><th>Verdict initial</th><th>Verdict final</th><th>Acte ou motif</th><th>Effet du changement</th>
</tr></thead><tbody>{''.join(lignes)}</tbody></table></section>
<p>Les preuves Lean portent sur la résolution des renvois dans l’index reconstruit.
Les verdicts restent soumis à relecture juridique.</p></body></html>
"""
