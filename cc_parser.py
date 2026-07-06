"""
Parser da estrutura local das Creative Cloud Libraries.

Versão definitiva, baseada no manifest real (JSON completo, confirmado
com dados reais do usuário via inspector.py) em vez de heurísticas.

Cada biblioteca tem um arquivo `manifest` (JSON, apesar de não ter
extensão) com uma árvore de "elementos" (assets). Cada elemento tem:

  - "type": tipo do elemento. Os que nos interessam:
        "application/vnd.adobe.element.color+dcx"  -> cor
        "application/vnd.adobe.element.image+dcx"   -> logo
    (outros tipos como "characterstyle" - fontes - são ignorados,
    fora do escopo deste app)
  - "name" (ou "library#autoName" como fallback): nome real do asset,
    definido pela própria Adobe/usuário - não é mais um ID críptico.
  - "library#groups": referência ao grupo/pasta dentro da biblioteca -
    CONFIRMADO que corresponde exatamente à organização por CLIENTE que
    o usuário usa no painel Libraries da Adobe (ex: "STELLA", "TRUSTH").
    O nome do grupo fica em outro nó do mesmo manifest, com "id" igual
    à parte final da chave de library#groups (formato "$default#<id>").

Para logos, a imagem de preview vem de cache.json dentro da pasta
renditions/<lib_id>/, que mapeia id_do_elemento -> arquivo .png.
Para cores, o valor RGB já vem embutido no próprio manifesto
(children[].color#data.value), sem precisar de nenhum arquivo externo.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import json

from aliases import get_library_alias, get_asset_alias

KNOWN_AREAS = {
    "creative_cloud": "private",
    "collaborated": "shared",
}

ELEMENT_TYPE_MAP = {
    "application/vnd.adobe.element.color+dcx": "color",
    "application/vnd.adobe.element.image+dcx": "logo",
}

UNGROUPED_LABEL = "Sem pasta"


@dataclass
class LibraryAsset:
    id: str
    name: str
    library_id: str
    library_name: str
    ownership: str
    group_name: str  # divisão por cliente dentro da biblioteca
    asset_type: str  # "logo" ou "color"
    thumbnail_path: Optional[Path] = None
    hex_color: Optional[str] = None
    sort_key: str = ""


def _find_adobe_id_dirs(libs_root: Path) -> list[Path]:
    if not libs_root.exists():
        return []
    return [p for p in libs_root.iterdir() if p.is_dir() and p.name.endswith("_AdobeID")]


def _discover_library_ids(adobe_id_dir: Path) -> list[tuple[str, str]]:
    """Retorna [(library_id, area), ...] varrendo creative_cloud/dcx e
    collaborated/dcx."""
    result = []
    for area in KNOWN_AREAS:
        dcx_root = adobe_id_dir / area / "dcx"
        if not dcx_root.exists():
            continue
        for lib_dir in dcx_root.iterdir():
            if lib_dir.is_dir():
                result.append((lib_dir.name, area))
    return result


def _load_rendition_cache(renditions_dir: Path) -> dict:
    cache_path = renditions_dir / "cache.json"
    if not cache_path.exists():
        return {}
    try:
        data = json.loads(cache_path.read_text(encoding="utf-8", errors="ignore"))
        return data.get("renditions", {})
    except Exception:
        return {}


def _best_rendition_file(entry: dict) -> Optional[str]:
    """entry é tipo {"104": "arquivo.png", "202": "arquivo2.png"} -
    pega a maior resolução disponível."""
    if not entry:
        return None
    try:
        best_key = max(entry.keys(), key=lambda k: int(k))
    except Exception:
        best_key = next(iter(entry))
    return entry.get(best_key)


def _extract_color_rgb(element: dict) -> Optional[str]:
    for child in element.get("children", []) or []:
        color_data = child.get("color#data")
        if color_data and color_data.get("mode") == "RGB":
            value = color_data.get("value", {})
            try:
                r = int(round(float(value["r"])))
                g = int(round(float(value["g"])))
                b = int(round(float(value["b"])))
                r, g, b = (max(0, min(255, c)) for c in (r, g, b))
                return f"{r:02X}{g:02X}{b:02X}"
            except Exception:
                continue
    return None


def _parse_manifest(manifest_path: Path) -> tuple[str, list[dict], dict]:
    """Retorna (nome_da_biblioteca, lista_de_elementos, registro_de_nomes).
    O registro de nomes serve pra resolver o nome do grupo/cliente."""
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception:
        return ("", [], {})

    library_name = data.get("name", "")
    elements: list[dict] = []
    name_registry: dict[str, str] = {}

    def walk(node):
        if isinstance(node, dict):
            node_type = node.get("type", "")
            if isinstance(node_type, str) and node_type in ELEMENT_TYPE_MAP:
                elements.append(node)
            elif "name" in node and "id" in node:
                name_registry[node["id"]] = node["name"]
            for child in node.get("children", []) or []:
                walk(child)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)
    return library_name, elements, name_registry


def _resolve_group_name(element: dict, name_registry: dict) -> str:
    groups = element.get("library#groups") or {}
    if not groups:
        return UNGROUPED_LABEL
    group_key = next(iter(groups.keys()))
    clean_id = group_key.split("#")[-1] if "#" in group_key else group_key
    return name_registry.get(clean_id, UNGROUPED_LABEL)


def _parse_library(adobe_id_dir: Path, area: str, library_id: str) -> list[LibraryAsset]:
    manifest_path = adobe_id_dir / area / "dcx" / library_id / "manifest"
    renditions_dir = adobe_id_dir / area / "renditions" / library_id

    if not manifest_path.exists():
        return []

    guessed_name, elements, name_registry = _parse_manifest(manifest_path)
    library_name = get_library_alias(library_id, guessed_name or f"Biblioteca ({library_id[:8]})")
    ownership = KNOWN_AREAS.get(area, "desconhecida")
    rendition_cache = _load_rendition_cache(renditions_dir)

    assets: list[LibraryAsset] = []
    for element in elements:
        node_type = ELEMENT_TYPE_MAP.get(element.get("type", ""))
        if node_type is None:
            continue

        element_id = element["id"]
        default_name = (
            element.get("name") or element.get("library#autoName") or f"Asset ({element_id[:6]})"
        )
        asset_name = get_asset_alias(element_id, default_name)
        group_name = _resolve_group_name(element, name_registry)
        group_meta = next(iter((element.get("library#groups") or {}).values()), {})
        sort_key = group_meta.get("order", "")

        if node_type == "color":
            hex_color = _extract_color_rgb(element)
            if not hex_color:
                continue
            assets.append(LibraryAsset(
                id=element_id, name=asset_name, library_id=library_id,
                library_name=library_name, ownership=ownership,
                group_name=group_name, asset_type="color",
                hex_color=hex_color, sort_key=sort_key,
            ))
        elif node_type == "logo":
            rendition_entry = rendition_cache.get(element_id)
            rendition_file = _best_rendition_file(rendition_entry)
            if not rendition_file:
                continue
            thumb_path = renditions_dir / rendition_file
            if not thumb_path.exists():
                continue
            assets.append(LibraryAsset(
                id=element_id, name=asset_name, library_id=library_id,
                library_name=library_name, ownership=ownership,
                group_name=group_name, asset_type="logo",
                thumbnail_path=thumb_path, sort_key=sort_key,
            ))

    return assets


def parse_all_libraries(cc_libraries_path: Path) -> list[LibraryAsset]:
    libs_root = cc_libraries_path / "LIBS"
    all_assets: list[LibraryAsset] = []

    for adobe_id_dir in _find_adobe_id_dirs(libs_root):
        for library_id, area in _discover_library_ids(adobe_id_dir):
            all_assets.extend(_parse_library(adobe_id_dir, area, library_id))

    return all_assets
