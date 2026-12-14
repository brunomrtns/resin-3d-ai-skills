---
name: prep-malha-blender
description: Fluxo determinístico no Blender (Windows 11) para importar modelos 3D, verificar escala e dimensões, diagnosticar e corrigir malhas non-manifold, preparar peças ocas com furos de drenagem/respiro e verificar a malha antes da exportação para STL.
---

# Skill: Preparação de Malha no Blender (`prep-malha-blender`)

Esta skill orienta agentes e operadores a preparar modelos 3D no Blender antes do fatiamento para impressão em resina (MSLA), seguindo as regras de `AGENTS.md` e `docs/regras-resina.md`.

## Pré-requisitos e Dados Dinâmicos

Antes de iniciar, **não assuma condições variáveis**. Verifique ou solicite ao usuário:

1. **Caminho do arquivo de entrada** (`.stl`, `.obj`, `.fbx`, `.blend`, `.3mf`) e pasta de saída desejada.
2. **Unidade física esperada do arquivo** (lembre-se: `.stl` não armazena unidade física; confirme se o arquivo está em `mm`, `cm`, `m` ou `in`) e **dimensão-alvo** desejada (ex.: altura final em mm).
3. **Se a peça será maciça ou oca** e, se oca, a **espessura de parede desejada** e áreas aceitáveis para **furos de drenagem/respiro** (consulte `docs/regras-resina.md`).
4. **Limites do hardware atual**: consulte `hardware/impressora.md` (não fixe dimensões de máquina aqui) e `hardware/ambiente-local.md` para o caminho real do executável do Blender no Windows 11.

> **Segurança**: nunca sobrescreva o arquivo original. Exporte sempre um novo arquivo com sufixo descritivo (ex.: `<nome>_preparado.stl`) e preserve o original.

---

## Fluxo de Execução

### 1. Importar o Modelo e Configurar Cena em Milímetros

- Configure a cena do Blender para trabalhar em **milímetros** (`Unit System: Metric`, `Unit Scale: 0.001`, `Length: Millimeters`), ou aplique o fator de escala correspondente na importação.
- Em execução automatizada (*headless*) via PowerShell no Windows 11:
  ```powershell
  blender --background --python "<caminho_do_script_blender.py>" -- "<entrada>" "<saida>"
  ```
- Limpe objetos padrão da cena (cubo, luz, câmera) antes de importar o modelo.

### 2. Verificar Escala e Ajustar Dimensões

1. Inspecione `Dimensions (X, Y, Z)` e `Scale (X, Y, Z)` do objeto importado.
2. Confirme com o usuário se as dimensões lidas fazem sentido físico (detecte erros típicos de `10x`, `1000x` ou `25.4x` causados por unidades ausentes em `.stl`).
3. Redimensione proporcionalmente para a medida-alvo solicitada pelo usuário, conferindo se cabe com folga no envelope útil da impressora (`hardware/impressora.md`), considerando a futura inclinação e altura de suportes.
4. **Aplique obrigatoriamente todas as transformações** (`Ctrl + A` → `Apply Scale & Rotation`, ou `bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)`) antes de qualquer operação de reparo, oco ou exportação. Escalas não aplicadas distorcem `Solidify`, normais e booleanas.

### 3. Identificar Problemas de Geometria

Utilize ferramentas determinísticas (addon **3D-Print Toolbox** — `object_print3d_utils` — ou inspeção via `bmesh` em Python):

- **Arestas non-manifold** (arestas com 1 face = buraco aberto, ou >2 faces = geometria interna/T-junction).
- **Normais invertidas ou inconsistentes** (faces apontando para dentro).
- **Vértices duplicados / sobrepostos** e faces degeneradas (área zero).
- **Autointerseções** (*intersecting faces*) e componentes internos soltos que criam cavidades fechadas indesejadas.

### 4. Corrigir Malhas Non-Manifold

Execute na ordem abaixo, preservando ao máximo os detalhes da malha:

1. **Mesclar vértices duplicados**: `Edit Mode` → selecionar tudo → `Mesh > Clean Up > Merge by Distance` (tolerância conservadora, ex.: `0.001 mm` a `0.01 mm` conforme escala).
2. **Remover geometria solta/degenerada**: `Mesh > Clean Up > Delete Loose` e `Degenerate Dissolve`.
3. **Recalcular normais para fora**: `Shift + N` (`Recalculate Outside`) e validar visualmente com *Face Orientation* (todas as faces externas em azul).
4. **Fechar buracos simples**: selecionar arestas non-manifold (`Select > Select All by Trait > Non Manifold`) e fechar com `Fill` / `Grid Fill` quando apropriado.
5. **Casos complexos (múltiplas malhas sobrepostas / autointerseções graves)**:
   - Avalie união booleana limpa entre partes ou `Voxel Remesh` (apenas com aprovação do usuário e tamanho de voxel fino o suficiente para não degradar detalhes — consulte o usuário antes de aplicar remesh destrutivo).

### 5. Preparar Peças Ocas (somente se solicitado pelo usuário)

Consulte `docs/regras-resina.md` antes de definir espessura e furos:

1. Garanta que a malha externa já esteja fechada (*watertight*) e com escala aplicada.
2. Adicione o modificador **Solidify**:
   - `Offset: -1.0` (espessura para dentro, preservando dimensões externas).
   - `Thickness`: valor definido pelo usuário (referência típica em `docs/regras-resina.md`, nunca abaixo do limite estrutural seguro).
   - Ative `Even Thickness` para evitar afinamento em cantos agudos.
3. Inspecione em modo *Wireframe* ou *X-Ray* se a parede interna gerou autointerseções ou bolsões isolados (*resin traps*). Se houver regiões muito finas com colisões internas, ajuste a espessura ou mantenha a peça maciça (informando o usuário).
4. Aplique o modificador `Solidify`.

### 6. Criar Furos de Drenagem e Respiro (obrigatório em peças ocas)

1. Planeje pelo menos **dois furos por cavidade** (ou confirme estratégia com o usuário):
   - Um furo de **alívio/respiro** o mais próximo possível do início da cavidade na orientação prevista (evita *suction cup*).
   - Um furo de **drenagem** no lado oposto / região discreta (permite escoamento e lavagem interna com seringa).
2. Utilize cilindros cortadores com diâmetro adequado (referência prática `>= 3,0 mm` a `6,0 mm` conforme `docs/regras-resina.md`) atravessando completamente a parede externa e interna.
3. Aplique modificador **Boolean (`Difference`, Solver `Exact`)** na peça oca e remova os cilindros auxiliares após aplicar.
4. Reexecute limpeza topológica (verificar arestas non-manifold, faces degeneradas e normais geradas pela operação booleana).

### 7. Verificação Pré-Exportação e Validação Obrigatória

1. Confirme no Blender:
   - `Scale` igual a `(1.0, 1.0, 1.0)`.
   - Zero arestas non-manifold e normais consistentes para fora.
   - Sem objetos auxiliares selecionados na exportação.
2. Exporte em **STL binário** (`Selection Only: True`, `Apply Modifiers: True`, escala `1.0` em cena já configurada em mm).
3. **Obrigatório**: execute a skill `validar-stl` (`python scripts/validar_stl.py "<caminho_stl_exportado>" --unit mm`) para validação determinística independente fora do Blender antes de liberar o arquivo para fatiamento no CHITUBOX.
