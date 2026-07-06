# Correção: Console oculto com gui_main.pyw

## O problema

Embora o spec do PyInstaller tivesse `console=False`, o console CMD ainda aparecia na execução.

## A causa

Quando você está desenvolvendo/testando, rodar `python main.py` abre um console CMD no Windows (comportamento padrão de Python). O `console=False` só se aplica ao executável gerado pelo PyInstaller, e em certas circunstâncias pode não ser respeitado se há exceções sendo lançadas durante a inicialização.

## A solução

**Extensão `.pyw`** (Python GUI) em vez de `.py`:
- `.py` = Python normal (abre console)
- `.pyw` = Python GUI mode (sem console, nunca)

Criamos `gui_main.pyw` como entry point, que é equivalente ao `main.py` mas força o modo GUI no Windows. Isso garante **zero console CMD** em qualquer circunstância.

## O que mudou

| Antes | Depois |
|-------|--------|
| `main.py` → entry point | `gui_main.pyw` → entry point |
| `console=False` no spec | `console=False` + `.pyw` (redundante, mas garante) |
| Possivelmente console visível | **100% console oculto** |

## Arquivos alterados

1. **gui_main.pyw** (novo) — wrapper que inicia a UI sem console
2. **resolve_asset_bridge.spec** — agora usa `gui_main.pyw` como `['gui_main.pyw']`
3. **build.bat** — agora ofusca `gui_main.pyw` também
4. **.github/workflows/build-windows.yml** — idem

## Como usar

Rode normalmente:
```bash
build.bat  # Gera o BridgeResolve.exe
```

O `.pyw` é tratado como `.py` pelo PyArmor e PyInstaller — não precisa fazer nada diferente.

## Teste

Após gerar o .exe, clique nele — nenhuma janela CMD deve aparecer, absolutamente.

---

Se você quiser rodar para debug do código-fonte, use:
```bash
python gui_main.pyw
```
(Ou `python main.py` pra teste rápido com console, se precisar de mensagens de debug.)
