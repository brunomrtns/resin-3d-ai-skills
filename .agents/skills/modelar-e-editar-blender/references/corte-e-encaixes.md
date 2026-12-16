# Corte de Peças Grandes e Encaixes com Pinos (*Keying*)

Use esta referência quando o modelo exceder o volume útil da impressora (`hardware/impressora.md`) ou precisar ser dividido em partes para facilitar suportes, oco/drenagem ou pintura.

---

## 1. Onde Posicionar o Corte

- Prefira **linhas naturais da peça** para esconder a emenda: cintura, pescoço, ombros/braços, linha de cinto, junção da capa, punho de arma ou encaixe na base.
- Evite cortar no meio de rostos, áreas lisas muito visíveis ou paredes finas (`< 4 mm` de seção).

---

## 2. Dimensões e Folgas Físicas para Resina MSLA

Resina curada sofre leve expansão de exposição (*light bleed*) e contração na pós-cura. **Nunca faça pino e furo do mesmo tamanho exato**, senão a peça não encaixa sem lixar.

| Parâmetro | Valor recomendado | Observação |
| --- | --- | --- |
| **Folga lateral (por lado)** | `0,20 mm` a `0,30 mm` (`0,25 mm` padrão) | Furo (fêmea) maior que o pino (macho) em cada parede |
| **Folga no fundo do furo** | `+0,40 mm` a `+0,60 mm` | Espaço para cola CA/resina + evitar que o pino encoste antes das faces fecharem |
| **Diâmetro/largura do pino** | `>= 4,0 mm` (ideal `5–8 mm`) | Pinos finos quebram facilmente na montagem |
| **Comprimento do pino** | `3,0 mm` a `6,0 mm` | Suficiente para alinhar sem exigir parede grossa demais |
| **Formato do pino** | Hexagonal, retangular ou D-shape (chanfrado) | **Evita giro** da peça (se usar cilindro, use 2 pinos ou 1 chanfro plano) |
| **Chanfro na ponta do pino** | `0,5 mm` a `1,0 mm` | Facilita encaixe sem lascar a borda do furo |

---

## 3. Fluxo Não-Destrutivo no Blender

1. Duplique o modelo original para `COL_Original_Backup` e mantenha oculto.
2. Em `COL_Trabalho`, faça `Apply Rotation & Scale` no modelo.
3. Crie os volumes cortadores e os pinos/cavidades na coleção `COL_Cutters`:
   - `Cutter_Plano` (caixa grande cobrindo um dos lados do corte);
   - `Key_Macho` (pino com chanfro na ponta);
   - `Key_Femea` (cópia do pino expandida com folga de `+0,25 mm` nas laterais e `+0,50 mm` no comprimento).
4. Gere as duas metades com `Boolean` (`solver = 'EXACT'`):
   - **Parte A**: `Difference` com `Cutter_Plano` + `Union` com `Key_Macho`;
   - **Parte B**: `Intersect` com `Cutter_Plano` + `Difference` com `Key_Femea`.
5. Mantenha os modificadores *live* até aprovar visualmente via screenshot (`get_viewport_screenshot`).
6. Mova cópias aplicadas para `COL_Export` e exporte **um `.stl` por parte** (`peca_parte1_torso.stl`, `peca_parte2_pernas.stl`).

---

## 4. Validação Obrigatória Pós-Corte

Booleans em malhas orgânicas ocasionalmente deixam vértices duplicados ou pequenas arestas abertas. Para **cada parte** exportada:

```powershell
.\.venv\Scripts\python.exe scripts\validar_stl.py "C:\Modelos\peca_parte1.stl" --unit mm --build-volume "<X,Y,Z>" --check-thickness
```

Se retornar código `1`, rode `scripts\reparar_stl.py` naquela parte e revalide antes de ir ao CHITUBOX.
