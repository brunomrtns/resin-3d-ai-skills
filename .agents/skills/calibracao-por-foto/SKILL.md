---
name: calibracao-por-foto
description: Fluxo de atrito mínimo para resina nova ou ajuste de exposição — primeiro recomenda perfil pronto (CHITUBOX/ELEGOO) para evitar calibração manual desnecessária; quando calibrar for preciso, usa teste único multi-exposição do UVtools (6–8 tempos numa única impressão de 10 min) com leitura por 1 foto do celular.
---

# Skill: Resina Nova e Calibração Sem Atrito (`calibracao-por-foto`)

Objetivo: **poupar o humano de trabalho manual repetitivo**. Nunca mande o usuário fazer 4–5 rodadas manuais se um perfil pronto ou um teste único de 10 minutos resolver o problema.

> **Atualização Constante (Regra #0)**: antes de começar, rode `.\scripts\sync_repo.ps1`. Ao validar um perfil novo de resina, registre em `docs/perfis-validados.md` e suba direto na `main` seguindo `.agents/skills/evolucao-continua/SKILL.md`.

---

## Regra 1 — Resina nova comum? Comece pelo perfil pronto (zero calibração)

Quando o usuário disser *"comprei / abri uma resina nova [Marca/Cor]"*:
1. Verifique em `logs/` se já existe um perfil validado para essa resina.
2. Se não houver, oriente selecionar o **perfil oficial pronto no CHITUBOX One** (*Resin Material Alliance* / tabela oficial da ELEGOO Saturn 3 Ultra) e **já imprimir a primeira peça real direto**.
3. Só proponha calibração se:
   - O usuário pedir nitidez/encaixe de precisão; **ou**
   - A primeira peça apresentar sinais de sub/superexposição.

---

## Regra 2 — Quando precisar calibrar: 1 ÚNICA impressão (UVtools Exposure Time Finder)

Em vez de imprimir 4–5 testes separados, use o **Exposure Time Finder** do **UVtools** (que testa **6 a 8 exposições diferentes ao mesmo tempo na mesma bandeja**, com o tempo em segundos gravado em cada bloquinho):

1. No **UVtools** (GUI): `Tools → Exposure time finder` → escolha a máquina (`ELEGOO Saturn 3 Ultra`), faixa de exposição centrada no valor do fabricante (ex.: `2.0 s` a `3.4 s` em passos de `0.2 s`) e salve o `.goo`.
2. O usuário imprime **uma única vez (~10 min)**, lava, seca e manda **1 foto única no celular** mostrando todos os bloquinhos juntos (com os números visíveis).
3. O agente analisa a foto e responde em **no máximo 3 linhas**:
   - Qual bloquinho ficou equilibrado (pinos íntegros + furos abertos + texto nítido).
   - O valor final exato para salvar no perfil do CHITUBOX (ex.: *"Melhor resultado: `2.6 s`. Salve isso no perfil e pronto."*).

---

## Alternativa — Se o usuário já imprimiu 1 teste avulso (XP2 ou Cones of Calibration)

Se o usuário já trouxer a foto de um XP2 ou Cones individual:
1. Se houver o `.goo`/`.ctb`, leia a exposição automaticamente via `scripts/ler_fatiado.py "<arquivo>"`.
2. Avalie a foto:
   - **XP2**: pinos faltando / triângulos separados → **subexposto** (`+0,2 s`); furos fechados / triângulos fundidos → **superexposto** (`-0,2 s`).
   - **Cones**: *Success* falhando → **subexposto** (`+0,2 s`); *Failure* formando → **superexposto** (`-0,2 s`).
3. Dê **1 único ajuste curto** (se a foto estiver desfocada ou molhada, peça outra seca e focada sem chutar).

---

## Registro Automático em `logs/`

Assim que definir o valor final aprovado, salve o perfil automaticamente (sem formulário longo):
- Com `.goo`/`.ctb`: `.\.venv\Scripts\python.exe scripts\ler_fatiado.py "<arquivo>" --gerar-log --resina "<resina>" --resultado "Perfil calibrado (<X>s)"`
- Sem arquivo: use o **Modo Rápido** (7 linhas) de `logs/TEMPLATE.md`.
