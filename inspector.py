"""
FERRAMENTA DE DIAGNÓSTICO - rode isso PRIMEIRO, antes de usar o app.

A estrutura interna das Creative Cloud Libraries não é documentada
oficialmente para terceiros. Este script escaneia a pasta local
sincronizada pelo Creative Cloud desktop no seu computador e imprime:

1. A árvore de pastas encontrada (para confirmar os nomes de subpastas
   como "LIBS", "creative_cloud", "dcx", "Renditions").
2. Uma amostra do conteúdo de arquivos .json encontrados (para entender
   o formato real dos manifestos de cor e imagem).

Cole a saída deste script de volta na conversa para ajustarmos
cc_parser.py com a estrutura exata do seu ambiente.
"""
from pathlib import Path
import json

from config import get_cc_libraries_path


def print_tree(path: Path, prefix: str = "", max_depth: int = 6, depth: int = 0) -> None:
    if depth > max_depth:
        return
    try:
        entries = sorted(path.iterdir())
    except PermissionError:
        print(f"{prefix}[sem permissão de leitura]")
        return
    except Exception as e:
        print(f"{prefix}[erro: {e}]")
        return

    for entry in entries:
        marker = "/" if entry.is_dir() else ""
        print(f"{prefix}{entry.name}{marker}")
        if entry.is_dir():
            print_tree(entry, prefix + "    ", max_depth, depth + 1)


def dump_sample_manifests(root: Path, limit: int = 5) -> None:
    count = 0
    for json_file in root.rglob("*.json"):
        if count >= limit:
            break
        print(f"\n--- {json_file} ---")
        try:
            content = json_file.read_text(encoding="utf-8", errors="ignore")
            print(content[:2000])
        except Exception as e:
            print(f"[erro lendo arquivo: {e}]")
        count += 1

    if count == 0:
        print("Nenhum arquivo .json encontrado dentro da pasta de bibliotecas.")


def dump_cache_and_manifest_files(root: Path, limit: int = 4) -> None:
    """
    Investiga especificamente os arquivos 'cache.json' (dentro de pastas
    renditions/) e 'manifest' (sem extensão, dentro de pastas dcx/) -
    candidatos a conter o nome de cada asset individual, que é o que
    falta pro parser reconhecer nomes automaticamente (em vez de exigir
    renomear cada asset manualmente no app).
    """
    print("\n--- Arquivos cache.json encontrados ---")
    count = 0
    for cache_file in root.rglob("cache.json"):
        if count >= limit:
            break
        print(f"\n>>> {cache_file}")
        try:
            content = cache_file.read_text(encoding="utf-8", errors="ignore")
            print(content[:2500])
        except Exception as e:
            print(f"[erro lendo arquivo: {e}]")
        count += 1
    if count == 0:
        print("Nenhum cache.json encontrado.")

def analyze_manifest(manifest_path: Path, max_elements_to_dump: int = 3) -> None:
    """
    O manifest é JSON de verdade (confirmado). Aqui a gente:
    1. Extrai todos os "elementos" (assets individuais) - cada um tem
       type (cor/imagem/etc), name, e possivelmente library#groups
       (indicando a pasta/grupo dentro da biblioteca - ex: por cliente).
    2. Procura nós que possam ser a DEFINIÇÃO de cada grupo (nome do
       grupo, não só o ID), pra conseguirmos mapear
       id_do_grupo -> "Nome do Cliente".
    """
    print(f"\n>>> Analisando manifest: {manifest_path}")
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8", errors="ignore"))
    except Exception as e:
        print(f"Não deu pra parsear como JSON: {e}")
        return

    print(f"Chaves no nível raiz: {list(data.keys())}")
    print(f"Nome da biblioteca (no próprio manifest): {data.get('name')}")

    elements = []
    possible_group_defs = {}
    all_group_ids_referenced = set()

    def walk(node):
        if isinstance(node, dict):
            node_type = node.get("type", "")
            if isinstance(node_type, str) and node_type.startswith("application/vnd.adobe.element."):
                elements.append(node)
                for group_key in node.get("library#groups", {}).keys():
                    all_group_ids_referenced.add(group_key)
            elif "name" in node and "id" in node:
                possible_group_defs[node["id"]] = node.get("name")
            for child in node.get("children", []) or []:
                walk(child)
        elif isinstance(node, list):
            for item in node:
                walk(item)

    walk(data)

    print(f"\nTotal de elementos (assets) encontrados: {len(elements)}")
    print(f"IDs de grupo referenciados pelos elementos (únicos): {len(all_group_ids_referenced)}")
    print(f"Nós com nome+id que poderiam ser definição de grupo: {len(possible_group_defs)}")

    print("\n--- IDs de grupo referenciados (amostra) ---")
    for gid in list(all_group_ids_referenced)[:10]:
        # Verifica se algum nó nomeado bate com esse ID (removendo prefixo $default# se houver)
        clean_id = gid.split("#")[-1] if "#" in gid else gid
        match = possible_group_defs.get(clean_id) or possible_group_defs.get(gid)
        print(f"  {gid}  ->  nome encontrado: {match}")

    print(f"\n--- Amostra de {max_elements_to_dump} elementos completos (JSON inteiro, sem cortar) ---")
    for el in elements[:max_elements_to_dump]:
        print(json.dumps(el, indent=2, ensure_ascii=False))
        print("---")


def analyze_all_manifests(root: Path) -> None:
    for manifest_path in root.rglob("manifest"):
        if manifest_path.name == "manifest.base":
            continue
        analyze_manifest(manifest_path)


def main() -> None:
    root = get_cc_libraries_path()
    print(f"Procurando bibliotecas CC em: {root}\n")

    if not root.exists():
        print(
            "Pasta não encontrada. Verifique se:\n"
            "  1. O Creative Cloud desktop está instalado e logado.\n"
            "  2. Você tem ao menos uma biblioteca sincronizada "
            "(abra o painel Libraries em qualquer app Adobe).\n"
        )
        return

    print("=== ÁRVORE DE PASTAS ===")
    print_tree(root)

    print("\n\n=== AMOSTRA DE MANIFESTOS JSON ===")
    dump_sample_manifests(root)

    print("\n\n=== INVESTIGAÇÃO: cache.json e manifest (nomes de asset) ===")
    dump_cache_and_manifest_files(root)

    print("\n\n=== ANÁLISE DO MANIFEST COMO JSON (grupos/pastas por cliente) ===")
    analyze_all_manifests(root)


if __name__ == "__main__":
    main()
