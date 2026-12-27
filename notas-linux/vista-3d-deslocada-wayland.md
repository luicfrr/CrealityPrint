# Vista 3D deslocada ou congelada depois de fatiar (Wayland)

## Sintoma

Raro, ao fatiar (visto com "Fatiar tudo", várias placas): a imagem da vista 3D sobe e cobre a parte esquerda da barra superior. Alguns elementos aparecem duplicados (botão "Send print", ícone do assistente), e a vista parece congelada até reabrir o app.

## O que acontece

No Wayland o wxWidgets desenha cada vista OpenGL numa superfície própria (uma *subsurface*), posicionada sobre a janela. Quem posiciona essa camada é o próprio wxWidgets, em `src/unix/glegl.cpp`, e só o faz quando a vista é mostrada ou muda de tamanho.

Se só um painel que contém a vista muda de lugar, sem que a vista mude de tamanho, o GTK não avisa a vista, e a camada OpenGL fica onde a vista estava. O desenho fica deslocado e o mouse continua indo para a posição real.

## Reprodução (wxWidgets 3.3.2, a mesma tag `orca-3.3.2` do Flatpak)

Programa mínimo rodando no Weston sem tela, com `WAYLAND_DEBUG=client`: uma vista OpenGL de tamanho fixo, abaixo de um painel de 40 px. Esconder esse painel sobe a vista de y=100 para y=60.

- Sem a correção: o único `wl_subsurface.set_position` enviado é `(26, 100)`, na criação. A camada fica em y=100 enquanto a vista está em y=60.
- Com a correção: `(26, 100)` → `(26, 60)` → `(26, 100)`, acompanhando a vista nos dois sentidos, e uma chamada só por mudança.

Também testados: troca repetida entre duas vistas no mesmo lugar (como Preparar ↔ Pré-visualizar), destruir uma vista e fechar a janela, sem avisos nem erros. O código do wxWidgets `master` tem o mesmo comportamento, então isso ainda não foi corrigido lá.

## Correção

`flatpak/patches/0002-wxGLCanvas-follow-ancestor-moves-on-Wayland.patch`, aplicada ao módulo wxWidgets do manifesto. Enquanto a camada existe, a posição também é atualizada depois de cada alocação da janela principal, que fecha todo ciclo de layout do GTK. A nova posição só é enviada quando mudou.

## O que ainda não está confirmado

Ainda não sei qual painel do CrealityPrint se mexe durante o fatiamento. O deslocamento na captura é a altura da barra superior. Os elementos duplicados embaixo podem indicar uma segunda vista OpenGL que ficou visível. A correção resolve o deslocamento, mas não esse segundo caso, se for ele.

Se acontecer de novo, antes de fechar o app:

1. Redimensione a janela ou a barra lateral direita. Se a imagem voltar ao lugar, era o deslocamento.
2. Se não voltar, alterne entre as abas Preparar e Pré-visualizar. Se isso resolver, era uma vista que ficou visível por baixo da outra.
