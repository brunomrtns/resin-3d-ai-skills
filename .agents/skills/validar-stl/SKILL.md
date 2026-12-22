---
name: validar-stl
description: Fluxo script-first para validar arquivos STL antes do fatiamento em resina, verificando watertight, geometria non-manifold, consistência de normais, autointerseções entre triângulos, dimensões em milímetros e volume em mililitros via CLI Python (scripts/validar_stl.py).
---

# Skill: Validação Determinística de Arquivos STL (`validar-stl`)

Esta skill executa a verificação técnica objetiva de um arquivo `.stl` utilizando o script determinístico `scripts/validar_stl.py` antes do fatiamento. **Nunca substitua a execução do script por estimativa subjetiva.**

> **Auto-atualização**: antes de começar, rode `.\scripts\sync_repo.ps1` (silencioso; atualiza a `main` quando limpa). Se descobrir melhoria reutilizável durante a sessão, siga `.agents/skills/evolucao-continua/SKILL.md`.

## Pré-requisitos e Dados Dinâmicos

Antes de executar, verifique ou solicite ao usuário:

1. **Caminho completo do arquivo `.stl`** no Windows 11.
2. **Unidade física assumida pelo arquivo** (`mm`, `cm`, `m` ou `in`). Arquivos `.stl` não armazenam metadados de unidade; na ausência de confirmação, inicie informando explicitamente `--unit mm` e confirme com o usuário se as dimensões resultantes correspondem ao esperado.
3. **Volume útil da impressora de destino**: consulte `hardware/impressora.md` (não fixe dimensões de máquina nesta skill; passe via `--build-volume X,Y,Z` se desejar checagem automática de envelope).
4. **Interpretador Python com `trimesh` e `numpy`**: consulte `hardware/ambiente-local.md` (ou crie o ambiente com `.\scripts\setup_env.ps1`). No Windows 11, utilize `.\.venv\Scripts\python.exe` (quando existir) ou `python` / `py -3.12` (evite `python3`, que pode apontar para o alias da Microsoft Store).

---

## Execução do Script CLI

Execute no PowerShell nativo (a partir da raiz do repositório):

```powershell
# Uso padrão (assume unidade de entrada em milímetros; autointerseções incluídas)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl"

# Especificando unidade de entrada explicitamente (mm, cm, m, in)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl" --unit cm

# Comparando opcionalmente com o volume de impressão obtido de hardware/impressora.md + checagem de espessura mínima por raycast
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl" --unit mm --build-volume "<X,Y,Z>" --check-thickness --min-thickness-mm 1.2

# Saída estruturada em JSON (útil para automação/pipeline)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl" --unit mm --check-thickness --json

# Diagnóstico rápido apenas (NÃO usar para aprovar peça de impressão)
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Caminho\Para\peca.stl" --skip-self-intersections
```

---

## Interpretação dos Códigos de Saída

| Código | Significado | Ação do Agente |
| --- | --- | --- |
| `0` | Malha válida (watertight, sem problemas críticos detectados, `0` autointerseções) | Reportar métricas (dimensões, volume em mL, alertas informativos) e liberar para fatiamento seguindo `docs/regras-resina.md`. |
| `1` | Malha carregada, mas **com problemas geométricos críticos** (inclui qualquer autointerseção) | **Alertar e bloquear recomendação direta de fatiamento.** Listar cada defeito encontrado e propor reparo via skill `prep-malha-blender`. |
| `2` | Erro de arquivo/entrada (não encontrado, extensão inválida ou falha ao ler STL) | Reportar o erro exato ao usuário e confirmar caminho/integridade do arquivo. |
| `3` | Dependência Python ausente (`trimesh` / `numpy`) | **Não simular resultado.** Informar claramente que a dependência não está instalada no interpretador usado e orientar executar `.\scripts\setup_env.ps1`. |

---

## Critérios Avaliados e Alertas Pré-Fatiamento

Ao apresentar o relatório ao usuário, destaque sempre:

1. **Integridade da malha (`watertight`)**: malha aberta pode gerar camadas falhas, vazamento de preenchimento no fatiador ou artefatos sólidos indesejados.
2. **Arestas non-manifold e arestas de borda**:
   - Arestas de borda (`1` face adjacente) indicam buracos abertos.
   - Arestas com `>2` faces indicam geometria non-manifold (paredes internas, T-junctions ou cascas coladas incorretamente).
3. **Normais / orientação de faces (`winding` e sinal do volume)**:
   - `winding` inconsistente ou volume negativo indica normais invertidas; corrigir antes de fatiar.
4. **Faces degeneradas, componentes desconexos e autointerseções**:
   - Múltiplos corpos desconexos podem indicar fragmentos perdidos ou partes separadas que exigem atenção na orientação/suportes.
   - **Autointerseções (`geometry.self_intersections.pairs`)** são pares de triângulos que se cruzam (faces que se atravessam). O script usa sweep-and-prune de AABBs + teste triângulo-triângulo (Möller–Trumbore + SAT coplanar) e lista exemplos com centroides e índices das faces. Qualquer valor `> 0` reprova a malha (saída `1`): corrija a geometria na origem (não apenas no fatiador) e revalide até `pairs = 0`.
   - Em malhas com triângulos muito longos, o sweep-and-prune evita o estouro de memória que a busca por esferas poderia causar.
5. **Dimensões em milímetros (`X × Y × Z`) e verificação de unidade**:
   - Se a maior dimensão for muito pequena (`< 2 mm`) ou muito grande (`> 1000 mm`), alerte imediatamente sobre provável erro de unidade no STL e peça confirmação ao usuário (`--unit cm`, `m` ou `in`).
   - Compare com o envelope útil lido em `hardware/impressora.md` (lembrando que inclinação e suportes aumentam o espaço ocupado).
6. **Volume em mililitros (`mL`)**:
   - Se a malha for watertight, o volume em `mL` serve como base determinística para estimar consumo de resina da peça (sem contar suportes/raft) e avaliar necessidade de ocar (ver `docs/regras-resina.md`).
   - Se a malha **não** for watertight, destaque que o volume reportado é apenas estimado e não confiável até o reparo.

---

## Saída Obrigatória em Tabela (Evidência por Critério)

Entregue o resultado sempre em tabela com números reais do script — **nunca aprove item por silêncio**. Se uma checagem não rodou (ex.: `--check-thickness` omitido ou `--build-volume` não passado), marque explicitamente como **`NAO VERIFICADO`**:

| Critério | Status | Evidência (saída real do script) |
| --- | --- | --- |
| Integridade (`watertight` / bordas / non-manifold) | `PASS` / `FALHA` | Ex.: `watertight=True, bordas=0, non_manifold=0` |
| Normais (`winding` e sinal de volume) | `PASS` / `FALHA` | Ex.: `winding_consistent=True, volume=+42.3 mL` |
| Autointerseções (`self_intersections.pairs`) | `PASS` / `FALHA` | Ex.: `pairs=0` (0 = OK; qualquer valor > 0 reprova) |
| Dimensões em mm e envelope (`hardware/impressora.md`) | `PASS` / `FALHA` / `NAO VERIFICADO` | Ex.: `64.2 × 48.0 × 90.0 mm` vs `218.88 × 122.88 × 260 mm` |
| Espessura mínima (`--check-thickness`) | `PASS` / `ALERTA` / `NAO VERIFICADO` | Ex.: `p5 = 1.65 mm (>= 1.2 mm)` |
| Corpos desconexos / volume estimado | `PASS` / `ALERTA` | Ex.: `1 corpo · 42.3 mL (sem suportes)` |

**Veredito explícito**: `APROVADO` (código `0`) · `APROVADO COM RESSALVAS` (código `0` com alertas) · `REPROVADO` (código `1`).

---

## Próximo Passo Recomendado

- **Se houver falhas críticas (`código 1`)**:
  - Para **zerar autointerseções** (`self_intersections.pairs > 0`) preservando volume, dimensões e topologia: execute `.\.venv\Scripts\python.exe scripts\reparar_autointersecoes.py "<entrada.stl>" "<saida_si0.stl>"` (self-union booleana via manifold3d, com `--verificar` para auditar pares antes/depois) e revalide com `validar_stl.py`.
  - Para reparo pesado rápido em Python puro (buracos, malha não-watertight, fragmentos soltos): execute `.\.venv\Scripts\python.exe scripts\reparar_stl.py "<entrada.stl>" "<saida_reparada.stl>"` e revalide com `validar_stl.py`.
  - Para ajustes de cena/escala ou reparo manual guiado: encaminhe para a skill `prep-malha-blender`.
- **Se aprovado (`código 0`)**: opcionalmente gere 2 previews visuais com `scripts\render_preview.py` (para avaliar orientação e suportes) e prossiga para fatiamento no CHITUBOX + `validar-fatiado`.
