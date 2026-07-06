"""
Apelidos locais - biblioteca e asset individual.

O nome de cada BIBLIOTECA vem do melville.json (confiável, confirmado
com dados reais). O nome de cada ASSET individual, por outro lado, vive
dentro de um arquivo binário proprietário (manifest/manifest.base) que
não conseguimos ler de forma confiável ainda - por isso, além de tentar
fontes automáticas (cache.json, se confirmado), sempre é possível
renomear manualmente qualquer asset ou biblioteca aqui no app. Uma vez
renomeado, fica salvo permanentemente e pesquisável.

Arquivo: ~/.resolve_asset_bridge/aliases.json
"""
import json
from pathlib import Path

ALIASES_FILE = Path.home() / ".resolve_asset_bridge" / "aliases.json"


def _ensure_dir() -> None:
    ALIASES_FILE.parent.mkdir(parents=True, exist_ok=True)


def _load_all() -> dict:
    if not ALIASES_FILE.exists():
        return {"libraries": {}, "assets": {}}
    try:
        data = json.loads(ALIASES_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"libraries": {}, "assets": {}}
    data.setdefault("libraries", {})
    data.setdefault("assets", {})
    return data


def _save_all(data: dict) -> None:
    _ensure_dir()
    ALIASES_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def get_library_alias(library_id: str, fallback: str) -> str:
    return _load_all()["libraries"].get(library_id, fallback)


def set_library_alias(library_id: str, name: str) -> None:
    data = _load_all()
    data["libraries"][library_id] = name
    _save_all(data)


def get_asset_alias(asset_id: str, fallback: str) -> str:
    return _load_all()["assets"].get(asset_id, fallback)


def set_asset_alias(asset_id: str, name: str) -> None:
    data = _load_all()
    data["assets"][asset_id] = name
    _save_all(data)
