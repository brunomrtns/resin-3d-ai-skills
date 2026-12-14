# Guia de Diagnóstico de Falhas — Impressão 3D em Resina (MSLA)

Utilize este documento em conjunto com a skill `diagnostico-e-log` e o histórico em `logs/`.

> **Regra de diagnóstico**: antes de alterar múltiplos parâmetros ao mesmo tempo, confirme os fatos físicos (nivelamento, temperatura, película, integridade da malha e do fatiado) e aplique **um ajuste controlado por vez**, sempre com confirmação do usuário.
>
> **Segurança na limpeza do tanque**: sempre que houver resina curada presa à película, **nunca use espátula metálica ou objeto rígido afiado sobre o filme**. Utilize o ciclo *Tank Clean* (exposição total breve usando um suporte velho no canto como puxador) ou espátula macia de silicone, e filtre a resina de volta para o frasco com coador fino antes da próxima impressão.

---

## 1. Falha de Adesão à Plataforma (peça não gruda ou solta parcialmente)

- **Sintoma**: nada fica preso na plataforma (ou apenas um canto/metade solta) e encontra-se uma placa fina curada ("panqueca") no fundo do tanque.
- **Causas possíveis**:
  - Plataforma desnivelada (especialmente desnível em um dos 4 pontos da Saturn 3 Ultra) ou Z=0 alto demais.
  - Exposição base (*bottom exposure*) insuficiente ou número baixo de camadas base.
  - Resina fria (alta viscosidade impede escoamento adequado nas primeiras camadas).
  - Plataforma contaminada com óleo/resíduo ou excessivamente lisa.
  - Velocidade de elevação (*lift speed*) muito alta já nas camadas iniciais.
  - Área de contato insuficiente na base ou força de ventosa superando a adesão inicial.
- **Como verificar**:
  - Conferir se a "panqueca" está no formato da base/raft completo ou apenas de um lado da mesa (um lado solto sugere desnivelamento).
  - Verificar temperatura ambiente registrada no momento da impressão.
  - Checar exposição base, tempo de repouso inicial e velocidade de elevação das camadas base no perfil do fatiador.
  - Inspecionar limpeza e integridade da superfície gravada a laser da plataforma.
- **Ajustes recomendados**:
  - Refazer o nivelamento manual dos 4 pontos e conferir o Z=0.
  - Limpar a plataforma com álcool isopropílico e secar completamente.
  - Aumentar gradualmente a exposição base (ou adicionar 1–2 camadas base) e garantir *wait/rest time* adequado antes da cura nas camadas iniciais.
  - Reduzir a velocidade de elevação das camadas base (se estiver agressiva).
  - Garantir temperatura ambiente adequada para a resina antes de iniciar.

---

## 2. Delaminação (separação entre camadas)

- **Sintoma**: a peça imprime, mas apresenta rachaduras horizontais, camadas abertas/separadas ou parte da peça interrompida no meio da altura.
- **Causas possíveis**:
  - Subexposição nas camadas normais (união fraca entre camadas consecutivas).
  - Área de seção transversal excessiva em determinada altura (peça muito plana paralela ao LCD).
  - Efeito ventosa (*suction cup*) em peça oca sem respiro adequado.
  - Velocidade de elevação (*lift speed*) elevada demais ou distância de elevação (*lift distance*) insuficiente para descolar completamente a camada do centro da película (especialmente em telas de 10" como a Saturn 3 Ultra).
  - Resina fria ou não homogeneizada (pigmento decantado).
  - Pausa longa durante a impressão ou tempo de repouso insuficiente.
- **Como verificar**:
  - Conferir a altura exata da delaminação no fatiador (verificar se coincide com salto abrupto de área ou cavidade fechada).
  - Verificar se a falha ocorre sempre próximo ao centro da mesa (indício clássico de *lift distance* insuficiente ou película laceada).
  - Conferir o teste de calibração mais recente da resina atual (`logs/`).
- **Ajustes recomendados**:
  - Reorientar a peça para reduzir seções transversais abruptas e eliminar *suction cups* (ver `docs/regras-resina.md`).
  - Aumentar levemente a exposição normal (em passos de `0,1 s` a `0,2 s`) se houver sinais de subexposição.
  - Aumentar a distância de elevação (*lift distance*) e/ou reduzir a velocidade de elevação (*lift speed* — usar elevação em dois estágios: início lento, final mais rápido).
  - Homogeneizar bem a resina e estabilizar a temperatura ambiente.

---

## 3. Suportes Rompidos (suportes imprimem, mas a peça fica no tanque)

- **Sintoma**: a base e os pilares de suporte permanecem presos na plataforma, mas a peça (ou parte dela) se desprendeu nas pontas dos suportes e ficou colada na película.
- **Causas possíveis**:
  - Pontas de contato (*tip diameter*) finas demais ou penetração insuficiente para o peso/área da peça.
  - Quantidade insuficiente de suportes nas primeiras ilhas (pontos mais baixos no eixo Z) ou ao longo de bordas de alta tração.
  - Subexposição normal (deixa as pontas de suporte moles e frágeis).
  - Força de descolamento excessiva (grande área paralela à tela, *suction cup*, velocidade de *lift* alta demais ou película gasta/áspera).
- **Como verificar**:
  - Inspecionar exatamente onde houve o rompimento: na ponta de contato (ponta subdimensionada/subexposta) ou no meio da haste do suporte (falta de contraventamento/*bracing* ou pilar muito fino).
  - Checar no fatiador se a primeira ilha da peça tinha suportes âncora pesados/médios ou apenas suportes leves.
  - Verificar se há ilhas não suportadas ou cavidades fechadas na altura do desprendimento.
- **Ajustes recomendados**:
  - Reforçar as primeiras ilhas e zonas de maior peso com suportes médios/pesados e adicionar travamento cruzado (*bracing*) em suportes longos.
  - Aumentar levemente o diâmetro da ponta de contato nas áreas de sustentação estrutural.
  - Reorientar a peça (ou ocar com drenagem) para reduzir área de descolamento e peso.
  - Verificar calibração de exposição normal (teste *Cones of Calibration*) e reduzir *lift speed* se necessário.

---

## 4. Peças Deformadas / Empenadas (*Warping* e Distorção Dimensional)

- **Sintoma**: faces planas ficam curvas, bordas voltadas para os suportes ficam "onduladas/derretidas", encaixes não fecham ou a base apresenta alargamento (*elephant foot*).
- **Causas possíveis**:
  - Suporte insuficiente nas arestas e cantos voltados para a plataforma (a camada fina dobra durante o descolamento até ganhar espessura).
  - Orientação desfavorável (face plana quase paralela à tela).
  - Exposição incorreta (superexposição dilata dimensões externas e fecha furos; subexposição deixa geometria mole e suscetível à deformação).
  - Contração diferencial durante pós-cura UV excessiva ou desigual, ou peça ainda mole/com solvente durante a cura.
  - *Elephant foot*: exposição base muito alta combinada com compressão de Z=0 ou ausência de compensação de tolerância quando a peça é impressa diretamente na mesa.
- **Como verificar**:
  - Identificar se a deformação está concentrada no lado dos suportes (falta de densidade de suporte nas bordas) ou por toda a peça (contração/cura/exposição).
  - Medir dimensões conhecidas com paquímetro e cruzar com teste de calibração.
- **Ajustes recomendados**:
  - Inclinar faces planas (`30°`–`45°`) e distribuir suportes finos/médios com menor espaçamento ao longo das arestas iniciais.
  - Recalibrar exposição normal e base (`docs/calibracao-resina.md`).
  - Secar completamente a peça antes da pós-cura e evitar tempos excessivos de UV (especialmente em paredes finas).

---

## 5. Falhas de Exposição (Subexposição e Superexposição)

- **Sintoma**:
  - *Subexposição*: detalhes sumidos ou rasos, superfície pegajosa/amolecida, suportes frágeis, falhas parciais.
  - *Superexposição*: detalhes empastados, furos pequenos fechados, textura áspera/inchada, dificuldade extrema para remover suportes ou descolar da mesa.
- **Causas possíveis**:
  - Tempo de exposição normal ou base fora da faixa ideal para a resina/temperatura/película atual.
  - Alteração de espessura de camada sem recalibração proporcional.
  - Resina vencida, mal misturada ou contaminada.
  - Tela LCD desgastada/suja ou película opaca/riscada dispersando luz UV.
- **Como verificar**:
  - Executar teste de calibração padronizado (`docs/calibracao-resina.md`).
  - Inspecionar visualmente a transparência/estado da película e executar teste de tela LCD (com o tanque removido).
- **Ajustes recomendados**:
  - Recalibrar exposição em passos de `0,1 s` a `0,3 s` mantendo demais variáveis fixas.
  - Limpar ou substituir película danificada/opaca.
  - Registrar o novo perfil validado em `logs/`.

---

## 6. Elevação ou Deslocamento de Camadas (*Layer Shift* / Linhas Horizontais)

- **Sintoma**: degrau lateral súbito em uma camada específica, ou linhas/estrias horizontais repetitivas ao longo do eixo Z.
- **Causas possíveis**:
  - Plataforma ou tanque frouxos (parafusos de fixação do tanque ou nivelamento da mesa mal apertados).
  - Suportes insuficientes permitindo que a peça balance lateralmente durante o movimento de *lift/retract*.
  - Efeito ventosa ou mudança brusca de seção transversal sem tempo de repouso (*rest time*) adequado (*blooming* / linha de transição).
  - Sujeira, lubrificação deficiente ou folga mecânica no fuso/guias do eixo Z.
  - Pausa durante a impressão ou acréscimo de resina fria no tanque em meio ao trabalho.
  - Arquivo fatiado corrompido ou pendrive USB lento/defeituoso.
- **Como verificar**:
  - Conferir aperto dos parafusos do tanque e da cabeça da plataforma.
  - Inspecionar se a linha coincide no fatiador com fim de cavidade, abertura de furo ou mudança brusca de área (indício de pressão/sucção e falta de *rest time*).
  - Inspecionar o fuso de esferas e guias lineares do eixo Z quanto a resíduos de resina ou sujeira.
- **Ajustes recomendados**:
  - Garantir fixação firme do tanque e da plataforma antes de cada impressão.
  - Adicionar contraventamento (*bracing*) nos suportes para impedir vibração lateral.
  - Aumentar tempo de repouso antes da exposição (*Rest Time After Retract / Wait Before Print*) para estabilizar o fluxo de resina.
  - Evitar pausar a impressão ou despejar resina fria durante o processo.
  - Validar o arquivo fatiado e usar pendrive confiável (ou transferência LAN validada).

---

## 7. Resina Presa/Curada no FEP / PFA / ACF

- **Sintoma**: filmes sólidos, manchas finas ou restos da peça aderidos ao fundo da película após a impressão.
- **Causas possíveis**:
  - Consequência secundária de falha de adesão na mesa, suportes rompidos ou ilhas não suportadas (qualquer ilha sem suporte cura no filme e fica lá bloqueando camadas seguintes).
  - Película desgastada, riscada ou com perda de propriedade antiaderente.
  - Distância de elevação insuficiente impedindo o descolamento completo no centro do tanque.
  - Exposição excessiva aumentando aderência à película.
- **Como verificar**:
  - Inspecionar o formato do resíduo: placa do formato da base (falha de adesão), contorno da peça (suportes rompidos) ou pequenos pontos/flocos (ilhas não suportadas ou detritos no tanque).
  - Passar o arquivo fatiado por detector de ilhas (no fatiador ou no UVtools, quando instalado).
  - Verificar estado físico e tensão da película (marcas profundas, furos, opacidade anormal).
- **Ajustes recomendados**:
  - Executar limpeza segura (*Tank Clean* + filtragem da resina) antes de tentar novamente — **nunca inicie nova impressão com detritos sólidos no tanque (risco de quebrar o LCD 12K!)**.
  - Eliminar todas as ilhas no fatiador e corrigir a causa raiz (adesão, suportes ou *lift distance*).
  - Substituir a película se estiver danificada, muito marcada ou com risco de vazamento.

---

## 8. Falhas de Drenagem em Peças Ocas

- **Sintoma**: marcas de pressão/linhas grossas na altura da cavidade, *blooming* (resina escorrida/curada em textura áspera), peça pesada com líquido chacoalhando dentro, ou rachaduras e vazamento de resina líquida horas/dias após a pós-cura.
- **Causas possíveis**:
  - Ausência de furo de respiro próximo à plataforma (efeito ventosa ativo durante a impressão).
  - Furos pequenos demais (`< 2,5 mm`) ou obstruídos por suportes/raft.
  - Cavidades internas isoladas (*resin traps*) não conectadas aos furos.
  - Lavagem interna insuficiente, secagem incompleta ou ausência de cura interna antes de selar furos.
  - Uso de infill/treliça interna aprisionando resina líquida.
- **Como verificar**:
  - Inspecionar o modelo fatiado camada a camada verificando se a cavidade abre para o exterior logo no início (lado da plataforma) e se existem bolsões secundários fechados.
  - Conferir se há cheiro forte de resina, vazamento pelos furos ou som de líquido ao agitar levemente a peça antes da cura final.
- **Ajustes recomendados**:
  - Reposicionar/ampliar furos (respiro próximo à mesa + drenagem oposta, preferencialmente `>= 3–4 mm`) e remover bolsões isolados ou infill interno (ver `docs/regras-resina.md`).
  - Lavar internamente com fluxo forçado (seringa + solvente adequado), secar completamente e realizar pós-cura interna com LED UV 405 nm fino antes de vedar qualquer abertura.
