# Protocolo Blender MCP, Coleções e Modo Leve (PC Fraco)

Use esta referência sempre que for operar o Blender via **Blender MCP** (`localhost:9876`) ou precisar cair no fallback por script `bpy`.

Setup inicial no Windows 11: consulte `mcps/blender-mcp-setup.md`.

---

## 1. Protocolo com Blender MCP Conectado

1. **Inspecione antes de mexer**: chame `get_scene_info` (ou audite via `execute_blender_code`) para listar objetos, coleções, dimensões e unidade atual. Nunca presuma cena vazia.
2. **Salve antes de alterar**: avise/salve o `.blend` antes de rodar `execute_blender_code`.
3. **Configure cena em milímetros**:
   ```python
   import bpy
   sc = bpy.context.scene
   sc.unit_settings.system = "METRIC"
   sc.unit_settings.scale_length = 0.001
   sc.unit_settings.length_unit = "MILLIMETERS"
   ```
4. **Organize em 4 coleções fixas**:
   ```text
   Scene Root
   ├── COL_Original_Backup   # Cópia oculta e intocada do arquivo original
   ├── COL_Trabalho          # Malha ativa em edição
   ├── COL_Cutters           # Cortadores, pinos e booleanos (live)
   └── COL_Export            # Peças finais com modificadores aplicados
   ```
5. **Execute direto via MCP**: nunca narre cliques manuais de interface ("aperte Tab, clique em...") quando puder executar via MCP.
6. **Valide visualmente**: capture `get_viewport_screenshot` após cada etapa grande (silhueta, cortes, encaixes) antes de exportar STL.

---

## 2. Fallback sem Blender MCP

Se o Blender MCP não estiver conectado:
- Escreva um script Python (`bpy`) reproduzível e execute via `blender --background --python <script.py> -- ...` (preservando o arquivo original).
- Gere confirmação visual com `scripts/render_preview.py --views 4`.

---

## 3. Boas Práticas para Notebook Fraco (sem GPU dedicada)

- **Não abra a UI pesada à toa**: para reparo de buracos, escala ou conversão de formato, prefira `scripts/reparar_stl.py` (Python puro, roda em segundos) ou `scripts/prep_malha_blender.py` (`--background`).
- **Evite `Voxel Remesh` ultra-fino** (`< 0,08 mm`) em peças grandes — estoura RAM/CPU rapidamente. Se precisar de remesh, peça confirmação explícita do usuário e comece conservador (`0,10–0,15 mm`).
- **Preview rápido**: no `render_preview.py`, use `--res 512 --samples 16` em PCs modestos (ainda fica bem legível com denoiser).
- **Booleans em malhas muito densas (> 300k faces)**: oculte coleções inativas e aplique o corte parte por parte em vez de empilhar vários booleans simultâneos.
