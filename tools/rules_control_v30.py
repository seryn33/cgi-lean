"""Contrôle v30 à lecteur séparé, guide v7, 960 clés déjà lues exclues.

draw --seed N --enonce DIR --map -
measure --map - --reponses FICHIER --out FICHIER

Seul le dossier DIR est remis au lecteur. Le responsable de la mesure conserve la correspondance
émise sur la sortie standard et la fournit sur l'entrée standard à la mesure.
"""
if __package__:
    from . import rules_control_v29 as protocole
else:
    import rules_control_v29 as protocole


V30 = protocole.Controle(
    version=30, guide=7, archives=(*protocole.ARCHIVES, "29"),
    surcharge="data/rules_reading_direct_v30.jsonl",
)


def population():
    """Contrôler les sources et les exclusions sans lancer de tirage."""
    return protocole.population(V30)


if __name__ == "__main__":
    protocole.main(V30, __doc__)
