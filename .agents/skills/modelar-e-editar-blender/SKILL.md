---
name: modelar-e-editar-blender
description: Edição e modelagem no Blender para impressão 3D em resina MSLA via Blender MCP (ou scripts bpy) — corte com pinos/encaixes (keying), bases de miniatura, kitbashing, reforço de partes finas e modelagem a partir de foto de referência, sempre em milímetros e validada no validar_stl.py.
---

# Modelar e Editar para Resina no Blender (`modelar-e-editar-blender`)

Pergunta-guia: **a geometria criada ou alterada no Blender é fisicamente imprimível em resina MSLA (estanque, em milímetros, sem paredes finas demais) e foi validada antes de ir para o CHITUBOX?**

Este arquivo tem o que vale em **todo** pedido: entrada, roteamento, regras físicas e entrega. O detalhe de cada caminho está em `references/` — leia **só** o arquivo do caminho escolhido (tabela "Onde está cada coisa").

> **Auto-atualização**: antes de começar, rode `.\scripts\sync_repo.ps1`. Se descobrir melhoria reutilizável, siga `.agents/skills/evolucao-continua/SKILL.md`.
> **Atalho**: se o usuário quiser apenas **reparar, escalar ou converter** um arquivo pronto sem mexer na geometria, roteie para `prep-malha-blender` (mais rápido e leve em PC fraco).

## Protocolo de Entrada (sempre)

1. **Interprete o pedido**: arquivo de entrada (ou peça do zero), tipo de edição (corte, base, reforço/kitbash ou modelagem de foto), altura/dimensão final em **mm** e caminho de saída (novo arquivo, nunca sobrescrever original).
2. **Se faltar dado essencial, pergunte antes de editar** (dimensão em mm, local do corte, diâmetro da base, folga desejada). Nunca invente medidas.
3. **Confirme o plano em 1 linha** e leia apenas a referência necessária em `references/`.
4. **Execute via Blender MCP** quando conectado (ou gere script `bpy` headless no fallback), valide no `scripts/validar_stl.py` e entregue veredito explícito (**APROVADO / APROVADO COM RESSALVAS / REPROVADO**).

## Onde está cada coisa (leia só o que o pedido precisa)

| Quando o pedido for... | Leia |
| --- | --- |
| Conectar/operar via **Blender MCP**, organizar coleções (`COL_Original_Backup`, `COL_Cutters`), fallback `bpy` e modo leve para notebook fraco | `references/blender-mcp.md` |
| **Cortar peça grande em partes** com pinos/encaixes (*keying*), tolerâncias em resina (`0,20–0,30 mm`) e Booleans `Exact` | `references/corte-e-encaixes.md` |
| **Criar base de miniatura** (`25/32/40/50 mm`), texto/relevo físico, **kitbashing** ou **engrossar partes finas** reprovadas no `--check-thickness` | `references/bases-e-kitbash.md` |
| **Modelar peça/prop a partir de foto** de referência (análise prévia, 3 níveis de geometria física e loop de screenshots) | `references/modelagem-por-referencia.md` |

## Regras Não Negociáveis (Resina MSLA)

1. **Unidade em milímetros**: cena sempre com `METRIC`, `scale_length = 0.001`, `length_unit = "MILLIMETERS"` (1 unidade = 1 mm) + `Apply Rotation & Scale` antes de booleans ou exportação.
2. **Só existe geometria física**: não dependa de *normal map*, textura PBR ou UV. Todo detalhe (escamas, letras, frisos, painéis) precisa de relevo físico `>= 0,3 mm`.
3. **Espessura mínima**: paredes, lâminas, antenas e pontas `>= 1,2 mm` (ver `docs/regras-resina.md`).
4. **Não-destrutivo e reversível**: nunca sobrescreva o arquivo original; mantenha cópia intocada em `COL_Original_Backup` e salve o `.blend` antes de rodar código via MCP.
5. **Hardware dinâmico**: consulte `hardware/impressora.md` para o volume útil — nunca fixe dimensões de máquina aqui.
6. **Validação obrigatória na entrega**: toda peça exportada passa por `validar-stl` (`--check-thickness`); se houver erro de malha pós-boolean, rode `scripts/reparar_stl.py` e revalide.

## Saída Obrigatória

- **Veredito**: `APROVADO` (código `0` no `validar_stl.py`) · `APROVADO COM RESSALVAS` (watertight com alertas de espessura/suportes) · `REPROVADO` (malha aberta/non-manifold ou fora do envelope).
- **Arquivos gerados**: caminho exato do(s) `.stl` exportado(s) e previews (quando gerados com `scripts/render_preview.py --views 4`).
- **Métricas**: dimensões finais em mm, volume estimado em mL e próximos passos no CHITUBOX.
