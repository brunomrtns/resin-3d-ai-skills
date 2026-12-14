# Procedimento Prático de Calibração de Resina (MSLA)

Este guia define um protocolo reproduzível para calibrar qualquer resina nova (ou após mudança relevante de ambiente, película ou firmware).

> **Princípio fundamental**: **não existem tempos universais de exposição.** O tempo correto depende simultaneamente do modelo/potência UV da impressora, da formulação e cor/pigmentação da resina, do lote, da espessura de camada, do tipo/desgaste da película (ACF/PFA/FEP) e da temperatura ambiente.

---

## 1. Quando Calibrar

Execute este procedimento sempre que ocorrer qualquer uma das situações abaixo:

- Introdução de uma **resina nova** (marca, linha ou cor diferente).
- Mudança de **lote** com comportamento suspeito (ou resina estocada há muito tempo).
- Alteração da **altura de camada** (ex.: de `0,05 mm` para `0,03 mm`).
- Troca de tipo de **película do tanque** (ex.: ACF ↔ PFA/nFEP ↔ FEP) ou troca de tela LCD.
- Mudança significativa de **temperatura ambiente** (ex.: queda acentuada no inverno; resinas frias ficam mais viscosas e costumam exigir ajustes de repouso/exposição).

---

## 2. Preparação Antes do Primeiro Teste

1. **Verificar o hardware**:
   - Plataforma limpa e nivelada (na Saturn 3 Ultra, conferir os 4 pontos de nivelamento).
   - Película limpa, íntegra e sem resina curada residual.
   - Tela LCD limpa e teste de exposição visual sem manchas/artefatos.
2. **Preparar a resina**:
   - Agite/homogeneíze suavemente conforme instrução do fabricante e aguarde alguns minutos para dissipação de bolhas.
   - Meça e anote a **temperatura ambiente** (e da resina, se possível). A faixa confortável para a maioria das resinas padrão costuma ser entre `20 °C` e `30 °C` — consulte sempre a ficha técnica da resina específica.
3. **Definir o ponto de partida**:
   - Consulte a ficha técnica/tabela oficial do fabricante da resina (e a referência da ELEGOO, quando existir) **apenas como estimativa inicial**, nunca como valor final validado.
   - Anote o ponto de partida em um rascunho baseado em `logs/TEMPLATE.md`.

---

## 3. Escolha e Sequência de Testes de Exposição

Use peças de calibração que avaliem critérios distintos:

### Fase A — Ajuste rápido de exposição (testes planos rápidos)

- Exemplos consagrados: **Validation Matrix v2 (XP2)** ou **AmeraLabs Town (ou equivalente plano de alta velocidade)**.
- **Objetivo**: identificar rapidamente se há subexposição ou superexposição severa consumindo pouca resina e pouco tempo.
- **Atenção crítica**: testes planos muito baixos são fortemente influenciados pelo número de camadas base (*bottom layers*) e camadas de transição (*transition layers*). Reduza camadas base/transição apenas o necessário para não invadir a zona de detalhes do teste, conforme instrução do próprio modelo de calibração.

### Fase B — Validação funcional de suportes e tolerância dimensional

- Exemplos consagrados: **Cones of Calibration** (força de tração/suportes e encaixes dimensionais) e/ou **AmeraLabs Town** / **Cubes of Calibration** (detalhes finos, pontes, folgas e resistência de pilares).
- **Objetivo**: garantir que a exposição encontrada na Fase A não seja apenas "bonita em placa plana", mas capaz de sustentar pontas de suporte reais e preservar encaixes dimensionais.

> **Dica de eficiência**: somente utilize testes simultâneos de múltiplas exposições (RERF / multi-exposure) se confirmar previamente que o firmware atual da sua impressora suporta esse recurso `[VERIFICAR]`. Na dúvida, realize rodadas individuais controladas (1 variável por vez).

---

## 4. Como Interpretar e Identificar a Exposição Adequada

Avalie a peça **somente após lavagem cuidadosa e secagem completa** (para avaliação de detalhe fino e dimensional, inspecione antes da pós-cura excessiva ou padronize sempre o mesmo protocolo de lavagem/cura entre amostras).

| Sinal Observado | Indicação Provável | Ação Recomendada |
| --- | --- | --- |
| Pinos/pilares finos faltando, macios ou quebradiços; "cones de sucesso" não formam completamente; encaixes frouxos demais; detalhes rasos/sumidos | **Subexposição** | Aumentar exposição normal em passos pequenos (`+0,1 s` a `+0,3 s`). |
| Furos e fendas finas fechados/entupidos; cantos arredondados/inchados; "cones de falha" formando ou se conectando; encaixes apertados demais; detalhes finos borrados | **Superexposição** | Reduzir exposição normal em passos pequenos (`-0,1 s` a `-0,3 s`). |
| Furos abertos e pinos presentes em equilíbrio; bordas nítidas; encaixes funcionam sem folga excessiva nem travamento; pilares/cones de sucesso íntegros e de falha ausentes | **Faixa adequada** | Avançar para validação em peça real. |

### Observações sobre camadas base e repouso (*wait/rest time*)

- **Exposição base (*bottom exposure*)**: deve ser suficiente para ancorar firmemente na mesa sem tornar a remoção perigosa ou gerar *elephant foot* excessivo. Ajuste separadamente da exposição normal.
- **Tempo de repouso antes da cura (*Wait Before Print / Rest Time After Retract*)**: em resinas mais viscosas ou peças com áreas grandes, adicionar um breve tempo de repouso (ex.: `0,5 s` a `2,0 s` conforme viscosidade) permite que a resina pare de fluir antes do acendimento do UV, melhorando nitidez e estabilidade dimensional.

---

## 5. Comparação Controlada de Resultados

1. **Altere apenas UMA variável por teste** (ex.: manter altura de camada, temperatura, película, velocidades de lift/retract e tempos de repouso idênticos enquanto varia apenas o tempo de exposição normal).
2. **Identifique fisicamente cada amostra** (marque com caneta permanente na base ou fotografe ao lado de etiqueta com o tempo de exposição e data).
3. **Compare lado a lado** sob boa iluminação (e lupa/macro de celular, se disponível), observando o mesmo conjunto de detalhes em todas as amostras.
4. **Use passos refinados**: ao se aproximar do ponto ideal, reduza o incremento para `0,1 s` a `0,2 s`.

---

## 6. Registro de Parâmetros

Ao concluir cada rodada ou validar um perfil, crie um registro em `logs/` usando `logs/TEMPLATE.md`, contendo obrigatoriamente:

- Marca, modelo, cor e **lote** da resina (se conhecido).
- **Temperatura ambiente** no momento da impressão.
- **Película instalada** no tanque (ACF / PFA / FEP) e estado aproximado.
- Nome do fatiador, versão, formato exportado (`.goo` ou `.ctb`) e **todos os parâmetros relevantes** (altura de camada, camadas base, exposição base, transição, exposição normal, distâncias/velocidades de lift/retract, tempos de repouso, anti-aliasing).
- Avaliação objetiva dos critérios do teste e conclusão (aprovado / precisa ajuste).

---

## 7. Repetição e Validação Final

Um perfil **não** deve ser considerado definitivo apenas por um teste plano:

1. **Repetibilidade**: confirme o perfil imprimindo uma peça de teste funcional ou uma peça pequena real com suportes finos/médios e encaixes.
2. **Verificação dimensional**: se a peça tiver função mecânica, meça dimensões-chave com paquímetro e compare com o modelo nominal (lembrando de considerar contração da resina pós-cura).
3. **Consolidação**: só após sucesso consistente em peça real marque o perfil como validado nos logs, mantendo sempre o contexto (resina + temperatura + película) associado ao perfil.
