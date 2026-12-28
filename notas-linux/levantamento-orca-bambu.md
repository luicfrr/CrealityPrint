# Levantamento: correções do Orca Slicer e do Bambu Studio para o CrealityPrint

Feito em 2026-12-28 sobre o `master` do OrcaSlicer (até `9ecc3aa7b`), o do BambuStudio (até `9d78c04ef`) e o CrealityPrint v7.3.4.

## Situação (2026-12-28)

- `97e2d0a6e` (vista congelada): a Creality já incluiu a mesma correção na sincronização `release-261230` (1db0d647). Na `linux-dev` entrou como backport (c0e9c8f8) até a `linux-dev` receber essa sincronização.
- wxWidgets `89844cb1f`: Flatpak da `linux-dev` atualizado (f5bc1135). O nosso patch do wxGLCanvas se aplica sem mudanças.
- `9d208fe9e`: branch `fix/object-list-exit-crash`, descrição `pr-object-list-exit-crash-descricao.md`.
- `10d655725`: branch `fix/object-clipper-multi-instance`, descrição `pr-object-clipper-multi-instance-descricao.md`.
- `2d431a960`: branch `fix/combine-infill-above-raft`, descrição `pr-combine-infill-above-raft-descricao.md`.
- `a03e31fd6`: não se aplica ao Linux (só Windows, ao descarregar a DLL).
- `ac6360fc8`: o problema descrito é do macOS; fica para depois.
- `36fb9905e`: a CrealityPrint ainda não tem o `_set_shown_canvas_current()` do Orca (`42009cf385`); fica para depois, se a pré-visualização travar depois de mudar uma configuração.

## Base do CrealityPrint 7

Comparando as opções de fatiamento (`PrintConfig.cpp`), o CrealityPrint 7.3.4 fica entre o Orca 2.2 e o 2.3, ou seja, começo de 2025. Ele também trouxe partes do Bambu Studio para várias extrusoras (`extruder_variant`, `nozzle_flush_dataset`...). Desde o Orca 2.3.0 (2025-03-18) há cerca de 8300 commits no Orca.

| Versão do Orca | Opções novas | Delas no CrealityPrint |
|---|---|---|
| 2.1 → 2.2 | 20 | 9 |
| 2.2 → 2.3.0 | 16 | 5 (fuzzy skin) |
| 2.3.0 → 2.3.1 | 13 | 1 |
| 2.3.1 → 2.3.2 | 59 | 13 (várias extrusoras, do Bambu) |
| 2.3.2 → 2.4 | 36 | 3 |
| 2.4 → 2.5 | 110 | 5 |

## 1. Prioridade: afetam o que você usa

| Orca | O que corrige | No CrealityPrint |
|---|---|---|
| `97e2d0a6e` (#17739) | Preparar e Pré-visualizar usam a mesma janela (o Plater). A cada troca de aba ela era escondida e mostrada de novo, o que no GNOME Wayland deixava uma **cópia congelada da vista 3D no canto superior esquerdo** (Orca #17189). É o sintoma da vista 3D deslocada. | Mesmo código em `Notebook.hpp` (`DoShowPage`). Porte direto, ~12 linhas. |
| `36fb9905e` (#16109) | Flatpak travando e caminhos vazios na pré-visualização depois de mudar uma configuração: o G-code era carregado com o contexto OpenGL de outra biblioteca (WebKitGTK) ativo. | Não tem o `_set_shown_canvas_current()`; precisa adaptar um pouco. |
| `b44c39c100` (fork do wxWidgets do Orca) | Ao perder o ponteiro (mouse ou tablet desconectado), o wxWidgets podia derrubar a conexão Wayland e encerrar o app. | Nosso Flatpak usa a tag `orca-3.3.2`. O Orca usa `89844cb1f`, que inclui essa correção. |
| `9d208fe9e` (#18370) | Travamento ao fechar o app no Linux: o wxGTK manda um "fim da edição" para a lista de objetos já destruída. | `~ObjectList()` igual, sem desligar o handler. |
| `10d655725` (#18545) | Travamento ao clicar na lista em um objeto com várias cópias com a pintura, o corte ou a ferramenta de brim aberta. | `ObjectClipper::on_update()` igual. |
| `ac6360fc8` | Travamento ao apagar um objeto, ou fechar o app, com o nome dele em edição. | A conferir. |
| `a03e31fd6` (do Bambu `355d71eee`) | App travado ao fechar se a thread de backup morreu com a trava. | A conferir, perto da nossa PR #672. |
| `2d431a960` (#18279) | Travamento ao fatiar com "combinar preenchimento" e raft. | A conferir. |
| `3c72223aa` (#17441) | Travamentos quando o contexto OpenGL não pode ser ativado. | A conferir. |

## 2. Linux e GTK

| Orca | O que corrige |
|---|---|
| `ed6add401` (#18205) | Dicas da lista de objetos que não aparecem no Linux. |
| `cbda0ba05` | Tamanhos negativos pedidos ao GTK (avisos e controles mal dimensionados). |
| `6d34b3c80` (#15447) | Pasta padrão errada no "Salvar como" do Linux. |
| `8dec6c7bc` (#17806) | Interface que não se ajusta quando a escala de texto do GNOME muda. |
| `9d96950a0`, `2c91bfe0d` | Listas suspensas fechando ou exigindo dois cliques no Wayland quando uma dica está aberta. |

## 3. Já corrigidos do mesmo jeito por nós (servem de referência nas PRs)

| Orca | Nossa correção |
|---|---|
| `7ad819a2f` Check the Type 2 prime tower for conflicts on every plate | Branch `fix/prime-tower-conflict-check-plate-origin` |
| `f52e1e0af` (#18188) Accept a comma or a point as the decimal separator in canvas number fields | PR #705 |

## 4. Bambu Studio e economia na troca de filamento

O CrealityPrint já tem o principal:
- purga dentro do preenchimento, do suporte ou do objeto (`flush_into_*`);
- multiplicador de purga e cálculo do volume pela diferença de cor (`FlushVolCalc`);
- retração longa antes do corte (`long_retractions_when_cut`);
- ordem de troca que minimiza a purga (`ToolOrdering`);
- na 7.3.4, a purga cronometrada própria do CFS.

O que o Bambu Studio tem a mais não serve ao CFS:
- purga rápida, com temperatura e vazão próprias (`filament_flush_temp`, `support_fast_purge_mode`): depende do firmware da Bambu;
- modo econômico de purga (`prime_volume_mode`) e retração ao trocar de extrusora (`*_when_ec`): são para impressoras com duas extrusoras.

Não compensa portar. Para gastar menos filamento, vale mais ajustar as opções que já existem.
