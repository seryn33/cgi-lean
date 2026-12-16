"""L7 : lecture une à une des 17 instructions non encodées et des 17 instructions sans cible de la loi n° 2026-103 (33 instructions
distinctes, l'une figurant dans les deux listes). Chaque lecture fixe la cible (code, article), l'encodage, et une vérification
de l'effet dans LEGI (fragment du texte introduit présent dans une version postérieure, abrogation constatée, ou application par le moteur).
patch(ins) est appelé par lf_instr.py ; lancé seul après lf_apply.py, écrit results/lf2026_l7_reading.json."""
import json, re, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
# moteur : l'instruction encodée entre dans lf_apply ; lecture : encodage manuel vérifié par fragment ; hors_champ : pas un article de code
R = [
 dict(id="U0", lf="106", raw="a) Le 1 est ainsi modifié : - le deuxième alinéa est remplacé par trois alinéas", code="cgi", article="1518 A quinquies", mode="lecture",
      op="part_replace", scope="Le deuxième alinéa", parent="1 du I", present=["Ce coefficient est égal, pour chaque taxe et chaque collectivité territoriale, au rapport calculé au 1er janvier 2027 entre"],
      lecture="Liste à tirets imbriquée (« - le deuxième alinéa est remplacé par trois alinéas ») non découpée par le parseur."),
 dict(id="U1", lf="7", raw="2° La section X du chapitre III du titre Ier de la première partie du livre Ier est ainsi rétablie", code="cgi", article="235 ter C", mode="moteur", op="create",
      present=["Il est institué une taxe sur les actifs non professionnels détenus par les sociétés ayant leur siège en France"],
      lecture="Rétablissement d'une section créant l'article 235 ter C ; le parseur avait gardé l'article courant 39."),
 dict(id="U2", lf="17", raw="III. - Sont abrogés :", mode="hors_champ",
      lecture="Abroge l'article 20 de la loi n° 2020-935 et l'article 76 de la loi n° 2023-1322 : textes hors des codes encodés."),
 dict(id="U3", lf="113", raw="b) Le II est ainsi modifié : - le 1° est ainsi rédigé : « 1° A compter du 1er janvier 2026, les tarifs de la redevance communale", code="cgi", article="1519", mode="lecture",
      op="part_rewrite", scope="Le 1°", parent="II", present=["A compter du 1er janvier 2026, les tarifs de la redevance communale des mines sont fixés à"],
      lecture="Réécriture du 1° du II avec tableau de tarifs, dans une liste à tirets."),
 dict(id="U4", lf="113", raw="b) Le II est ainsi modifié : - le 1° est ainsi rédigé : « 1° A compter du 1er janvier 2026, les tarifs de la redevance départementale", code="cgi", article="1587", mode="lecture",
      op="part_rewrite", scope="Le 1°", parent="II", present=["A compter du 1er janvier 2026, les tarifs de la redevance départementale des mines sont fixés à"],
      lecture="Réécriture du 1° du II avec tableau de tarifs, dans une liste à tirets."),
 dict(id="U5", lf="123", raw="B. - Au début du II de la section 7 du chapitre Ier du titre II", code="cgi", article="289 E", mode="moteur", op="create",
      present=["Les données des factures électroniques émises en application du I de l'article 289 bis sont transmises à l'administration par la plateforme agréée"],
      lecture="Création de l'article 289 E (« il est ajouté un article ») ; le parseur avait gardé l'article courant 289 bis."),
 dict(id="U6", lf="81", raw="1° Au début, est ajoutée une section 1 ainsi rédigée", code="cibs", article="L. 433-1", mode="lecture", op="create",
      present=["Le déchet, le déchet dangereux et le déchet non dangereux s'entendent au sens respectivement des 1, 2 et 2 bis de l'article 3 de la directive 2008/98/CE"],
      lecture="Section 1 nouvelle du chapitre III du titre III du livre IV (article L. 433-1) dans une section renumérotée ; le numéro L. 433-1 existait avant avec un autre texte, d'où une vérification par fragment plutôt que par le moteur."),
 dict(id="U7", lf="59", raw="5° Au début du sous-paragraphe 2, il est ajouté un article L. 421-219-1", code="cibs", article="L. 421-219-1", mode="moteur", op="create",
      present=["Lorsque les catégories fiscales sont subdivisées selon les classes d'émission de polluants"],
      lecture="Création de l'article L. 421-219-1 ; le parseur avait gardé l'article courant L. 421-218."),
 dict(id="U8", lf="58", raw="b) Le 3° est ainsi rétabli", code="cibs", article="L. 421-36", mode="lecture", op="part_rewrite", scope="Le 3°", debut_min="2026-01-01",
      present=["Lorsque, lors de la première immatriculation en France, le véhicule a été exonéré en application des articles L. 421-65 et L. 421-76"],
      lecture="« est ainsi rétabli » n'était pas reconnu par le motif de réécriture partielle."),
 dict(id="U9", lf="58", raw="b) Au 1er janvier 2027, le même tableau est ainsi rédigé", code="cibs", article="L. 421-135", mode="lecture", op="part_rewrite", scope="tableau du second alinéa",
      present=["1 160", "800"], debut_min="2027-01-01",
      lecture="Réécriture différée au 1er janvier 2027 du tableau (E 0 : 1 160 €, véhicules les plus polluants : 800 €)."),
 dict(id="U10", lf="47", raw="a) Le i est ainsi rétabli", code="cgi", article="31", mode="lecture", op="part_rewrite", scope="Le i", parent="1° du I",
      present=["Pour les logements, situés en France dans un bâtiment d'habitation collectif au sens du 6° de l'article L. 111-1 du code de la construction et de l'habitation, acquis neufs"],
      lecture="« est ainsi rétabli » non reconnu ; rétablit le i du 1° du I (dispositif d'amortissement des logements neufs)."),
 dict(id="U11", lf="47", raw="b) Le j est ainsi rétabli", code="cgi", article="31", mode="lecture", op="part_rewrite", scope="Le j", parent="1° du I",
      present=["Pour les logements situés en France dans un bâtiment d'habitation collectif, au sens du 6° de l'article L. 111-1 du code de la construction et de l'habitation, que le contribuable acquiert"],
      lecture="« est ainsi rétabli » non reconnu ; rétablit le j du 1° du I (logements réhabilités)."),
 dict(id="U12", lf="42", raw="b) Après la référence : « 1466 A », la fin est supprimée", code="cgi", article="1383 C ter", mode="moteur", op="end_delete", a="1466 A", scope="troisième alinéa",
      lecture="« la fin est supprimée » sans désignation de portée : la portée est le troisième alinéa (parent)."),
 dict(id="U13", lf="42", raw="b) Après le mot : « requises », la fin est supprimée", code="cgi", article="1383 C ter", mode="moteur", op="end_delete", a="requises", scope="quatrième alinéa",
      lecture="Même forme, portée : le quatrième alinéa."),
 dict(id="U14", lf="42", raw="b) Après le mot : « fixé », la fin est ainsi rédigée", code="cgi", article="1466 A", mode="moteur", op="end_rewrite", a="fixé", scope="première phrase du premier alinéa du I", b="« à 33 637 €. »",
      present=["fixé à 33 637 €"], lecture="« la fin est ainsi rédigée » sans désignation de portée : la portée est la première phrase du premier alinéa du I."),
 dict(id="U15", lf="24", raw="1° La troisième occurrence du mot : « et » est remplacée par le signe", code="cgi", article="204 D", mode="moteur", op="replace", a="et", b=",",
      lecture="Remplacement d'un mot par un signe (« le signe : « , » ») non reconnu par le motif."),
 dict(id="U16", lf="33", raw="2° Le XXXVI de la section 2 du chapitre IV est ainsi rétabli", code="cgi", article="244 quater K", mode="lecture", op="create",
      present=["Les entreprises agricoles imposées d'après leur bénéfice réel ou exonérées en application des articles 44 sexies A"],
      lecture="Rétablissement d'une division créant l'article 244 quater K (crédit d'impôt mécanisation collective) ; le parseur avait gardé l'article courant 223 O."),
 dict(id="N0", lf="128", raw="1° A l'intitulé, après le mot : « renouvellement », sont insérés", code="cibs", article=None, mode="hors_champ",
      lecture="Modifie l'intitulé de la section 4 du chapitre Ier du titre II du livre IV du CIBS : intitulé de division, hors texte d'article (LEGI ne range pas les intitulés dans les articles)."),
 dict(id="N1", lf="135", raw="2° Le 2° est complété par un n ainsi rédigé", code="cibs", article="L. 471-58", mode="moteur",
      present=["Les biens des industries de l'habillement au sens de l'article L. 471-6"], lecture="Cible donnée par le D qui précède (« L'article L. 471-58 … est ainsi modifié »), désignée avec la mention du code, que le parseur écartait."),
 dict(id="N2", lf="135", raw="1° Le premier alinéa est remplacé par deux alinéas ainsi rédigés :« II. - A compter de 2025", code="cibs", article="L. 425-20", scope="Le premier alinéa du II", mode="moteur",
      present=["une fraction égale à 50 000 000 € du produit de la taxe est affectée annuellement à l'Agence de financement des infrastructures de transport de France"], lecture="Cible donnée par le XV (« Le II de l'article L. 425-20 du code des impositions sur les biens et services est ainsi modifié »)."),
 dict(id="N3", lf="135", raw="a) Au début, les mots : « A compter de 2024 »", code="cibs", article="L. 425-20", scope="deuxième alinéa du II", mode="moteur", lecture="Même cible (XV), deuxième alinéa du II."),
 dict(id="N4", lf="135", raw="b) Est ajoutée une phrase ainsi rédigée : « La répartition de cette fraction", code="cibs", article="L. 425-20", mode="moteur",
      present=["La répartition de cette fraction entre les affectataires est déterminée en fonction de la longueur de voirie en gestion"], lecture="Même cible (XV)."),
 dict(id="N5", lf="135", raw="3° Le dernier alinéa est supprimé.", code="cibs", article="L. 425-20", scope="Le dernier alinéa du II", mode="moteur", lecture="Même cible (XV), dernier alinéa du II."),
 dict(id="N6", lf="102", raw="L. - Le même article 881 O est abrogé", code="cgi", article="881 O", mode="lecture", op="repeal", abroge=True,
      lecture="« Le même article 881 O » renvoie au K qui précède ; abrogation (le K le limite au 31 décembre 2028)."),
 dict(id="N7", lf="108", raw="1° La section III du chapitre III du titre Ier de la première partie est abrogée", code="cgi", article="232", mode="lecture", op="repeal", abroge=True,
      lecture="La section III du chapitre III du titre Ier de la première partie du livre Ier contient l'article 232 (taxe annuelle sur les logements vacants), remplacé par la taxe de l'article 1406 bis."),
 dict(id="N8", lf="108", raw="1° A la seconde phrase du sixième alinéa, les mots : « les locaux vacants »", code="lpf", article="L. 135 B", mode="moteur",
      lecture="Cible donnée par le V (« L'article L. 135 B du livre des procédures fiscales est ainsi modifié »)."),
 dict(id="N9", lf="108", raw="2° Après la première occurrence du mot : « sur », la fin de la seconde phrase du huitième alinéa", code="lpf", article="L. 135 B", mode="moteur",
      present=["la vacance des locaux d'habitation prévue à l'article 1406 bis du code général des impôts"], lecture="Même cible (V)."),
 dict(id="N11", lf="72", raw="1° Le premier alinéa du 3° est ainsi rédigé :« 3° S'agissant de l'accise perçue sur l'électricité", code="cibs", article="L. 312-107", mode="moteur",
      present=["3° S'agissant de l'accise perçue sur l'électricité :"], debut_min="2026-08-01", lecture="Cible donnée par le II (« L'article L. 312-107 du code des impositions sur les biens et services est ainsi modifié ») ; entrée en vigueur le 1er août 2026."),
 dict(id="N12", lf="72", raw="2° Le 4° est ainsi rédigé :« 4° S'agissant de la majoration prévue à l'article L. 312-37-1", code="cibs", article="L. 312-107", mode="moteur",
      present=["4° S'agissant de la majoration prévue à l'article L. 312-37-1 du présent code"], debut_min="2026-08-01", lecture="Même cible (II)."),
 dict(id="N13", lf="60", raw="1° Le paragraphe 2 de la sous-section 3 est complété par un sous-paragraphe 6", code="cibs", article="L. 421-54-1", mode="moteur", op="create",
      present=["Le tarif régional est, sur délibération de l'établissement public mentionné à l'article L. 1241-1"], lecture="Création de l'article L. 421-54-1 dans un sous-paragraphe nouveau."),
 dict(id="N14", lf="82", raw="XIII. - Le présent article est abrogé", mode="hors_champ",
      lecture="« Le présent article » désigne l'article 82 de la loi de finances elle-même (taxe non codifiée), pas un article de code."),
 dict(id="N15", lf="42", raw="1° A l'intitulé, après le mot : « dans », sont insérés les mots : « les quartiers prioritaires", code="cgi", article=None, mode="hors_champ",
      lecture="Modifie l'intitulé du 2 ter du II de la première sous-section de la section II du chapitre Ier : intitulé de division, hors texte d'article."),
 dict(id="N16", lf="39", raw="I. - A la fin du XI, l'année : « 2025 » est remplacée par l'année : « 2028 »", code="cgi", article="244 quater I", mode="moteur", scope="XI",
      present=["s'applique aux crédits d'impôt calculés au titre de projets agréés jusqu'au 31 décembre 2028"], lecture="« İ. - » est la lettre I de l'énumération A à I de l'article 244 quater I (I latin pointé dans le texte JORF), lu à tort comme le I de l'article de loi ; entrée en vigueur à une date fixée par décret après réponse de la Commission européenne."),
]
W = lambda s: re.sub(r"\s+", " ", s or "").strip()
def match(i, r): return i["lf"] == r["lf"] and W(i.get("raw")).startswith(W(r["raw"])[:60])
def patch(ins):
    for r in R:
        hit = [i for i in ins if match(i, r)]
        assert hit, ("lecture sans instruction", r["id"])
        for i in hit:
            i["lecture_l7"] = r["id"]; i["op_avant_lecture"] = i["op"]; i["article_avant_lecture"] = i.get("article")
            if r["mode"] == "hors_champ":
                i["other_text"] = True; i["hors_champ_l7"] = r["lecture"]
                if r.get("code"): i["article"] = None
                continue
            i["article"] = r["article"]
            for k in ("op", "a", "b", "scope", "parent"):
                if k in r: i[k] = r[k]
            if r["mode"] == "lecture": i["lecture_seule"] = True
    return ins
def verify():
    sys.path.insert(0, str(ROOT / "tools")); from refs import norm
    from legi_reader import load_articles
    L = load_articles(ROOT); A = json.load(open(ROOT / "data/lf2026_apply.json"))
    I = json.load(open(ROOT / "data/lf2026_instructions.json"))
    sq = lambda s: re.sub(r"\s+", "", (s or "").replace("\u00a0", " "))
    out = []
    for r in R:
        o = dict(id=r["id"], lf=r["lf"], code=r.get("code"), article=r.get("article"), mode=r["mode"], lecture=r["lecture"], instruction=r["raw"])
        hit = [i for i in I if i.get("lecture_l7") == r["id"]]
        o["n_instructions"] = len(hit); o["op"] = hit[0]["op"] if hit else None; o["op_avant"] = hit[0].get("op_avant_lecture") if hit else None
        if r["mode"] == "hors_champ": o["verification"] = "hors champ (pas un article de code)"; out.append(o); continue
        vs = L[r["code"]].get(norm(r["article"]), [])
        dmin = r.get("debut_min", "2026-02-20")
        if r.get("abroge"):
            ab = [v for v in vs if v["etat"] in ("ABROGE", "ABROGE_DIFF") and v["debut"] >= "2026-01-01"] or [v for v in vs if v["etat"] in ("ABROGE", "ABROGE_DIFF") and v["fin"] >= "2026-02-20" and not v["texte"].strip()]
            last = vs[-1] if vs else None
            o["verification"] = (f"abrogation constatée (version {last['id']} {last['etat']}, en vigueur jusqu'au {last['fin']})" if last["etat"] == "ABROGE_DIFF" else "abrogation constatée") if (last and (last["etat"] in ("ABROGE", "ABROGE_DIFF") or not last["texte"].strip())) else "abrogation non constatée"
            o["legi"] = [dict(id=v["id"], etat=v["etat"], debut=v["debut"], fin=v["fin"]) for v in vs[-3:]]
        if r.get("present"):
            post = [v for v in vs if (v["debut"] >= dmin or v["etat"] in ("VIGUEUR_DIFF",)) and v["etat"] != "MODIFIE_MORT_NE"]
            okv = [v for v in post if all(sq(f) in sq(v["texte"]) for f in r["present"])]
            o["fragment"] = r["present"]; o["versions_posterieures"] = len(post)
            o["verification"] = ("effet constaté dans LEGI : " + okv[0]["id"] + " (" + okv[0]["etat"] + ", " + okv[0]["debut"] + ")") if okv else ("article absent de LEGI" if not vs else "effet non constaté dans LEGI")
        if r["mode"] == "moteur":
            rows = [x for x in A if x["code"] == r["code"] and x["article"] == r["article"] and r["lf"] in x["lf"].split("+")]
            o["moteur"] = [dict(status=x["status"], log=[l for l in x.get("apply_log", [])][:12], n_failed=x.get("n_failed")) for x in rows]
            if "verification" not in o: o["verification"] = "moteur : " + (rows[0]["status"] if rows else "pas de ligne")
        out.append(o)
    S = dict(lectures=len(out), instructions=sum(o["n_instructions"] for o in out), par_mode={m: sum(1 for o in out if o["mode"] == m) for m in ("moteur", "lecture", "hors_champ")},
             constatees=sum(1 for o in out if str(o.get("verification", "")).startswith(("effet constaté", "abrogation constatée"))),
             non_constatees=[o["id"] for o in out if str(o.get("verification", "")).startswith(("effet non", "abrogation non", "article absent"))])
    json.dump(dict(stats=S, lectures=out), open(ROOT / "results/lf2026_l7_reading.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(S, ensure_ascii=False))
    for o in out: print(o["id"], o["mode"], o.get("article"), "|", o.get("verification"), "|", [m["status"] for m in o.get("moteur", [])])
if __name__ == "__main__": verify()
