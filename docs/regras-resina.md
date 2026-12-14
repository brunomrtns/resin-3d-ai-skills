# Regras Técnicas de Projeto e Preparação para Impressão 3D em Resina (MSLA)

Este documento reúne princípios físicos e boas práticas determinísticas para orientar, ocar, drenar e preparar peças antes do fatiamento em impressoras MSLA. Não substitui a validação geométrica (`scripts/validar_stl.py`) nem a calibração da resina em uso (`docs/calibracao-resina.md`).

---

## 1. Orientação de Peças

A orientação define a área de contato de cada camada com a película do tanque, a força de descolamento (peel force), a necessidade de suportes e o acabamento superficial.

### Princípios objetivos

- **Evitar grandes superfícies paralelas à plataforma/LCD**: áreas planas extensas em uma única camada geram força de descolamento elevada, causando delaminação, empenamento ou arrancamento de suportes.
- **Inclinar peças e superfícies planas**: inclinações típicas entre `30°` e `45°` reduzem drasticamente a seção transversal por camada e permitem que a resina escoe continuamente.
- **Superfícies críticas e detalhe estético**: posicione faces de apresentação voltadas para cima (longe da mesa) sempre que possível, concentrando marcas de suportes em faces ocultas, inferiores ou de encaixe fácil de lixar.
- **Considerar resolução XY e espessura de camada**: para faces planas que exigem menor efeito de degrau (*layer stepping*), o ângulo ótimo teórico segue $\theta = \arctan(\text{altura da camada} / \text{passo de pixel XY})$, ajustado na prática para também evitar áreas excessivas por camada. Na Saturn 3 Ultra, lembre-se de que os pixels são retangulares (`19 × 24 µm`).
- **Centro de massa e alavanca**: evitar balanços longos mal ancorados; ancore as primeiras "ilhas" (pontos mais baixos no eixo Z) com suportes mais robustos, pois sustentam a tração inicial de toda a peça.
- **Respeitar o envelope útil**: confira sempre as dimensões finais da peça já orientada e com suportes frente ao volume útil em `hardware/impressora.md`.

---

## 2. Suction Cups (Efeito Ventosa) e Pressão Interna

### O que é

Um *suction cup* ocorre quando uma cavidade fechada (ou parcialmente fechada) desce em direção à película do tanque, aprisionando ar/resina como um desentupidor. Ao subir (lift), cria-se pressão negativa (vácuo); ao descer (retract), cria-se pressão hidráulica positiva.

### Consequências físicas

- Força de descolamento extrema → rompimento de suportes ou descolamento da plataforma.
- Pressão hidráulica ao comprimir a resina contra a parede recém-curada → linhas horizontais, deformação de paredes finas, fissuras ou efeito *blooming* (camadas curando enquanto a resina ainda escoa sob pressão).
- Desgaste prematuro ou perfuração da película (ACF/PFA/FEP).

### Como eliminar

- **Aliviar toda cavidade fechada** antes que ela se forme no eixo Z: o primeiro furo de respiro/alívio deve abrir **o mais próximo possível da mesa de impressão** (início da cavidade na orientação de fatiamento).
- Reorientar a peça para que cavidades naturais (copos, capacetes, bases côncavas) fiquem abertas para cima (em direção ao fundo do tanque? Não: a peça imprime de cabeça para baixo; a abertura voltada para a mesa evita criar copo voltado contra a película! Em resumo: **a abertura da cavidade deve permitir a entrada de ar antes de fechar um perímetro contínuo contra a película**).
- Inspecionar o arquivo fatiado camada por camada (no fatiador ou em ferramentas como UVtools) para detectar cavidades fechadas residuais.

---

## 3. Peças Ocas

### Quando ocar

- Peças volumosas ou maciças onde a seção transversal gera alta força de descolamento, excesso de peso nos suportes, alto consumo de resina ou contração diferencial durante a cura.
- **Quando NÃO ocar**: peças pequenas/finas (ex.: miniaturas delicadas ou paredes finas), peças estruturais que exijam rigidez mecânica máxima ou geometrias onde não seja possível drenar, lavar e secar completamente o interior.

### Cuidados obrigatórios ao ocar

- Toda peça oca **exige** furos de drenagem e alívio de pressão (nunca imprima uma cavidade selada sem respiro/drenagem).
- Evitar bolsões isolados (*resin traps*): geometrias ramificadas (braços, pernas, torres, orelhas) podem gerar cavidades internas desconectadas da cavidade principal. Cada cavidade isolada precisa de comunicação interna ou de seu próprio furo de drenagem/respiro, ou deve permanecer maciça.

---

## 4. Espessura de Paredes

A espessura ideal depende do tamanho da peça, do tipo de resina (rígida, ABS-like, flexível/tenaz) e da função mecânica. Como referência prática inicial:

- **Peças pequenas a médias (decorativas/estatuetas)**: `1,5 mm` a `2,5 mm`.
- **Peças grandes ou com peso elevado**: `2,5 mm` a `3,5 mm` (ou mais em regiões de encaixe/fixação).
- **Abaixo de `1,2 mm`**: alto risco de deformação durante o descolamento, perfuração durante o lixamento ou rachadura na pós-cura.
- **Paredes muito irregulares**: transições abruptas de espessura aumentam tensões internas por contração desigual durante a cura UV.

---

## 5. Furos de Drenagem e Respiro

### Regras de dimensionamento e posicionamento

- **Mínimo de dois furos por cavidade** (sempre que a geometria permitir):
  1. **Furo de respiro/alívio (próximo à plataforma na orientação de impressão)**: elimina o efeito ventosa logo nas primeiras camadas da cavidade.
  2. **Furo de drenagem (próximo ao ponto oposto/mais baixo ao escorrer após a impressão)**: permite escoamento livre da resina líquida e circulação de solvente durante a lavagem.
- **Diâmetro recomendado**:
  - Mínimo prático: `2,5 mm` a `3,0 mm` (furos menores que `2 mm` tendem a obstruir por tensão superficial de resinas viscosas).
  - Preferível em peças médias/grandes: `4,0 mm` a `6,0 mm` (ou múltiplos furos distribuídos em áreas discretas/ocultas, como base ou encaixes).
- **Não obstruir os furos**: confira se suportes ou a própria base/raft não estão bloqueando o furo de respiro durante a impressão.
- **Reaproveitamento do "tampão" (plug)**: se optar por gerar plugues no fatiador para fechar furos posteriormente, aplique folga adequada e **só cole após lavagem completa, secagem total e cura interna**.

---

## 6. Evacuação de Resina Não Curada e Lavagem Interna

Resina líquida presa no interior de uma peça oca é a principal causa de **rachaduras e vazamentos semanas ou meses após a impressão**, devido à diferença de contração e liberação de gases internos.

### Procedimento obrigatório para peças ocas

1. **Escorrimento inicial**: deixe a peça escorrer sobre o tanque antes de remover/lavar.
2. **Lavagem em fluxo interno**: além da lavagem na estação (ex.: Mercury Plus V3.0), utilize seringa plástica (sem agulha afiada) para injetar solvente (IPA ou água, conforme especificação da resina) através de um furo até sair limpo pelo outro. Repita até não haver resíduo viscoso.
3. **Secagem completa interna e externa**: aguarde secagem total antes da pós-cura UV (ar comprimido suave/seco ajuda a remover solvente preso; nunca cure peça úmida com solvente, pois causa superfície esbranquiçada e fragilização).
4. **Pós-cura interna**: em peças ocas grandes ou de resina opaca/escura, a luz UV externa não penetra até a parede interna. Utilize LED UV 405 nm fino (ex.: LED com fio/fibra inserido pelos furos) antes de selar furos permanentemente.

---

## 7. Cuidados com Estruturas Internas

- **Suportes internos**: são úteis para evitar ilhas dentro da cavidade, mas aumentam a retenção de resina e dificultam a lavagem. Use apenas onde realmente houver ilhas ou vãos grandes, com densidade mínima necessária.
- **Preenchimento interno (infill / treliças)**: **evite infill fechado ou denso em resina MSLA**. Estruturas tipo colmeia ou grade criam dezenas de micro-ventosas e aprisionam resina líquida impossível de lavar, causando rachaduras futuras. Prefira peça oca limpa com parede dimensionada corretamente e, quando preciso, suportes internos mínimos.
- **Resinas transparentes**: suportes internos ficam visíveis após a impressão; avalie manter maciça ou orientar para eliminar ilhas internas.

---

## Checklist Rápido Pré-Fatiamento

- [ ] Malha validada sem erros críticos via `scripts/validar_stl.py` (watertight, sem non-manifold, unidade confirmada).
- [ ] Dimensões finais cabem com folga no volume útil da impressora (`hardware/impressora.md`).
- [ ] Peça inclinada para minimizar grandes áreas paralelas à tela.
- [ ] Se oca: parede adequada, sem bolsões isolados, furos de respiro e drenagem desobstruídos.
- [ ] Verificação camada por camada quanto a ilhas e *suction cups*.
