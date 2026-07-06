"""
Configurações centrais do Resolve Asset Bridge.
"""
import platform
from pathlib import Path

APP_NAME = "Bridge Resolve"
APP_SUBTITLE = "a Jubart solution"

# Intervalo do polling automático de mudanças na biblioteca (segundos).
# Bibliotecas compartilhadas grandes (centenas de arquivos) tornam a
# varredura mais pesada, então o intervalo é mais espaçado que o normal
# - ainda roda em background thread, então não trava a UI de qualquer
# forma, mas evita gastar disco/CPU à toa.
AUTO_REFRESH_INTERVAL_MS = 30_000

SUPPORTED_IMAGE_EXT = {".png", ".jpg", ".jpeg"}


def get_cc_libraries_path() -> Path:
    """
    Retorna o caminho local onde o Creative Cloud desktop sincroniza
    automaticamente o conteúdo das Libraries.

    Windows: %APPDATA%\\Adobe\\Creative Cloud Libraries
    Mac:     /Library/Application Support/Adobe/Creative Cloud Libraries

    IMPORTANTE: a estrutura interna (subpastas) foi mapeada a partir de
    relatos da comunidade Adobe, não de documentação oficial. Rode
    inspector.py para validar contra o seu sistema real antes de confiar
    no parser (cc_parser.py) em produção.
    """
    system = platform.system()
    home = Path.home()

    if system == "Windows":
        return home / "AppData" / "Roaming" / "Adobe" / "Creative Cloud Libraries"
    elif system == "Darwin":
        return Path("/Library/Application Support/Adobe/Creative Cloud Libraries")
    else:
        raise RuntimeError(
            f"Sistema operacional não suportado para CC Libraries: {system}"
        )
