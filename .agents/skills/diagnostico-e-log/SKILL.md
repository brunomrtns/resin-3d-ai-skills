---
name: diagnostico-e-log
description: Procedimento estruturado para investigar falhas ou resultados de impressão 3D em resina, coletar dados dinâmicos reais, consultar a documentação técnica, propor hipóteses e testes controlados com confirmação do usuário e registrar tudo em logs/.
---

# Skill: Diagnóstico de Falhas e Registro em Logs (`diagnostico-e-log`)

Esta skill padroniza a investigação de problemas em impressões 3D de resina e garante rastreabilidade contínua em `logs/`.

> **Auto-atualização**: antes de começar, rode `.\scripts\sync_repo.ps1`. Ao confirmar uma causa raiz ou ajuste validado que enriqueça a base, siga `.agents/skills/evolucao-continua/SKILL.md`.

> **Regra de diagnóstico lacrado**: **NUNCA proponha ajuste de exposição, velocidade ou suporte antes de coletar os dados reais** (ler o `.goo`/`.ctb` quando existir + confirmar resina, temperatura, película e sintoma físico) e **lacrar a causa provável com evidência**.
> **Regra de segurança inegociável**: **NUNCA altere automaticamente parâmetros de impressão, perfis do fatiador ou configurações da impressora sem confirmação explícita do usuário.** Sempre apresente o diagnóstico, explique o motivo do ajuste proposto e aguarde aprovação.

---

## Etapa 1 — Coleta de Dados Dinâmicos da Impressão (Script-First)

Nunca assuma condições variáveis — mas **evite fazer o usuário digitar parâmetros manualmente quando o arquivo fatiado existir**:

1. **Se o usuário tiver o arquivo `.goo` ou `.ctb`**: execute imediatamente `scripts/ler_fatiado.py "<arquivo>"` (ou `scripts/validar_fatiado.py "<arquivo>"` se suspeitar de ilhas/*suction cups*) para extrair automaticamente altura de camada, exposição base/normal, velocidades de lift/retract, wait time, volume e tempo de impressão.
2. **Peça ao usuário apenas o que NÃO está no arquivo**:
   - Resina utilizada (marca, modelo, cor) e, se souber, temperatura ambiente aproximada e película instalada (ACF, PFA/nFEP ou FEP).
   - O que aconteceu fisicamente (descrição objetiva, onde ocorreu na mesa, se sobrou resina curada na película, se os suportes imprimiram, e foto do celular se disponível).

Se algum dado não tiver sido medido ou não for conhecido, registre explicitamente como `[VERIFICAR]` ou `Não informado` — nunca invente.

---

## Etapa 2 — Consulta à Documentação e ao Histórico Local

1. **Consulte `docs/aprendizados.md` e `docs/perfis-validados.md`** antes de formular hipóteses — verifique se o erro é **reincidência** de uma regra já aprendida ou se há perfil validado para a mesma resina/película.
2. **Consulte logs anteriores em `logs/`** para verificar se a mesma resina, película ou peça já apresentou padrão semelhante e quais parâmetros já funcionaram anteriormente.
3. **Consulte `docs/diagnostico-falhas.md`** como catálogo de **assinaturas de sintoma** (*Sintoma → Causas possíveis → Como verificar → Ajustes recomendados*).
4. **Consulte `docs/regras-resina.md`** se houver suspeita de orientação desfavorável, área excessiva, *suction cup*, bolsões internos ou falha de drenagem.
5. **Consulte `docs/calibracao-resina.md`** se houver suspeita de subexposição, superexposição ou troca recente de resina/película/temperatura.
6. **Consulte `hardware/impressora.md`** para limites mecânicos/ópticos do equipamento (ex.: nivelamento manual de 4 pontos, ausência de aquecedor interno, resolução XY `19 × 24 µm`).
7. **Valide a malha (se aplicável)**: caso o problema possa ter origem geométrica (paredes abertas, buracos no fatiado) e o STL esteja disponível, execute a skill `validar-stl` (`scripts/validar_stl.py`).

---

## Etapa 3 — Diagnóstico Lacrado e Proposta de 1 Ajuste por Rodada

Apresente o diagnóstico em **tabela curta** (nunca paredão de texto), separando o que foi **medido** do que ficou **`NAO VERIFICADO`**:

| Item | Evidência coletada / Status |
| --- | --- |
| Assinatura do sintoma | Ex.: base grudada na mesa + peça solta dos suportes na camada ~120 |
| Parâmetros do `.goo`/`.ctb` | Ex.: `0.05 mm · 2.4 s · lift 90 mm/min` (ou `NAO VERIFICADO` se sem arquivo) |
| Condições locais | Ex.: resina, temperatura, película (marcar `NAO VERIFICADO` se omitido) |
| **Causa lacrada (principal)** | Hipótese mais provável ligada diretamente às evidências acima |
| **Ajuste único proposto** | **1 variável principal** para a próxima rodada + efeito esperado |

Antes da confirmação, inclua sempre:
1. **Alarme de segurança imediato (se aplicável)**: havendo indício de resina curada solta ou presa na película, oriente obrigatoriamente *Tank Clean* + filtragem da resina (sem espátula metálica) **antes** de qualquer nova tentativa, para proteger o LCD.
2. **Verificações rápidas** antes de gastar resina (nivelamento, aperto do tanque, inspeção da camada da falha).
3. **Pedido explícito de confirmação**: pergunte ao usuário quais verificações/ajustes ele aprova executar.

---

## Etapa 4 — Registro Obrigatório em `logs/` (e Promoção para Base Viva)

Após a análise (e novamente após o resultado do teste de acompanhamento):

1. **Se o arquivo `.goo` ou `.ctb` estiver disponível**: gere a base automaticamente com:
   ```powershell
   .\.venv\Scripts\python.exe scripts\ler_fatiado.py "C:\Fatiados\peca.goo" --gerar-log --resina "<resina>" --resultado "<Falha/Sucesso>" --notas "<resumo>"
   ```
   Em seguida, complemente o arquivo gerado com o diagnóstico, o ajuste aprovado e o aprendizado.
2. **Caso não haja arquivo fatiado**: crie o arquivo em `logs/AAAA-MM-DD_<slug-da-peca-ou-teste>.md` usando o **Modo Rápido** de `logs/TEMPLATE.md` (mais a seção de diagnóstico).
3. **Se o ajuste resolveu ou validou uma resina**: promova 1 linha objetiva em `docs/perfis-validados.md` (se for perfil validado) ou em `docs/aprendizados.md` (se for lição reutilizável, respeitando a **regra do menor alcance**).
4. Preserve logs anteriores sem apagar histórico de tentativas fracassadas — falhas documentadas evitam repetir o mesmo erro.
