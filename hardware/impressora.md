# Especificações do Hardware de Impressão 3D em Resina

- **Data da consulta**: 2026-12-14
- **Hardware documentado**:
  - Impressora 3D MSLA: **ELEGOO Saturn 3 Ultra 12K**
  - Estação de lavagem e cura: **ELEGOO Wash and Cure Mercury Plus V3.0**

> **Regra de precisão**: apenas dados confirmados em documentação oficial do fabricante e especificações técnicas verificáveis são afirmados como fato. Condições da unidade física do usuário ou itens dependentes de versão de firmware local estão marcados com `[VERIFICAR]`.

---

## 1. Impressora 3D: ELEGOO Saturn 3 Ultra 12K

### 1.1 Especificações Técnicas Principais

| Especificação | Valor Confirmado | Observações |
| --- | --- | --- |
| **Tecnologia de impressão** | MSLA (Masked Stereolithography) | LCD monocromático + fonte UV 405 nm |
| **Volume de impressão (X × Y × Z)** | `218,88 mm (L) × 122,88 mm (W) × 260 mm (H)` | Área útil máxima nominal |
| **Tela LCD** | `10"` (10 polegadas) 12K monocromática | Protegida por vidro temperado dureza `9H` |
| **Resolução em pixels** | `11520 × 5120 px` | — |
| **Resolução XY (pixel pitch)** | `19 × 24 µm` (`0,019 × 0,024 mm`) | Pixels não quadrados (retangulares) |
| **Fonte de luz** | COB (405 nm) + lente refrativa/colimadora Fresnel | Projetada para maior uniformidade e colimação do feixe UV |
| **Espessura de camada suportada** | `0,01 – 0,2 mm` | Valor real depende da resina e do objetivo da peça |
| **Precisão do eixo Z** | `0,01 mm` | Fuso de esferas integrado + guias lineares duplas |
| **Velocidade máxima nominal** | Até `150 mm/h` | Condicionada ao uso de película ACF, resina rápida e parâmetros compatíveis |
| **Película do tanque (fábrica)** | ACF (Anti-sticking Composite Film) | Lado fosco voltado para o LCD/fonte de luz; lado liso voltado para a resina. **A película instalada atualmente na sua máquina é dado dinâmico** (`[VERIFICAR]` a cada ciclo de manutenção). |
| **Plataforma de impressão** | Gravada a laser com nivelamento manual de 4 pontos | 4 parafusos com aperto horário |
| **Sistema embarcado** | Linux OS com 4 GB de armazenamento/ROM | — |
| **Interface local** | Tela touch capacitiva de `4,0"` | — |
| **Dimensões físicas / Peso** | `305,9 × 273 × 562,5 mm` / `12 kg` | — |

### 1.2 Formatos de Arquivos Fatiados Aceitos

- **`.goo`**: formato aberto da ELEGOO, nativamente suportado pela Saturn 3 Ultra.
- **`.ctb`**: formato do ecossistema CHITUBOX, também suportado pela Saturn 3 Ultra.
- **Fatiadores oficialmente citados**: CHITUBOX, VoxelDance Tango (e integração citada com Autodesk Fusion; outros fatiadores que exportem `.goo`/`.ctb` compatíveis também podem gerar arquivos para a máquina, sujeito a validação prática).

### 1.3 Interfaces de Conexão e Rede Local

- **USB**: porta USB local para transferência via pendrive.
- **Wi-Fi**: suporte a redes `2,4 GHz` e `5 GHz` via antena externa destacável, com taxa de transferência anunciada de `6–10 Mbps`.
- **Ethernet (RJ-45)**: não possui.
- **Envio de arquivos pela rede local**: suportado via Wi-Fi (LAN) através de **CHITUBOX / ChituManager** e **VoxelDance Tango**. Também existem utilitários comunitários em Python/CLI (como `vvuk/cassini`) que se comunicam localmente na rede, sujeitos à versão do firmware instalado `[VERIFICAR]`.

### 1.4 Compatibilidade com SDCP (Smart Device Control Protocol)

- A ELEGOO Saturn 3 Ultra utiliza placa/arquitetura de comunicação em rede baseada no ecossistema ChiTu/ELEGOO (SDCP — Smart Device Control Protocol), respondendo na rede local à descoberta UDP (porta `3000`, mensagem `M99999`).
- **Distinção técnica importante**:
  - A Saturn 3 Ultra implementa uma geração **anterior/intermediária** do protocolo SDCP (diferente de modelos posteriores como a Saturn 4 Ultra, que adotam **SDCP v3.0.0** completo com WebSocket estruturado, envio em chunks moderno e recursos de câmera).
  - **Compatibilidade com SDCP NÃO equivale a suporte garantido a qualquer software de gerenciamento, dashboard web ou servidor MCP.** Ferramentas construídas especificamente para SDCP v3.0.0 (ou para impressoras FDM Elegoo como Centauri Carbon) podem não funcionar parcial ou totalmente na Saturn 3 Ultra sem verificação explícita.
  - Versão de firmware atual da unidade física e portas/protocolos efetivamente ativos na LAN: `[VERIFICAR]`.

### 1.5 Limitações Relevantes para o Fluxo de Trabalho

1. **Nivelamento manual (4 pontos)**: exige conferência periódica após trocas de película, remoção difícil de peças ou impactos na mesa.
2. **Sem aquecedor integrado de resina/câmara**: variações de temperatura ambiente impactam diretamente viscosidade e exposição necessária; registrar temperatura em `logs/`.
3. **Sem câmera nativa**: não há monitoramento visual remoto embutido na impressora.
4. **Tampa removível (não articulada)**: requer espaço físico livre ao redor para apoiar a tampa durante manuseio.
5. **Pixels XY retangulares (`19 × 24 µm`)**: em peças técnicas com superfícies planas inclinadas ou alta exigência dimensional, considerar a leve anisotropia entre X e Y ao orientar a peça.
6. **Película ACF vs PFA/nFEP**: a película ACF de fábrica reduz a força de descolamento em velocidades altas, porém seu acabamento fosco pode suavizar ligeiramente microdetalhes finos em comparação com PFA/nFEP. Trocar de ACF para PFA/nFEP exige revisão de velocidades de elevação e exposição.
7. **Transferência Wi-Fi vinculada ao protocolo/firmware**: recursos de envio e controle remoto dependem da compatibilidade entre versão do fatiador/ChituManager e o firmware da impressora.

---

## 2. Pós-Processamento: ELEGOO Wash and Cure Mercury Plus V3.0

| Especificação | Valor Confirmado | Observações |
| --- | --- | --- |
| **Tipo** | Estação 2-em-1 de lavagem e pós-cura UV | Painel touch, temporizador `0–30 min` |
| **Capacidade do balde de lavagem** | `7,5 L` | Compatível com solvente adequado à resina (IPA ou água conforme resina) |
| **Área máxima de lavagem (no cesto, sem plataforma)** | `230 × 135 × 260 mm` | Comporta integralmente o envelope `218,88 × 122,88 × 260 mm` da Saturn 3 Ultra |
| **Área máxima de lavagem (suspensa com plataforma)** | `214 × 135 × 180 mm` | **Atenção**: altura limitada a `180 mm` (menor que os `260 mm` de Z da Saturn 3 Ultra) e largura nominal de `214 mm` vs mesa da Saturn 3 Ultra (`218,88 mm` de área útil). Confirmar encaixe físico da mesa no suporte `[VERIFICAR]`. |
| **Área máxima de cura** | `Ø 250 × 290 mm` (diâmetro × altura) | — |
| **Fonte de cura UV** | LEDs `405 nm` (24 LEDs verticais + 1 LED inferior auxiliar) | Cura 360° com plataforma giratória |
| **Potência / Alimentação** | `60 W` (`100–240 V AC`, saída `24 V / 2,5 A`) | — |
| **Dimensões / Peso** | `302,5 × 302,5 × 412,5 mm` / `~4,7–5,0 kg` | — |
| **Segurança** | Tampa anti-UV (bloqueio de 99,9% UV) + micro-switch | Interrompe a cura automaticamente se a tampa for levantada |

---

## 3. Dados Locais Ainda Não Confirmados (`[VERIFICAR]`)

- `[VERIFICAR]` Versão exata de firmware instalada na Elegoo Saturn 3 Ultra 12K do usuário.
- `[VERIFICAR]` Tipo e estado atual da película instalada no tanque (ACF original, PFA/nFEP ou FEP).
- `[VERIFICAR]` Resposta real da impressora na rede local (UDP porta 3000 / ChituManager no CHITUBOX v1.4.1).
- `[VERIFICAR]` Encaixe físico da mesa de impressão da Saturn 3 Ultra no suporte suspenso de lavagem da Mercury Plus V3.0 (caso se pretenda lavar com a mesa acoplada em peças até 180 mm).

---

## 4. Fontes Consultadas (2026-12-14)

1. **ELEGOO — Página Oficial Saturn 3 Ultra 12K**: https://www.elegoo.com/products/elegoo-saturn-3-ultra-12k-resin-3d-printer
2. **ELEGOO — Central Oficial de Downloads (Manuais, Firmware e Perfis)**: https://www.elegoo.com/pages/download
3. **ELEGOO — Página Oficial Mercury Plus V3.0 / Especificações**: https://www.elegoo.com/ (documentação oficial da estação Wash and Cure Mercury Plus V3.0)
4. **CBD-Tech — Especificação Oficial do Protocolo SDCP v3.0.0** (referência de comparação de protocolo): https://github.com/cbd-tech/SDCP-Smart-Device-Control-Protocol-V3.0.0
5. **Comunidade / Referência de interoperabilidade Saturn 3 Ultra em rede local (`vvuk/cassini`)**: https://github.com/vvuk/cassini
