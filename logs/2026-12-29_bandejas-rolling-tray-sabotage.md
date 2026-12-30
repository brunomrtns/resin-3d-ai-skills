# Registro de Modelagem e Validação - Bandejas (rolling tray) Sabotage com arte em relevo baixo

> Registro de **modelagem e validação geométrica** (peças ainda **não fatiadas/impressas**). Preenchido conforme padrão de `logs/TEMPLATE.md`.

---

## 1. Metadados Gerais

| Campo | Valor |
| --- | --- |
| **Data** | `2026-12-29` |
| **Impressora** | `Elegoo Saturn 3 Ultra 12K` |
| **Peça / Teste** | 4 versões da bandeja 184 × 110 × 17,5 mm (`rolling_tray_saturn3`), cada uma com uma arte diferente em **relevo baixo de 0,25 mm** no fundo plano interno (piso z = 2,4 mm) |
| **Arquivos gerados** | `Bandeja lisa\rolling_tray_sabotage.stl` (Sabotage.jpg)<br>`Bandeja lisa\rolling_tray_sabotage_detalhado.stl` (rap e compromisso detalhado.png)<br>`Bandeja lisa\rolling_tray_rap_compromisso.stl` (rap e compromisso.jpg)<br>`Bandeja lisa\rolling_tray_sabotage_escrita.stl` (sabotage escrita.png) |
| **Previews** | `Bandeja lisa\previews_bandejas\` (4 vistas ortográficas de topo + 8 vistas 3/4 em Cycles) |
| **Base utilizada** | `Bandeja lisa\rolling_tray_saturn3.stl` (SHA-256 `FA83E8FE4A89BF8E5532473A1019226751A1A88C3E824138BC03BC94AFB906EA`, **intocado**: 9.676 v / 19.348 f, 68.407 mL, watertight, SI = 0) |
| **Relevo aplicado** | **0,25 mm máximo** (5 camadas de 0,05 mm) a pedido do usuário ("o mais baixo possível, sem relevo não marca"); grayscale preservado (tons da foto viram alturas intermediárias) |
| **Menções removidas** | `Sabotage.jpg`: watermark **`marcosgilua_520fc`** no rodapé (lido por OCR, caixa apagada do relevo); `rap e compromisso detalhado.png`: **2 faixas finas de crédito no pé** (fonte estilizada ilegível ao OCR, removidas por segurança a pedido do usuário). `rap e compromisso.jpg` e `sabotage escrita.png`: **nenhuma menção detectada** (OCR completo + invertido + 2× + varredura de componentes) |
| **Resultado da validação STL** | **APROVADO nas 4 bandeiras** (`scripts/validar_stl.py`, saída `0`): watertight, 1 corpo, 0 arestas de borda, 0 non-manifold, 0 faces degeneradas, **0 autointerseções**, **0 faces < 1e-4 mm²** e `--check-thickness` **sem alerta** |
| **Resina utilizada** | `[VERIFICAR]` (não informada — peças ainda não impressas) |
| **Lote da resina** | `Não informado` |
| **Temperatura ambiente (°C)** | `Não informado` |
| **Película utilizada** | `[VERIFICAR]` |
| **Perfil de impressão** | `[VERIFICAR]` — peça impressa **direta na mesa** (base plana 184 × 110 no z = 0, sem suporte): usar o perfil de impressão direta na mesa (mesma família do `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`); NÃO usar o perfil com suporte/raft |
| **Resultado geral** | `Não impresso - modelagem/validação geométrica concluída em 2026-12-29` |

**Resumo em 1-2 linhas**:
- Heightmap (luminância via Blender) → mediana 3 px → polaridade (arte clara ou escura) → recorte com margem → placa heightfield (pitch 0,095-0,15 mm) com fundo enterrado 0,6 mm no piso → **união `manifold3d`** (mescla automaticamente o fundo coplanar ao piso) → `simplify(5e-4)`.
- Orientação de leitura confirmada objetivamente por **correlação da projeção do relevo contra a arte original** com controles espelhado/invertido (corr 0,37-0,61 vs 0,07-0,38 nos controles) — 4/4 corretas.

---

## 2. Evidências por Critério (`scripts/validar_stl.py`)

| Critério | Status | Evidência |
| --- | --- | --- |
| Watertight / estanque | OK | `Watertight (estanque): SIM` nas 4 |
| Componentes (corpos) | OK | `1` corpo nas 4 |
| Arestas de borda / non-manifold / faces degeneradas | OK | `0 / 0 / 0` nas 4 |
| Autointerseções entre triângulos | OK | **`0` pares** nas 4 |
| Winding / normais | OK | `Winding/Normais OK: SIM`, normais invertidas: `NÃO` |
| Volume válido / Número de Euler | OK | `SIM` / `0` nas 4 |
| Envelope na Saturn 3 Ultra (218,88 × 122,88 × 260 mm) | OK | Cabe com folga (184 × 110 × 17,5 mm) |
| Espessura local (`--check-thickness`, limiar 1,20 mm) | OK | Sem alerta nas 4 (piso 2,4 mm + relevo 0,25 mm; mediana 2,55-2,60 mm; única exceção de mínimo: 1 raio de 0,408 mm num traço fino da versão detalhada, Pct5 2,400 mm — sem alerta) |
| Slivers / micro-faces | OK | `0` faces `< 1e-4 mm²`, menor aresta `2,72e-2 mm` (herdada da malha base), `0` arestas `< 1e-3 mm` |
| Menções / watermarks fora da arte | OK | `marcosgilua_520fc` e 2 faixas de crédito apagadas; verificação no STL final: **0 faces elevadas** nas caixas apagadas (relevo 0,000 mm), arte principal preservada em volta |
| Fatiamento / impressão física | `NAO VERIFICADO` | Peças ainda não fatiadas nem impressas |

**Resultado por arquivo**:

| Arquivo | Arte (origem) | Área da arte (mm) | Pitch (mm) | Vértices / Faces | Volume (mm³) | Corr. orientação | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `rolling_tray_sabotage.stl` | `Sabotage.jpg` 640×480 (arte escura/fundo branco) | 94,7 × 74,0 | 0,12 | 105.746 / 211.488 | 68.710,9 | 0,371 (ctrl 0,209) | `A1E8EC3532EC31BBF2206EB68BB877388BAB707775529975754D3FC0305A11FC` |
| `rolling_tray_sabotage_detalhado.stl` | `rap e compromisso detalhado.png` 2480×3508 (arte escura/fundo branco) | 51,7 × 74,0 | 0,095 | 98.109 / 196.214 | 68.708,9 | 0,483 (ctrl 0,139) | `3B5BCE687EB7CFB747464EFA5DCA4915822E393DB35EA7DE373F7F5FB10AC921` |
| `rolling_tray_rap_compromisso.stl` | `rap e compromisso.jpg` 415×738 (arte clara/fundo preto) | 67,3 × 74,0 | 0,12 | 85.826 / 171.648 | 68.708,3 | 0,613 (ctrl 0,384) | `935E72BB413224F94B5888A6C53DE1AEA82EF0B6EBC91B38B534DD6EB55352CC` |
| `rolling_tray_sabotage_escrita.stl` | `sabotage escrita.png` 447×447 (wordmark claro/fundo preto) | 140,0 × 49,3 | 0,15 | 54.706 / 109.408 | 68.818,6 | 0,440 (ctrl 0,244) | `C7202035B9B81481D882D2B911881FBF84654B4EE0506DEA8CE486F3B6D2B1E5` |

---

## 3. Construção

| Etapa | Decisão / Resultado |
| --- | --- |
| Decodificação das imagens | `scripts\imagem_para_heightmap.py` (Blender headless) → luminância sRGB 0-1 + relatório JSON; sem Pillow no .venv |
| Limpeza mínima | Mediana 3 px (mata specks isolados de JPEG/scan sem tocar nos detalhes); polaridade: arte escura em fundo claro → `v = (0,90 - lum)/0,90`; arte clara em fundo escuro → `v = (lum - 0,12)/0,88`; tons de cinza da foto preservados (relevo proporcional) |
| Área útil do piso | Piso interno plano em z = 2,4 mm com scoop côncavo R = 8,5 mm junto às paredes; caixa segura da arte **140 × 74 mm** centrada (canto a ~7,6 mm do arco do scoop — uma caixa de 148 × 78 encostaria no fillete a < 1 mm) |
| Encaixe da arte | Proporção preservada, ajustada à caixa 140 × 74 (limitada pela altura nas artes retrato e pela largura no wordmark) |
| Placa de relevo | Grid regular (pitch 0,095-0,15 mm conforme resolução da imagem); topo em `z = 2,4 + 0,25·v`; fundo em `z = 1,8` (enterrado 0,6 mm no piso de 2,4 mm); paredes no perímetro; placa watertight validada antes da união |
| União | `manifold3d` (bandeja + placa): fundo coplanar ao piso é **mesclado automaticamente** (saída 199-234 mil faces já limpa) + `simplify(5e-4)`; **0 slivers** (vs. milhares no caso curvo das capas) |
| Detalhe fino da versão "detalhado" | Malha de 2480×3508 px sobre 51,7 × 74 mm (0,023 mm/px): pitch 0,095 mm preserva traços; 1 raio de 0,408 mm em traço fino não gera alerta (Pct5 2,400 mm) |
| Remoção de menções | `sab`: caixa np rows[0,32] × cols[214,414] zerada (watermark OCR `marcosgilua_520fc`); `rapdet`: caixas np rows[3299,3318] × cols[634,971] e rows[3334,3353] × cols[552,968] (2 faixas de crédito de 13 px no pé). Verificação no STL: 0 faces elevadas nas caixas; arte principal em volta intacta |
| Varredura de menções | OCR WinRT (pt-BR) sobre PNGs derivados do heightmap: normal + invertido + 2× (com `flipud` — OCR espera row 0 = topo) + varredura de componentes pequenos fora da arte principal + zoom 4-10× com binarização. Únicos achados: os descritos acima; `rap` e `word` limpos até com limiar v > 0,02 |
| Orientação | Confirmação objetiva por correlação da projeção max-z do relevo contra a máscara da arte com controles espelhado/invertido (4/4 corretas) — watertight/SI não detectam arte espelhada |
| Previews | 4 vistas ortográficas de topo (câmera +Z, up +Y) + 8 vistas 3/4 (`scripts\render_preview.py --res 720`) em `Bandeja lisa\previews_bandejas\` |

---

## 4. Próximos Passos (Fatiamento / Impressão)

- [ ] Conferir o perfil ativo no CHITUBOX: bandeja é peça **direta na mesa** (base 184 × 110 mm plana no z = 0, sem suportes) — usar perfil de impressão direta (família `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)`); área de base é grande, conferir adesão.
- [ ] Confirmar `intersect = 0` no CHITUBOX e validar o `.goo`/`.ctb` com `scripts/validar_fatiado.py` ( atenção a resin traps: a bandeja invertida na mesa já drena pela boca; sem necessidade de furos).
- [ ] Se o relevo de 0,25 mm marcar pouco na resina, subir para 0,30-0,35 mm regenerando (1 parâmetro); se marcar demais, 0,20 mm.
- [ ] Após imprimir, registrar resultado real com `scripts/ler_fatiado.py --gerar-log` (resina, lote, temperatura, película, exposição e resultado).
