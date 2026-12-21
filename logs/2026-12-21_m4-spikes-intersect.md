# 2026-12-21 — M4 Spikes chaveiro 100 mm 1x (Saturn 3 Ultra): correção do "intersect" do CHITUBOX

## Arquivo alvo

`C:\Users\Bruno\Desktop\STL CORIIGIDOS\STL GUN\Spikes M4 assault rifle\M4_Spikes_CHAVEIRO_100mm_1x_Saturn3Ultra.stl`

- Original: 136.800 vértices / 274.772 faces, 13,74 MB, watertight, 1 corpo, 4,534 mL, 58,672 × 13,040 × 88,667 mm, Euler −586.
- Sintoma: CHITUBOX acusava **`intersect` > 1000**, mas o `validar_stl.py` aprovava com **0 autointerseções** (triângulos não se cruzam).

## Diagnóstico (causa raiz)

O `intersect` do CHITUBOX não era cruzamento de triângulos, e sim **pares de faces quase coincidentes** (sobreposição coplanar / slivers) herdados da decimação:

- 2.574 pares de faces com centróides a < 0,05 mm e **sobreposição real** (auditoria Shapely).
- Estrutura típica: clusters de micro-vértices a **8–30 µm** entre si, com leques de triângulos longos (até 3 mm) quase coincidentes convergindo neles.
- Isso explica também o gênero topológico alto (Euler −586) e porque `manifold3d.simplify`, `pymeshfix` e edge-flip não resolviam: o `simplify` preservou o gênero e até criou novos pares; o `pymeshfix` devolveu a malha intocada; o edge-flip oscilava porque os micro-vértices continuavam lá.

## Tentativas rejeitadas

| Tentativa | Resultado | Motivo da rejeição |
| --- | --- | --- |
| Solda direta de vértices opostos (limiar 0,04 mm, gate 0,30 mm) | 2.342 fragmentos, watertight=False | rompeu conectividade |
| `manifold3d.Manifold.simplify` (0,02–0,08 mm) | volume preservado, Euler −582, 1–25 pares novos | não remove slivers, introduz SI |
| `pymeshfix` sozinho | malha inalterada | considerava a malha "sã" |
| Edge flip iterativo | SI oscilou 2.386 → 3.346 | micro-vértices permanecem |
| Solda cKDTree 0,03 mm sem dedup consciente de winding | 2 corpos, SI 14 | dedup removia faces de winding oposto |

## Correção aprovada

`C:\Users\Bruno\AppData\Local\Temp\opencode\fix_m4_final.py`:

1. **Solda de micro-clusters** via `cKDTree` + DSU em 0,04 mm (centróide de cada cluster, 2 passadas → 10.397 + 4 pares soldados).
2. **Dedup apenas de duplicatas com mesmo winding** (`(a,b,c)` idêntico), removendo faces degeneradas.
3. Mantém o maior componente e passa pelo `pymeshfix` para fechar micro-buracos.
4. **Micro-cirurgia final**: identifica sobreposições reais com Shapely e afasta em 6 µm (sub-pixel) os vértices não compartilhados do par remanescente (2 passadas de 4 vértices).

Resultado: **0 sobreposições reais** (vs 2.574), **0 autointerseções**, watertight, **1 corpo**, volume 4.532,6 mm³ (−0,03% vs 4.533,9 mm³), limites idênticos ([[-29,336, -6,52, 0], [29,336, 6,52, 88,667]]), 130.838 v / 262.780 f, Euler −552.

## Validação oficial (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight | OK | arestas de borda 0; non-manifold 0 |
| Autointerseções | OK | 0 pares |
| Faces degeneradas | OK | 0 |
| Normais | OK | nada invertido |
| Corpos | OK | 1 componente |
| Dimensões | OK | 58,672 × 13,040 × 88,667 mm (idêntico) |
| Volume | OK | 4,533 mL |
| Envelope Saturn 3 Ultra | OK | cabe atual e rotacionado |
| Espessura | ALERTA | pct5 0,237 mm / mín 0,099 mm (os "spikes"/gatilho — herdado do original) |
| Veredito | **APROVADO** | saída 0 |

## Desvio geométrico (original vs corrigido)

- Área da superfície: 9.814,73 → 9.813,06 mm² (**−0,017%**); volume: 4.533,937 → 4.532,554 mm³ (**−0,0305%**); limites idênticos.
- Deslocamento vértice-a-vértice (KDTree, 130.838 vértices do corrigido contra o original): mediana **0 µm**, p95 **0 µm**, p99 **14,9 µm**, máximo **96,5 µm**; apenas 8 vértices (0,006%) acima de 50 µm.
- Renders 4 vistas (frente/trás/perfil/inferior) do original e do corrigido visualmente idênticos.

## Entrega

- `M4_Spikes_CHAVEIRO_100mm_1x_Saturn3Ultra_SEM_INTERSECT.stl` (13,14 MB, 130.838 v / 262.780 f) salvo ao lado do original (original preservado).
- SHA-256: `41A9DB48217EEA0FAD73BF807F59A9A5AAA55DA1E9E0E72BF2923AE73B916E0A`

## Perfil CHITUBOX

Arquivo é peça **com suporte/raft** → usar **`Ceramic Grey - PECAS COM SUPORTE (Base 26s)`**.
Nunca usar o perfil `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` (exclusivo para chaveiros chapados a 0° sem suporte).
