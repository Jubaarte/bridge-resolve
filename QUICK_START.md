# Bridge Resolve — Instalação em 3 passos

## Opção A: Você quer INSTALAR E USAR (recomendado)

### Passo 1: Instale NSIS (uma vez só, leva 2 minutos)
1. Baixe em: https://nsis.sourceforge.io/Download
2. Instale normalmente (next → next → finish)
3. Reinicie o computador

### Passo 2: Prepare o instalador
1. Descompacte `bridge_resolve.zip`
2. Abra `Command Prompt` (CMD) nessa pasta
3. Cole e rode:
   ```
   build.bat
   ```
   Espere terminar (vai instalar dependências, depois mostra uma mensagem)

### Passo 3: Crie o instalador final
1. Na pasta `bridge_resolve/`, clique direito em `installer.nsi`
2. Escolha **"Compile NSIS Script"**
3. Aparece `BridgeResolve-Setup.exe` — clique nele
4. **Pronto!** Instalou. Procure no menu Iniciar por "Bridge Resolve"

---

## Opção B: Você SÓ QUER O EXECUTÁVEL (sem instalar)

Se você quer só o `.exe` solto (sem instalador):

1. Descompacte `bridge_resolve.zip`
2. Abra CMD nessa pasta
3. Cole:
   ```
   build.bat
   ```
4. Quando terminar, vá em `dist/` — tem `BridgeResolve.exe` pronto
5. **Coloque em qualquer lugar, clique e roda** (sem console, sem lixo)

---

## Opção C: Você já tem tudo pronto (pré-compilado)

Se você recebeu um `.exe` ou um `Setup.exe` já pronto:
- **`.exe` solto**: clique e pronto
- **`Setup.exe`**: clique, espera instalar, procura no menu Iniciar

---

## Problemas comuns

**P: Aparece aviso "Publisher Unknown" ao rodar?**
A: Clique "More info" → "Run anyway". É normal pra software novo sem certificado digital.

**P: "build.bat" deu erro?**
A: Rode como **Administrador** (clique direito no CMD, "Run as administrator")

**P: Não consigo instalar NSIS?**
A: Quer que eu entregue o `Setup.exe` já pronto? Avisa aí.

**P: Posso distribuir o `.exe` pra outras pessoas?**
A: Sim! Seja o arquivo solto ou o instalador. Funciona em qualquer Windows 10+

---

**Resumo:**
- Opção rápida: `build.bat` + pega o exe em `dist/`
- Opção profissional: instala NSIS + compila o `.nsi` → distribuir `Setup.exe`

Dúvidas? Tira uma screenshot do erro e manda.

---

Preparado por Claude • Bridge Resolve (a Jubart solution) • 2026-07-06
