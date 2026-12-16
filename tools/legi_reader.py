"""Lecture de LEGI, partagée uniquement pendant un lot de contrôles."""
import json
from contextlib import contextmanager
from contextvars import ContextVar

_batch = ContextVar("legi_batch", default=None)


def _read(root):
    with (root / "data/legi_articles.json").open(encoding="utf-8") as source:
        return json.load(source)


@contextmanager
def shared_articles(root):
    """Chaque lot utilise un nouvel instantané du fichier, même après une erreur."""
    token = _batch.set((root, _read(root)))
    try:
        yield
    finally:
        _batch.reset(token)


def load_articles(root, *, private_versions=False):
    """Le lecteur isolé reste propriétaire de son exemplaire, comme auparavant."""
    current = _batch.get()
    if current is None or current[0] != root:
        return _read(root)
    articles = current[1]
    if private_versions:
        # lf_apply annote les versions (_lien_source), jamais les liens.
        # La copie reste la même pour toutes les instructions d'une exécution.
        return {code: {key: [v.copy() for v in versions] for key, versions in items.items()}
                for code, items in articles.items()}
    return articles


def en_vigueur(v, date):
    """Intervalle LEGI semi-ouvert. Sans date, garder le contrôle historique."""
    if not date:
        return v["etat"] in ("VIGUEUR", "ABROGE_DIFF") or (
            v["etat"] == "VIGUEUR_DIFF" and v["debut"] <= "2026-11-08")
    # La DILA marque aussi ABROGE ou MODIFIE avant l'échéance explicite.
    eligible = (v["etat"] in ("VIGUEUR", "ABROGE_DIFF", "VIGUEUR_DIFF")
                or (v["etat"] in ("ABROGE", "MODIFIE") and v["fin"] < "2999-01-01"))
    return eligible and v["debut"] <= date < v["fin"]


def source_active(v, date):
    return en_vigueur(v, date) if date else v["etat"] in ("VIGUEUR", "VIGUEUR_DIFF", "ABROGE_DIFF")
