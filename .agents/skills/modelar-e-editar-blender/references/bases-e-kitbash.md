# Bases de Miniatura, Kitbashing e Reforço de Partes Finas

Use esta referência para criar bases sob medida, juntar múltiplos modelos (kitbash) ou engrossar regiões reprovadas no `--check-thickness`.

---

## 1. Bases Customizadas para Miniaturas

### Medidas comuns (confirme sempre com o usuário)
- **RPG / tabletop**: `25 mm` (médio), `32 mm` (herói/armadura), `40 mm` / `50 mm` (grande), `75 mm` / `100 mm` (chefe/busto).
- **Altura padrão da base**: `3,0 mm` a `4,5 mm` (maciça para bases até ~50 mm; bases grandes e altas podem ser ocadas no CHITUBOX com furos no fundo).

### Boas práticas geométricas
- **Borda chanfrada**: incline a lateral (~75°–80°) ou aplique `Bevel` de `0,5–1,0 mm` na quina superior — reduz lascas após a cura UV e facilita segurar a peça.
- **Relevo físico real**: pedras, tábuas, rachaduras ou nomes em relevo/baixo-relevo precisam de profundidade/altura `>= 0,4 mm` (e traço mínimo `>= 0,6 mm` para texto legível após primer/pintura).
- **Fundo plano em `Z = 0`**: facilita posicionamento no fatiador e, se o usuário quiser imã na base, permite abrir recesso cilíndrico no fundo com folga de `+0,25 mm` no diâmetro e `+0,3 mm` na profundidade (ex.: ímã `5×2 mm` → cavidade `5,25×2,3 mm`).

---

## 2. Kitbashing (Unir 2 ou mais STLs/OBJs/GLBs)

1. Importe todas as peças em `COL_Trabalho`, normalize unidades para **mm** e faça `Apply Rotation & Scale`.
2. **Sobreposição real obrigatória**: encaixe as peças com penetração mínima de `0,5 mm` entre as malhas. Nunca deixe faces apenas "encostando" (coplanares), pois gera erros `non-manifold` no fatiador.
3. Antes da união, verifique *Face Orientation* (todas as normais apontando para fora).
4. Una usando `Boolean Union (solver='EXACT')`. Se a peça for orgânica e a emenda precisar ficar suave, consulte o usuário antes de aplicar `Voxel Remesh` (destrutivo).

---

## 3. Reforço de Partes Finas (`< 1,2 mm`)

Quando `scripts/validar_stl.py --check-thickness` acusar regiões frágeis (lâminas, lanças, dedos, capas, antenas):

- **Peças mecânicas / lâminas planas**: adicione espessura via edição direta (*Extrude* / escala local em eixo perpendicular) ou *Solidify* aplicado apenas à sub-peça separada.
- **Detalhes orgânicos / pontas**: use `Sculpt Mode` → pincel `Inflate` suave (ou `Displace` com `Vertex Group` restrito à região fina) até atingir `>= 1,2 mm` (`>= 1,5 mm` em peças que recebem suportes).
- **Sempre revalide** com `validar_stl.py --check-thickness` para confirmar que o percentil 5% subiu acima do limite seguro.
