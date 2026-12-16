---
name: prep-malha-blender
description: Fluxo determinístico no Blender (Windows 11) via scripts/prep_malha_blender.py para importar modelos 3D, corrigir unidade/escala, reparar malhas non-manifold de forma conservadora e exportar STL pronto para validação antes do fatiamento em resina.
---

# Skill: Preparação de Malha no Blender (`prep-malha-blender`)

Esta skill prepara e repara modelos 3D no Blender antes do fatiamento em resina (MSLA), priorizando execução **script-first** com `scripts/prep_malha_blender.py` e seguindo as regras de `AGENTS.md` e `docs/regras-resina.md`.

> **Auto-atualização**: antes de começar, rode `.\scripts\sync_repo.ps1`. Se descobrir melhoria reutilizável durante a sessão, siga `.agents/skills/evolucao-continua/SKILL.md`.

## Pré-requisitos e Dados Dinâmicos

Antes de iniciar, confirme com o usuário:

1. **Caminho do arquivo de entrada** (`.stl`, `.obj`, `.fbx`, `.ply`, `.glb`, `.gltf`, `.blend`) e caminho de saída (`<nome>_preparado.stl`).
2. **Unidade física assumida pelo arquivo** (`mm`, `cm`, `m` ou `in`) e, se aplicável, **altura-alvo em Z (mm)**.
3. **Limites do hardware atual**: consulte `hardware/impressora.md` (não fixe dimensões de máquina aqui) e `hardware/ambiente-local.md` (se existir) para o caminho do executável do Blender no Windows 11.

> **Segurança**: nunca sobrescreva o arquivo original. O script bloqueia saída igual à entrada; use sempre um sufixo descritivo (ex.: `peca_preparada.stl`).

---

## Etapa 1 — Execução Automatizada (Script-First)

Escolha a rota mais rápida conforme o caso:

### Opção A — Reparo pesado rápido em Python (sem abrir Blender — recomendado para STLs quebrados)
Se o STL falhou em `validar_stl.py` com buracos, arestas non-manifold ou fragmentos flutuantes:

```powershell
.\.venv\Scripts\python.exe scripts\reparar_stl.py "C:\Modelos\peca.stl" "C:\Modelos\peca_reparada.stl" --min-comp-faces 500
```
Usa `PyMeshFix` + `manifold3d` por componente (preservando sub-peças reais e descartando poeira/ruído) e devolve malha *watertight* em segundos.

### Opção B — Preparação no Blender Headless (`scripts/prep_malha_blender.py`)
Sempre que precisar importar `.blend`/`.fbx` ou fazer limpeza conservadora no Blender:

```powershell
# Inspecionar, padronizar escala/unidades, reparar topologia conservadora e exportar STL binário
blender --background --python scripts\prep_malha_blender.py -- "C:\Modelos\peca.stl" "C:\Modelos\peca_preparada.stl" --unit mm --repair

# Redimensionando proporcionalmente para altura Z alvo (ex.: 85 mm) com saída JSON
blender --background --python scripts\prep_malha_blender.py -- "C:\Modelos\peca.obj" "C:\Modelos\peca_preparada.stl" --unit cm --target-height-mm 85 --repair --json
```

### Preview Visual em 2 ou 4 Ângulos (ótimo para o agente "ver" a peça e *overhangs*)
Antes de sugerir orientação ou posição de suportes, gere 2 PNGs padronizados (3/4 frontal e traseiro) ou 4 PNGs (`--views 4`, incluindo perfil lateral e vista inferior de *overhangs*) via Blender Cycles CPU:

```powershell
blender --background --python scripts\render_preview.py -- "C:\Modelos\peca_preparada.stl" --out-dir "C:\Temp\previews" --views 4 --json
```

> **Precisa editar a peça** (cortar com pinos/encaixes, criar base, engrossar partes finas ou fazer kitbash)? Use a skill `modelar-e-editar-blender`.

O script executa automaticamente:
- Limpeza da cena padrão e configuração de unidades métricas em milímetros (`Unit Scale: 0.001`).
- Importação do modelo, conversão da unidade informada e `Apply Rotation & Scale`.
- Reparo topológico conservador (com `--repair`): `remove_doubles` (`0.001 mm`), remoção de vértices/arestas soltas, `dissolve_degenerate`, fechamento de buracos simples (`holes_fill`) e `recalc_face_normals`.
- Relatório antes/depois de arestas de borda, arestas non-manifold e dimensões finais em mm.

### Interpretação dos códigos de saída
- `0`: exportado sem arestas de borda ou non-manifold detectadas → seguir direto para a Etapa 3 (`validar-stl`).
- `1`: exportado, mas **ainda restam arestas de borda ou non-manifold** → prosseguir para a Etapa 2 (reparo manual assistido).
- `2`: erro de arquivo/extensão/argumentos.
- `3`: script chamado fora do Blender (use `blender --background --python ...`).

---

## Etapa 2 — Reparo Manual (somente se o script retornar código `1`)

Se o reparo conservador não fechar todos os problemas (ex.: autointerseções graves, múltiplas cascas coladas ou buracos complexos):

1. Abra o arquivo exportado no Blender com o addon **3D-Print Toolbox** (`object_print3d_utils`).
2. Verifique *Face Orientation* (todas as faces externas em azul).
3. Para buracos complexos: `Edit Mode` → `Select > Select All by Trait > Non Manifold` → `Grid Fill` / fechamento manual.
4. Para múltiplas malhas sobrepostas / autointerseções graves: avalie união booleana limpa ou `Voxel Remesh` (**somente com confirmação explícita do usuário**, pois remesh é destrutivo e pode suavizar microdetalhes).

---

## Recomendação Prática sobre Peças Ocas e Furos de Drenagem

> **Prefira ocar e furar direto no CHITUBOX (ou fatiador de resina) para miniaturas e peças orgânicas.**

- O modificador `Solidify` do Blender frequentemente gera **autointerseções na parede interna** em malhas orgânicas (dobras, cabelos, armaduras, cantos agudos), criando defeitos difíceis de consertar.
- O recurso nativo de **Hollow + Dig Hole** do CHITUBOX trabalha por distância de superfície (estilo SDF/voxel interno) e evita a maioria dessas colisões, além de permitir posicionar os furos já na orientação final de impressão (seguindo `docs/regras-resina.md`).
- Use `Solidify` (`Offset: -1.0`, `Even Thickness`) + `Boolean Difference (Exact)` no Blender **apenas** em peças geométricas/mecânicas simples ou quando o usuário pedir explicitamente para ocar antes do fatiador — e sempre confira o resultado em *Wireframe/X-Ray* e valide no `validar_stl.py`.

---

## Etapa 3 — Validação Independente Obrigatória

Após exportar o STL, execute obrigatoriamente a skill `validar-stl`:

```powershell
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Modelos\peca_preparada.stl" --unit mm --build-volume 218.88,122.88,260
```

Só libere para fatiamento após aprovação (`código 0`) ou ciência explícita dos alertas.
