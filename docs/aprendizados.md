# Aprendizados de Campo (1 Linha por Regra)

Registro vivo de regras aprendidas com uso real, erros resolvidos e correções ditadas pelo usuário para **não repetir o mesmo erro duas vezes**.

> **Regras de escrita (inspiradas no padrão `/aprender`)**:
> 1. **1 frase objetiva no imperativo** (começando com `NAO` ou verbo direto) + o motivo curto.
> 2. **Menor alcance**: registre exatamente para o escopo comprovado (ex.: *"na resina X abaixo de 20 °C"*), sem generalizar para *"toda resina"*.
> 3. **Sem duplicar — checar reincidência**: antes de adicionar uma linha nova, confira se já existe regra parecida aqui. Se já existia e o erro aconteceu de novo, marque `[REINCIDENCIA]` e reforce a regra diretamente na skill correspondente.
> 4. **Zero dado sensível**: nunca registrar caminhos pessoais (`C:\Users\<nome>`), IPs privados ou credenciais.

---

## Malha e Blender

- Valide autointerseções (`scripts/validar_stl.py`, `pairs = 0`) além de `watertight`: uma malha fechada pode ter faces que se cruzam e o fatiador acusa interseções.
- Na capa BIC Flamengo, não use o boolean EXACT do Blender para unir a placa de relevo heightfield ao corpo curvo: ele deixou 152 autointerseções e 7 faces degeneradas; gere a placa fechada e una com `manifold3d` (`simplify` <= 1e-4 mm) e revalide até `pairs = 0`.
- Confirme o lado da arte pela malha original antes de gerar o relevo: no `Scream_Bic_Sleeve_2.stl` o rosto está na face `-Y` (frente); a arte da capa deve ir na `-Y`, sem espelho em X, para aparecer legível no preview `frente`.
- Não considere uma capa entregue antes de `scripts/validar_stl.py` saída `0`, previews renderizados da malha final e commit/push para `origin/main`.
- Ao conformar relevo vetorial em superfície curva, subdivida a malha plana antes do raycast (aresta <= 0,30 mm) e só então mapeie `y = base(x,z) + offset`: sem subdivisão as faces longas atravessam o corpo e geram autointerseções.
- Depois de conformar relevo no corpo curvo, rode `manifold3d` + `simplify(1e-3 mm)` e revalide: foi o que zerou os 2–3 pares residuais sem alterar o volume.
- Ao conferir leitura de texto gravado, renderize uma vista ortográfica reta do lado da arte além do preview 3/4: o ângulo do preview padrão distorce letras e número e parece espelhado.
- Não use interpolação bilinear no heightfield de arte multi-nível (escudo com 3 profundidades): as rampas entre níveis imprimem como gravação "apagada"; use amostragem NEAREST com a imagem em resolução fina (texel <= 0,02 mm).
- Antes de aceitar um corpo base "liso" de terceiros, meça a seção transversal (contagem de lados/aresta p90): o corpo LISO da capa BIC era um polígono de ~31 lados (arestas até 7,2 mm) e parecia "toda quadrada"; refine com `subdivide_to_size` + Taubin mascarado (congela cavidade e arestas vivas) e revalide.
- Ao suavizar malha de peça funcional, congele por máscara a cavidade interna e as regiões de encaixe: na capa BIC a cavidade medida por seções (25,73 × 14,50 mm) ficou idêntica antes/depois, provando que o encaixe não mudou.
- Quando a união conformal de texto em superfície curva deixar 1–10 pares de autointerseção residual, aplique `manifold3d` `simplify` com tolerância <= 5 µm (10× menor que a camada de 0,05 mm): zera os pares com variação de volume < 0,01% e mantém as arestas dos relevos intactas.
- Para relevo de texto na face oposta da peça, prefira a mesma placa heightfield da frente (grade <= 0,05 mm + raster via BVH) a sólidos conformados: nas capas GoT o heightfield deu SI=0 em 8/8 placas, enquanto o sólido conformado explodiu para 175 mil pares numa casa (defeito do flat amplificado pela conformação).
- Para baixar imagens de referência de sites atrás de Cloudflare (awoiaf.westeros.org), use `curl.exe` com User-Agent de navegador: o `Invoke-WebRequest` do PowerShell é bloqueado com desafio JS.
- Quando o CHITUBOX acusar `intersect` > 1000 numa malha que passa no `validar_stl.py` com 0 autointerseções, procure slivers (pares de faces quase coincidentes/sobreposição coplanar) por teste de sobreposição real com Shapely: no M4 Spikes eram 2.574 pares de micro-vértices a 8–30 µm; `manifold3d.simplify`, `pymeshfix` e edge-flip não resolvem isso.
- Para zerar slivers com sobreposição coplanar, use solda por `cKDTree` + DSU de micro-clusters (40 µm, centroide) com dedup apenas de faces de mesmo winding, mantendo o maior componente e fechando micro-buracos com `pymeshfix`; se restar 1 bowtie (faces que só compartilham 1 vértice), afaste em 6 µm os vértices não compartilhados (sub-pixel) até a auditoria Shapely dar 0 sobreposições — no M4 deu volume −0,03%, limites idênticos e `validar_stl.py` saída 0.
- Em relevo multi-nível sobre base plana, gere cada altura como `CrossSection` extrudado e deixe folga >= 0,10 mm entre classes de altura que se tocam: sólidos encostados só por parede vertical geram autointerseções na união mesmo com malha watertight (no selo Copi Center deu 14 pares; `buffer(-0,10 mm)` nas sombras zerou).
- Zere autointerseções de malha watertight com `scripts\reparar_autointersecoes.py` (self-union booleana `manifold3d.batch_boolean` com 2 réplicas de cada casca): no M4 Spikes chaveiro 100 mm derrubou 4 pares reais + ~1,05 mi de faces de membranas internas duplicadas mantendo volume (3162,5 mm³), dimensões e Euler (-134) idênticos e `validar_stl.py` saída `0`.
- Não use self-union com solver EXACT do Blender em malha de milhões de faces com cópia idêntica de si mesma: no M4 Spikes ele tentou alocar 58 GB e crashou; o caminho determinístico é o CSG do manifold3d (`batch_boolean`), que processa a mesma malha em segundos.
- Em script bpy headless, nunca confie no `extrude` nominal de objeto FONT para a profundidade final do relevo: converta para MESH, meça o span Z real do bounding box e force `scale.z = profundidade_alvo / span` antes de posicionar (no chaveiro CITRUS o span saiu 2× o `extrude` e o texto flutuou 2,8 mm acima da placa).
- Polígonos 2D com ponta de largura zero (folhas, gotas) geram vértices duplicados e a casca exportada vem non-manifold (manifold3d rejeita com `Not manifold`): clampe a meia-largura em >= 0,12 mm para ter ponta válida e ainda imprimível em relevo.
- Para transformar logo raster (fundo preto / arte clara) em chaveiro, use o pipeline determinístico: pixels via `bpy.data.images` (Blender decodifica JPEG/PNG e dispensa Pillow) + mediana 5 px + limiar Otsu + marching squares com interpolação linear + `trimesh.path.polygons.edges_to_polygons` + prismas via `manifold3d.CrossSection([...]).extrude()`: contornos vetoriais sub-pixel sem escada de pixel (validado nos 3 logos CITRUS, `validar_stl.py` código 0).
- O `manifold3d.CrossSection` desta versão não aceita `FillRule` e a regra de preenchimento padrão exige anéis orientados: sem `shapely.geometry.polygon.orient(p, 1.0)` (exterior CCW, furos CW) o `extrude()` devolve prismas vazios (0 faces) sem levantar erro — sempre confira `num_tri() > 0` após extrudar.
- Para chaveiro die-cut (placa na silhueta do logo): construa a placa como união dos EXTERIORES da arte com `buffer` adaptativo (2,5 -> 5,0 mm até conectar tudo; ponte via `LineString(p1,p2).buffer(pad)` se sobrar desconexo), olhal = disco Ø12 + pescoço 5 mm fundido no topo (sobreposição 2,5 mm), chanfros no Blender e furo Ø5 subtraído no CSG final — nos 3 logos CITRUS saiu 1 corpo só, `validar_stl.py` código 0.
- O bevel do bmesh em contorno complexo deixa fragmentos flutuantes de 1 face: antes de alimentar o manifold3d, descarte cascas com < 4 faces ou não-watertight (ele rejeita com `Not manifold` mesmo a placa principal estando íntegra).
- `bpy.data.images` enumera pixels de BAIXO para CIMA (convenção OpenGL): sem `np.flipud(gray)` após ler `img.pixels`, o logo raster sai invertido verticalmente no STL — e a validação geométrica não detecta (watertight/autointerseção não enxergam orientação de arte); nos CITRUS passou 2 rodadas até o usuário notar o texto espelhado. Sempre flipud antes do mapeamento Y.
- Regra ditada pelo usuário para chaveiro die-cut: silhueta retangular (proporção >= ~1,75) -> argola na PONTA (extremidade esquerda); mais quadrado/redondo -> argola na parte SUPERIOR — ancorar no topo/ponta da silhueta com centro no eixo do centróide.
- Quando o logo raster tem detalhe fino ilegível em chaveiro (fumaça/textura aparece como 20-66 furos internos nos polígonos), reconstrua a essência em vez de filtrar ruído: texto procedural em fonte bold (grafia garantida) + elemento assinatura geométrico (ex.: C-gomo = anel ~290 graus + 4 setores radiais com vãos >= 0,8 mm) + emblema extraído da imagem (maior blob "limpo": furos <= 6, w/h <= 2, area >= 60 mm², furos < 1,5 mm² preenchidos) — espessura p5 sobe de ~0,6 mm para > 1,8 mm e o logo fica legível.
- Para obter glifos 2D de texto do Blender em shapely: crie o FONT com extrude, converta para MESH, exporte o prisma STL e faça `unary_union` dos triângulos projetados em XY (faces laterais viram triângulos degenerados de área zero e somem sozinhos) — devolve MultiPolygon pronto para layout/silhueta.
- Antes de modelar relevo a partir de imagem raster, meça os traços/folgas na escala final (`distance_transform_edt`): no logo Copi Center as linhas do ícone tinham 0,17 mm (dilatadas para >= 0,4 mm) e as folgas entre lâminas no selo Ø70 mm tinham 0,2–0,3 mm (reduzido o relevo só do ícone para 0,55 mm); para contornos, use marching squares → Shapely → `manifold3d.CrossSection.extrude`, que deu `validar_stl.py` saída 0 nos dois chaveiros.
- Em chaveiro a partir de logo, recorte a base na silhueta do logo (união dos polígonos + `buffer` de ~2,5 mm, preenchendo vazios internos) em vez de placa retangular, e deixe folga >= 1 mm da arte até a borda ou aro em relevo (no Copi Center a arte original tocava a borda do disco de 35 mm; reduzir a 84% + aro resolveu).
- Para nome/wordmark legível em chaveiro ou placa, gere o texto em vetor (curva `FONT` do Blender → malha → contornos → Shapely → `manifold3d`) em vez de rasterizar o logo: no horizontal Copi Center o wordmark rasterizado saiu "blobby" e a troca por Arial Bold Italic condensada 0,86 (buffer +0,12–0,16 mm por lado) deu letras limpas com `SI = 0`.
- Ao preencher vazios internos de uma silhueta (`Polygon(exterior)`), descarte qualquer furo que não seja o da argola depois da união: no Copi Center o `unary_union` reintroduziu um micro-vazio de 0,58 mm² perto do "C" (Euler −2); filtrar pelo furo mais próximo da orelha deixou 1 furo (Euler 0).

## Fatiamento, Suportes e UVtools

- *(Sem registros de campo ainda — adicione aqui ao resolver problemas reais no CHITUBOX/UVtools.)*

## Resinas, Calibração e Impressão (Saturn 3 Ultra)

- *(Sem registros de campo ainda — adicione aqui ao validar ajustes reais de exposição/película/temperatura.)*

## Lavagem, Cura e Pós-Processamento (Mercury Plus V3.0)

- *(Sem registros de campo ainda — adicione aqui aprendizados reais de lavagem, remoção de suportes e pós-cura.)*
