# Bridge Resolve — plano de identidade visual
### a Jubart solution

Documento de referência para handoff. Contém o sistema de tokens completo,
o racional de cada escolha, e notas técnicas para quem for implementar
(PySide6 hoje, possivelmente outro shell no futuro).

---

## 0. Ponto de partida

**Quem usa:** editores de vídeo, sozinhos, em sessões longas, normalmente
em salas escurecidas ao lado do preview do Resolve.
**O que a tela precisa fazer:** deixar óbvio "isto é do cliente X" e
confirmar "isto foi importado" — o resto é ruído.
**Risco a evitar:** o "oceano genérico" de IA (gradiente ciano-marinho,
bolhas, vibe de app de meditação). A direção aqui é **profundidade e
bioluminescência**, não superfície turística — combina melhor com o
ambiente real de uso (escuro, técnico) e evita o clichê.

---

## 1. Paleta

| Nome | Hex | Papel |
|---|---|---|
| Abyss | `#0B1220` | fundo base da aplicação |
| Midwater | `#141F33` | painéis, cards, superfícies elevadas |
| Midwater 2 | `#1A2740` | superfícies ainda mais elevadas (toasts, modais) |
| Bioluminescência | `#4CF2C0` | accent primário — interação, confirmação, foco |
| Corrente | `#3E7CB1` | accent secundário — estados neutros/informativos |
| Espuma | `#E8F1F3` | texto principal sobre fundo escuro |
| Espuma dim | `#96A6B3` | texto secundário, labels, placeholders |
| Coral | `#E8604C` | erro/alerta — única cor quente do sistema |

Regra simples: **bioluminescência é a única cor que "brilha"** (glow via
box-shadow difuso). Corrente e coral nunca têm glow — isso mantém o
brilho como sinalizador exclusivo de "isto é interativo/confirmado".

---

## 2. Tipografia

| Papel | Fonte | Onde usar |
|---|---|---|
| Display | **Fraunces** (optical sizing ativado) | nome do app, títulos de estado vazio - com moderação, nunca em texto de UI comum |
| Corpo/UI | **Sora** | todo o resto: botões, labels, texto de card |
| Dados/mono | **IBM Plex Mono** | hex de cor, extensão de arquivo, contadores |

Fraunces tem curvas quase líquidas nos pesos ópticos maiores — é o único
lugar onde a personalidade "orgânica" do tema aparece; em texto de UI
normal isso cansaria a leitura, por isso fica restrito ao nome/hero.

---

## 3. Layout — mapeamento conceito → funcionalidade real

| Conceito | Elemento real do app | Comportamento |
|---|---|---|
| Correntes | árvore de navegação (biblioteca > cliente) | gradiente vertical sutil sugerindo profundidade; clientes em ordem alfabética, "Todos os clientes" sempre no topo |
| Sonar | campo de busca | ícone de sonda; ping sutil ao focar |
| Poças de maré | grid de assets, agrupado por cliente | cards com halo suave no hover |
| Horizonte | divisor sob a barra superior | linha em forma de onda - dupla leitura: horizonte do mar E waveform de áudio (domínio do editor) |
| Pulso bioluminescente | confirmação de importação | ver seção 4 - é a ÚNICA animação ousada do sistema |

---

## 4. Assinatura visual (o único risco "ousado")

Ao clicar num asset pra importar: um anel de luz teal se expande do
ponto exato do clique até cobrir o card, dissipando-se em ~700ms,
seguido de um toast curto ("Enviado ao Media Pool"). A metáfora é
literal: **perturbar bioluminescência na água escura** - e liga
diretamente à função real do clique (confirmar uma ação que "traz à
tona" um asset perdido).

Tudo em volta disso fica quieto: hover é só leve elevação + brilho de
borda, sem outras animações concorrendo por atenção.

---

## 5. Copy / voz da interface

Seguindo o princípio de "interface fala como interface, não como
pessoa": confirmações no passado, sem ponto de exclamação forçado, sem
"por favor". Exemplos:
- Import bem-sucedido: `"Logo principal" enviado ao Media Pool`
- Falha: `Não foi possível importar. Verifique se o Resolve está aberto.`
- Estado vazio (cliente sem assets): `Nenhum asset aqui ainda.`

---

## 6. Notas de implementação (para quando for construir de fato)

O app atual é **PySide6** (desktop, Qt). Isso importa porque:

- **O que funciona bem em QSS (stylesheet do Qt):** cores sólidas,
  gradientes lineares simples, border-radius, mudança de estado em
  hover/focus via seletor.
- **O que NÃO existe nativamente em QSS:** blur, glow difuso real
  (box-shadow com spread), animação de keyframes CSS. Pra replicar o
  "pulso bioluminescente" e os halos de glow, o caminho é:
  - `QGraphicsDropShadowEffect` para os halos estáticos (funciona bem,
    é nativo do Qt).
  - `QPropertyAnimation` + um `QGraphicsOpacityEffect`/custom paint
    para a animação do ping (mais trabalho manual, mas viável).
  - Alternativa mais rápida de implementar com fidelidade visual maior:
    trocar o shell de UI de Qt Widgets puro para **Qt WebEngine**
    (renderiza HTML/CSS/JS real dentro da janela do app) - aí o mockup
    HTML anexo se torna quase diretamente aproveitável. Vale essa
    decisão de arquitetura ser tomada explicitamente antes de começar a
    implementação, não descoberta no meio do caminho.

Este documento + o arquivo `fathom_mockup.html` (referência visual
navegável) são o material para passar adiante na fase de implementação.
