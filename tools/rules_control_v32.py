"""Population disponible après la clôture du contrôle v31, sans tirage."""
from dataclasses import replace

if __package__:
    from .rules_control_v31 import V30, V31, protocole
else:
    from rules_control_v31 import V30, V31, protocole


ARCHIVES = (*V31.archives, "31bis")


def population():
    """Exclure les 1 080 clés lues en conservant les sources de production actuelles."""
    return protocole.population(replace(V30, archives=ARCHIVES))
