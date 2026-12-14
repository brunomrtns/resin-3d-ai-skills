---
name: diagnostico-e-log
description: Procedimento estruturado para investigar falhas ou resultados de impressão 3D em resina, coletar dados dinâmicos reais, consultar a documentação técnica, propor hipóteses e testes controlados com confirmação do usuário e registrar tudo em logs/.
---

# Skill: Diagnóstico de Falhas e Registro em Logs (`diagnostico-e-log`)

Esta skill padroniza a investigação de problemas em impressões 3D de resina e garante rastreabilidade contínua em `logs/`.

> **Regra de segurança inegociável**: **NUNCA altere automaticamente parâmetros de impressão, perfis do fatiador ou configurações da impressora sem confirmação explícita do usuário.** Sempre apresente o diagnóstico, explique o motivo do ajuste proposto e aguarde aprovação.

---

## Etapa 1 — Coleta de Dados Dinâmicos da Impressão

Nunca assuma condições variáveis. Solicite ao usuário (ou leia de um log existente informado por ele):

1. **Identificação**: data, impressora usada, nome da peça/teste e arquivo STL/fatiado (`.goo` / `.ctb`).
2. **Condições materiais e ambientais**:
   - Resina utilizada (marca, modelo, cor) e **lote** (se conhecido).
   - **Temperatura ambiente** aproximada no momento da impressão (e da resina, se medida).
   - **Película instalada atualmente no tanque** (ACF, PFA/nFEP ou FEP) e condição visual/tempo de uso.
3. **Parâmetros relevantes usados**:
   - Fatiador e versão, altura de camada, camadas base, exposição base, exposição normal, distâncias e velocidades de *lift/retract*, tempo de repouso (*wait/rest time*), se a peça era oca (espessura e furos) e estilo de suportes.
4. **Evidências do problema**:
   - O que aconteceu fisicamente (descrição objetiva, onde ocorreu na mesa, em qual altura aproximada, se sobrou resina curada na película, se os suportes imprimiram, fotos se o usuário fornecer).

Se algum dado não tiver sido medido ou não for conhecido, registre explicitamente como `[VERIFICAR]` ou `Não informado` — nunca invente.

---

## Etapa 2 — Consulta à Documentação e ao Histórico Local

1. **Consulte logs anteriores em `logs/`** para verificar se a mesma resina, película ou peça já apresentou padrão semelhante e quais parâmetros já funcionaram anteriormente.
2. **Consulte `docs/diagnostico-falhas.md`** mapeando os sintomas coletados no formato *Sintoma → Causas possíveis → Como verificar → Ajustes recomendados*.
3. **Consulte `docs/regras-resina.md`** se houver suspeita de orientação desfavorável, área excessiva, *suction cup*, bolsões internos ou falha de drenagem.
4. **Consulte `docs/calibracao-resina.md`** se houver suspeita de subexposição, superexposição ou troca recente de resina/película/temperatura.
5. **Consulte `hardware/impressora.md`** para limites mecânicos/ópticos do equipamento (ex.: nivelamento manual de 4 pontos, ausência de aquecedor interno, resolução XY `19 × 24 µm`).
6. **Valide a malha (se aplicável)**: caso o problema possa ter origem geométrica (paredes abertas, buracos no fatiado) e o STL esteja disponível, execute a skill `validar-stl` (`scripts/validar_stl.py`).

---

## Etapa 3 — Análise, Hipóteses e Proposta de Testes

Apresente ao usuário um diagnóstico objetivo contendo:

1. **Alarme de segurança imediato (se aplicável)**: caso haja indício de resina curada solta ou presa na película, oriente obrigatoriamente a limpeza segura do tanque (*Tank Clean* + filtragem da resina, sem espátula metálica) **antes** de qualquer nova tentativa, para proteger a tela LCD.
2. **Hipótese principal e hipóteses secundárias**, justificadas pelas evidências reais coletadas.
3. **Verificações rápidas** que o usuário pode fazer antes de gastar mais resina (ex.: conferir nivelamento, inspecionar o fatiado na altura da falha, conferir aperto do tanque).
4. **Ajustes recomendados (máximo de 1 variável principal por rodada de teste, sempre que possível)**, explicando o efeito esperado de cada mudança.
5. **Pedido explícito de confirmação**: pergunte ao usuário quais verificações/ajustes ele aprova executar.

---

## Etapa 4 — Registro Obrigatório em `/logs/`

Após a análise (e novamente após o resultado do teste de acompanhamento):

1. Crie ou atualize o arquivo de log em `logs/` seguindo integralmente `logs/TEMPLATE.md`.
2. Use a convenção de nome: `logs/AAAA-MM-DD_<slug-da-peca-ou-teste>.md`.
3. Preencha:
   - Metadados e parâmetros reais utilizados.
   - Problemas identificados e diagnóstico estruturado.
   - Ajustes aprovados/realizados pelo usuário (indicando confirmação).
   - Aprendizados claros para consulta futura.
4. Preserve logs anteriores sem apagar histórico de tentativas fracassadas — falhas documentadas evitam repetir o mesmo erro.
