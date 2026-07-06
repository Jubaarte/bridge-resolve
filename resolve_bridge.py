"""
Ponte com o DaVinci Resolve via API oficial de scripting (Studio).

Baseado na configuração padrão documentada pela Blackmagic Design para
scripts externos em Python. Requer:
  - DaVinci Resolve Studio
  - Preferences > System > General > "External scripting using" = Local
"""
import os
import sys
import re
import tempfile
from pathlib import Path
from typing import Optional


def _configure_resolve_paths() -> None:
    """Define as variáveis de ambiente e o sys.path necessários para
    importar o módulo DaVinciResolveScript, de acordo com o SO."""
    if sys.platform.startswith("win"):
        api_path = os.path.join(
            os.environ.get("PROGRAMDATA", r"C:\ProgramData"),
            "Blackmagic Design", "DaVinci Resolve", "Support",
            "Developer", "Scripting",
        )
        lib_path = os.path.join(
            os.environ.get("PROGRAMFILES", r"C:\Program Files"),
            "Blackmagic Design", "DaVinci Resolve", "fusionscript.dll",
        )
    elif sys.platform == "darwin":
        api_path = (
            "/Library/Application Support/Blackmagic Design/"
            "DaVinci Resolve/Developer/Scripting"
        )
        lib_path = (
            "/Applications/DaVinci Resolve/DaVinci Resolve.app/"
            "Contents/Libraries/Fusion/fusionscript.so"
        )
    else:
        api_path = "/opt/resolve/Developer/Scripting"
        lib_path = "/opt/resolve/libs/Fusion/fusionscript.so"

    os.environ.setdefault("RESOLVE_SCRIPT_API", api_path)
    os.environ.setdefault("RESOLVE_SCRIPT_LIB", lib_path)

    modules_path = os.path.join(api_path, "Modules")
    if modules_path not in sys.path:
        sys.path.append(modules_path)


_configure_resolve_paths()


class ResolveConnectionError(Exception):
    pass


class ResolveBridge:
    """Encapsula a conexão com o Resolve e as operações de importação
    para o Media Pool."""

    def __init__(self) -> None:
        self.resolve = None
        self.project = None
        self._tmp_dir = tempfile.mkdtemp(prefix="resolve_asset_bridge_")

    def connect(self) -> bool:
        try:
            import DaVinciResolveScript as dvr_script
        except ImportError:
            return False

        try:
            self.resolve = dvr_script.scriptapp("Resolve")
            if self.resolve is None:
                return False
            project_manager = self.resolve.GetProjectManager()
            self.project = project_manager.GetCurrentProject() if project_manager else None
            return self.project is not None
        except Exception:
            self.resolve = None
            self.project = None
            return False

    def is_connected(self) -> bool:
        return self.project is not None

    def _get_media_pool(self):
        if self.project is None:
            raise ResolveConnectionError("Nenhum projeto do Resolve aberto no momento.")
        media_pool = self.project.GetMediaPool()
        if media_pool is None:
            raise ResolveConnectionError("Não foi possível acessar o Media Pool.")
        return media_pool

    def import_logo(self, file_path: str) -> bool:
        """Importa um arquivo de imagem (PNG, etc.) direto para o Media Pool,
        na pasta (bin) atualmente selecionada."""
        media_pool = self._get_media_pool()
        result = media_pool.ImportMedia([file_path])
        return bool(result)

    def import_color(self, hex_color: str, name: str) -> bool:
        """
        Gera um still 1920x1080 com a cor sólida exata (extraída da CC
        Library) e importa esse arquivo para o Media Pool.

        Nota: o Resolve não expõe, de forma documentada, um jeito de
        adicionar um gerador "Solid Color" nativo direto no Media Pool
        via scripting - por isso o caminho confiável é gerar o still.
        """
        from PIL import Image

        hex_color = hex_color.lstrip("#")
        if not re.match(r"^[0-9A-Fa-f]{6}$", hex_color):
            raise ValueError(f"Cor hex inválida: {hex_color}")

        r = int(hex_color[0:2], 16)
        g = int(hex_color[2:4], 16)
        b = int(hex_color[4:6], 16)

        safe_name = "".join(c for c in name if c.isalnum() or c in " _-").strip() or "cor"
        out_path = Path(self._tmp_dir) / f"{safe_name}_{hex_color}.png"

        img = Image.new("RGB", (1920, 1080), (r, g, b))
        img.save(out_path)

        return self.import_logo(str(out_path))
