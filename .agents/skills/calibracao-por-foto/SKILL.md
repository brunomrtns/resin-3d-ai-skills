---
name: calibracao-por-foto
description: Fluxo guiado e sem burocracia para iniciantes calibrarem uma resina nova (ou ajustar exposição) enviando uma foto tirada no celular de um teste XP2 Validation Matrix ou Cones of Calibration, extraindo automaticamente os parâmetros do .goo/.ctb e indicando exatamente 1 ajuste prático por vez.
---

# Skill: Primeira Calibração por Foto (`calibracao-por-foto`)

Esta skill guia o usuário (especialmente iniciantes) na calibração rápida de exposição de uma resina usando uma **foto tirada no celular**, sem exigir que ele leia manuais extensos ou preencha formulários longos.

> **Princípio**: **uma mudança concreta por rodada** (`±0,1 s` a `±0,3 s`) e **zero valores universais inventados**. Consulte `docs/calibracao-resina.md` para referência técnica completa.

---

## Etapa 1 — Ponto de Partida Rápido (2 perguntas curtas)

Se o usuário ainda não imprimiu o teste, pergunte apenas:
1. Qual a **marca, modelo e cor da resina** (e temperatura aproximada da sala, se souber)?
2. Qual teste prefere rodar primeiro?
   - **XP2 Validation Matrix v2** (rápido: ~10–15 min, pouca resina, ótimo para achar a faixa grossa).
   - **Cones of Calibration** (validação real de força de suportes e encaixes — ideal logo após o XP2 ou direto se quiser economizar rodada).

### Orientação rápida de fatiamento para o teste
- **Para XP2 (teste plano fino)**: lembrar de usar poucas camadas base (`4` camadas) e **zero ou pouquíssimas camadas de transição (`0–2`)**, para que a exposição base não invada os pinos/furos do teste.
- **Exposição inicial**: usar a recomendação oficial do fabricante da resina para LCD monocromático 405 nm (ou tabela oficial da ELEGOO) **apenas como chute inicial**.
- Se o usuário já tiver o `.goo` ou `.ctb` fatiado, rode `scripts/ler_fatiado.py "<arquivo>"` para ler automaticamente a exposição, altura de camada e demais parâmetros sem perguntar nada repetido.

---

## Etapa 2 — Pedir a Foto Certa

Peça ao usuário para:
1. **Lavar e secar completamente** a peça de teste (antes de curar por tempo excessivo no UV, pois cura longa distorce a leitura visual de detalhe fino).
2. Tirar **1 foto bem iluminada e focada de perto (modo macro do celular)** em cima de uma superfície com contraste (papel branco para resina escura; fundo escuro para resina clara/cinza).
3. Informar apenas qual foi a **exposição normal (em segundos)** usada (ou mandar o caminho do `.goo`/`.ctb` para o agente ler via `scripts/ler_fatiado.py`).

---

## Etapa 3 — Leitura Visual da Foto

Analise objetivamente a imagem enviada seguindo os marcadores do teste:

### Se for **Validation Matrix v2 (XP2)**
- **Pinos vs. Furos** (fileiras laterais):
  - Mais furos abertos do que pinos formados (pinos sumindo/quebrando) → **Subexposto**.
  - Mais pinos formados do que furos abertos (furos pequenos fechando/entupindo) → **Superexposto**.
  - Quantidade equilibrada de pinos íntegros e furos nítidos abertos → **Faixa muito próxima do ideal**.
- **Símbolo central (triângulos / infinito)**:
  - Pontas separadas com folga visível → **Subexposto**.
  - Pontas fundidas/coladas num bloco grosso → **Superexposto**.
  - Pontas apenas se tocando com nitidez → **Ponto ideal**.
- **Barras e fendas finas**: fendas entupidas = superexposto; barras tortas/faltando = subexposto.

### Se for **Cones of Calibration (v2 / v3)**
- **Lado de Sucesso (*Success*)**: cones faltando ou sem conectar no topo → **Subexposto** (suportes vão falhar em peças reais!).
- **Lado de Falha (*Failure*)**: cones formando e conectando no topo → **Superexposto** (detalhes empastados e suportes duros demais de remover).
- **Ideal**: todos os cones de *Success* íntegros e nenhum cone de *Failure* conectado (e na v3, encaixe da caneca/espada entrando sem forçar nem folgar demais).

### Se a foto estiver desfocada, escura ou com brilho molhado
- **Não chute.** Peça uma nova foto seca e com foco travado nos pinos/cones antes de recomendar alteração.

---

## Etapa 4 — Resposta Curta e Acionável (1 ajuste por vez)

Entregue o veredito em **formato direto (máximo 5 linhas)**:
1. **O que a foto mostra** (ex.: *"Furos pequenos abertos, mas faltaram 2 pinos finos e as pontas do símbolo central não se tocaram → leve subexposição"*).
2. **Próximo ajuste único** (ex.: *"Suba a exposição normal de `2.4 s` para `2.6 s` (`+0.2 s`) mantendo todo o resto igual"* — use passos de `0,2–0,3 s` se estiver longe e `0,1 s` para ajuste fino).
3. **Quando parar**: quando o XP2 ficar equilibrado, avance para 1 rodada do **Cones of Calibration** ou uma peça pequena real para confirmar suportes.

---

## Etapa 5 — Registro Automático em `logs/`

Assim que o teste for concluído (ou validado):
- Se houver o `.goo`/`.ctb`, gere o log automaticamente com:
  ```powershell
  .\.venv\Scripts\python.exe scripts\ler_fatiado.py "C:\Fatiados\xp2_26s.goo" --gerar-log --resina "<resina>" --resultado "<Subexposto / Aprovado>" --notas "<resumo do ajuste>"
  ```
- Caso não haja o arquivo fatiado, registre um log curto usando o **Modo Rápido** de `logs/TEMPLATE.md`, marcando o perfil aprovado quando a resina estiver calibrada.
