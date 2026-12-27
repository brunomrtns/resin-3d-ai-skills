# Modelagem a Partir de Foto de Referência (Loop Visual)

Use esta referência quando o usuário anexar uma foto ou arte conceitual e pedir para modelar uma peça/prop imprimível em resina no Blender.

> **Atalho determinístico para logos/arte raster (fundo escuro, arte clara)**: se o pedido for "transformar a imagem/logo em 3D com relevo" (não modelagem manual livre), use o pipeline `scripts\imagem_para_heightmap.py` (Blender decodifica) + `scripts\heightmap_para_stl.py` (.venv gera emblema estanque em alto-relevo) e valide com `scripts\validar_stl.py --check-thickness` — ele preserva tons e detalhes da imagem em relevo físico sem booleanas. A modelagem manual abaixo continua sendo o caminho para props/peças com geometria própria.

---

## 1. Análise Prévia (antes de qualquer comando no Blender)

Escreva um resumo curto (5–8 linhas) contendo:
- **Dimensões alvo em mm** (`X × Y × Z`) — se não informadas, pergunte antes;
- **Silhueta e proporções** (relação largura/altura/profundidade e massas principais);
- **Tradução para geometria física**: o que na foto é cor/luz/textura plana será convertido em relevo físico (`>= 0,3 mm`), chanfro ou simplificado para impressão limpa;
- **Riscos de resina identificados cedo**: partes finas (`< 1,2 mm`), balanços longos ou cavidades fechadas.

---

## 2. Modelagem em 3 Níveis (do grosso ao fino)

Não adicione microdetalhes antes de acertar a silhueta:

1. **Nível 1 — Silhueta (*Blockout*)**: volumes principais, proporção geral e apoio plano ou encaixe definido em mm.
2. **Nível 2 — Planos e quebras estruturais**: chanfros (*Bevel* `0,3–1,0 mm`), recessos, frisos, nervuras e encaixes físicos (`>= 0,4 mm` de profundidade). Evite caixas "duras" de 90°.
3. **Nível 3 — Detalhes físicos**: parafusos, fendas, relevos secundários (`>= 0,3 mm`), sempre unidos de forma estanque à massa principal (nunca peças flutuando no ar).

---

## 3. Loop de Comparação Visual (máx. 3 rodadas)

Após cada nível importante:

1. Capture screenshot via Blender MCP (`get_viewport_screenshot`) ou rode `scripts/render_preview.py --views 4`.
2. Compare com a foto de referência e liste **no máximo 5 divergências objetivas**, priorizando:
   1. Silhueta / proporção errada;
   2. Peça "quadrada" demais (faltando chanfros e quebras de plano);
   3. Detalhes rasos demais que sumiriam na resina (`< 0,3 mm`);
   4. Partes finas frágeis (`< 1,2 mm`) ou peças desconexas.
3. Corrija e capture novamente (máximo 3 iterações; se ainda houver limitação geométrica, informe honestamente).

---

## 4. Fechamento e Veredito QA

Antes de encerrar:
- Una/aplique modificadores em `COL_Export`, exporte `.stl` binário e execute `scripts/validar_stl.py --check-thickness`.
- Entregue o veredito (**APROVADO / APROVADO COM RESSALVAS / REPROVADO**) listando eventuais ajustes pendentes antes do CHITUBOX.
