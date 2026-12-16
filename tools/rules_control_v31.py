"""Rejeu historique du contrôle v31 avec le guide archivé et les types v30.

Pour la population des tirages ultérieurs, utiliser rules_control_v32.
"""
if __package__:
    from .rules_control_v30 import V30, protocole
else:
    from rules_control_v30 import V30, protocole


class ControleArchive(protocole.Controle):
    @property
    def source(self):
        return f"work_l4v31bis/controle_aveugle/{self.copie}"


V31 = ControleArchive(
    version=31, guide=8, archives=(*V30.archives, "30"), surcharge=V30.surcharge,
)


def population():
    """Reconstituer la population éligible lors du contrôle v31."""
    return protocole.population(V31)


if __name__ == "__main__":
    protocole.main(V31, __doc__)
