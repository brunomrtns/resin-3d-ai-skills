# Diagnóstico de Falha de Adesão — Capa de Isqueiro BIC Flamengo `Pelezin` (2 tentativas) vs `Vitor Luiz` (sucesso)

> Registro de **investigação de arquivos fatiados** (sem fotos/descrição física completa da falha). Preenchido em `logs/TEMPLATE.md` (Modo Rápido + Diagnóstico).

---

## 1. Modo Rápido (Essencial)

| Campo | Valor |
| --- | --- |
| **Data do diagnóstico** | `2026-12-29` (fatiados gerados em `2026-12-28` às 23:18 e 23:20) |
| **Peça / Teste** | Capa de isqueiro BIC Flamengo v2 — **Pelezin** (2 falhas de adesão) vs **Vitor Luiz** (mesma sessão, fixou) |
| **Arquivos fatiados (`.ctb`)** | `Flamengo_Bic_Sleeve_2_Pelezin.stl_1_0.05_3.1_2026_12_28_23_18_00.ctb` (12.052.298 bytes)<br>`Flamengo_Bic_Sleeve_2_Vitor_Luiz.stl_1_0.05_3.1_2026_12_28_23_20_00.ctb` (12.052.692 bytes) |
| **STLs de origem** | `Flamengo_Bic_Sleeve_2_Pelezin.stl` / `Flamengo_Bic_Sleeve_2_Vitor_Luiz.stl` (ambos aprovados em `logs/2026-12-19_capa-isqueiro-flamengo.md`) |
| **Resina utilizada** | `ELEGOO Water Washable Ceramic Grey` *(lote não informado)* |
| **Exposição normal / base / camada** | `3,1 s / 26,0 s × 4 camadas + 5 de transição (22,18 → 6,92 s) / 0,05 mm` |
| **Temperatura ambiente / Película** | `Não informado` / `Não informado` |
| **Perfil CHITUBOX** | `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` *(inferido pela base 26 s do arquivo; confirmar no CHITUBOX)* |
| **Resultado geral** | **Pelezin: Falha de adesão (2 tentativas)** / **Vitor Luiz: fixou** |

**Resumo em 1–2 linhas**:
- Os dois `.ctb` têm **base, pegada, exposições, levantamentos e camadas até 54,25 mm efetivamente idênticos**; a única diferença relevante está no relevo do nome entre **z = 54,30 e 58,10 mm**, onde `Pelezin` dá o maior salto isolado de área nova (`+8,82 mm²` em uma camada).
- Se a falha ocorreu **na mesa/desde o início**, o arquivo não explica a diferença entre as peças (causa é processo/adesão + margem baixa de 143 mm² de contato); se a peça soltou **por volta de 54,3 mm**, o relevo do `Pelezin` é o único gatilho candidato no arquivo. **Sintoma físico ainda `NAO VERIFICADO`.**

---

## 2. Parâmetros Decodificados do Fatiador

> Formato CTB v5 criptografado (`magic 0x12FD0107`). `scripts/ler_fatiado.py` e `scripts/validar_fatiado.py` ainda não reconhecem esse magic (saída `1`); os dados abaixo foram extraídos decodificando settings + RLE das 1.424 camadas via chave pública do UVtools.

| Parâmetro | Pelezin | Vitor Luiz |
| --- | --- | --- |
| **Impressora** | `ELEGOO Saturn 3 Ultra` | `ELEGOO Saturn 3 Ultra` |
| **Envelope / Resolução** | `218,88 × 122,88 × 260 mm` / `11520 × 5120 px` (`19 × 24 µm`) | idêntico |
| **Camadas / Altura** | `1424 camadas × 0,05 mm` (`z = 0,05 → 71,20 mm`) | idêntico |
| **Exposição normal** | `3,1 s` | idêntico |
| **Camadas base / Transição** | `4 × 26,0 s` + `L4 22,18 s · L5 18,37 s · L6 14,55 s · L7 10,73 s · L8 6,92 s` | idêntico |
| **Lift / Lift 2** | `7,0 mm @ 90 mm/min` + `4,0 mm @ 320 mm/min` | idêntico |
| **Retract / Retract 2** | `@ 320 mm/min` / `1,5 mm @ 90 mm/min` | idêntico |
| **Rest after retract** | `1,0 s` (rest antes/depois do lift = `0 s`) | idêntico |
| **Anti-Aliasing** | flag `7`, nível `4` | idêntico |
| **Volume / Tempo estimado** | `10,904 mL` / `12.795 s` (~3 h 33 min) | `10,893 mL` / `12.795 s` |
| **Posição Z inicial / suportes/raft** | `0,05 mm`; altura fatiada `71,20 mm` = altura do STL → **direto na mesa, sem raft/suportes** | idêntico |

**Diferenças de settings**: apenas ponteiros internos, `LayerXorKey`, timestamp, offsets de nome e volume/peso; nenhuma diferença em exposição, camadas base, lift/retract, resolução, contagem de camadas ou altura. Metadados das 1.424 camadas são idênticos (incluindo exposição por camada e `z`).

---

## 3. Evidências por Critério

| Critério | Status | Evidência |
| --- | --- | --- |
| Autenticidade geométrica dos STLs | OK | `validar_stl.py` saída `0` nos dois: watertight, 0 autointerseções, 0 non-manifold; volumes `10,904 mL` / `10,893 mL` |
| Parâmetros de impressão | OK (idênticos) | 1424 camadas, 0,05 mm, normal 3,1 s, base 26 s × 4, lift 7+4 mm, retract 1,5 mm; settings iguais nos campos funcionais |
| Posição e área de contato na mesa (L0) | OK (idênticas) | Pelezin `143,29 mm²` vs Vitor `143,30 mm²`; mesmo bbox pixel `[5047, 2208, 6473, 2916]`; diferença de borda de `51 px` (~0,02 mm², ruído de rasterização/AA) |
| Primeiras 4 camadas base (26 s) | OK (idênticas) | Áreas `143,29 → 145,75 → 148,22 → 150,71 mm²` (P) vs `143,30 → 145,76 → 148,22 → 150,72 mm²` (V); diferença máx. 0,01 mm² |
| Pé alargado do modelo (compartilhado) | ATENÇÃO (igual nos dois) | z=0,05→1,60: área cresce `143,3 → 217,32 mm²`; platô até z=2,85; queda brusca para `143,67 mm²` em z=2,90 (`-73,65 mm²`, -33,9%). Presente no STL e nos dois `.ctb` |
| Camadas idênticas fora da faixa do relevo | OK | Em todas as camadas fora de `L1085–L1161` (z 54,30–58,10 mm), maior diferença de área = `32 px` (`0,015 mm²`) em z=34,70 mm |
| Única divergência relevante | ALERTA (só Pelezin) | `L1085` z=54,30 mm: Pelezin salta `153,29 → 161,34 mm²` (`+8,05 mm²`, +5,3%) e adiciona **`+8,82 mm²` de área nova sem apoio em 1 camada** (22 componentes; maiores 1,53 / 1,44 / 1,43 mm²). Vitor só faz salto equivalente em `L1097` z=54,90 mm (`+6,25 mm²` novos). Pelezin mantém +~9 mm² extras até `L1161` z=58,10; Vitor reduz em `L1150` z=57,55 |
| Natureza da divergência | OK (informativo) | Imagens das camadas mostram relevo externo do nome (protrusão para fora da parede); **não** forma cavidade fechada nem componente ilha (1 componente conexo por camada) |
| Ilhas / suction cups / resin traps formais (UVtools) | `NAO VERIFICADO` | `UVtoolsCmd` não instalado; `validar_fatiado.py` não lê o magic `0x12FD0107`. Decodificação própria mostra cavidade central aberta (sem ocluir) e 1 componente por camada, mas não substitui a checagem oficial do UVtools |
| Sintoma físico da falha (onde soltou, panqueca na película, etc.) | `NAO VERIFICADO` | Falta descrição/foto do resíduo na mesa e na película; sem isso não é possível fechar se a falha foi na base ou a ~54 mm |
| Causa raiz lacrada | `NAO LACRADA` | Depende do sintoma físico: ver hipóteses abaixo |

---

## 4. Diagnóstico e Próximos Passos

- **Hipótese A — falhou já na base / nada ficou na mesa**: o arquivo **não explica** a diferença Pelezin × Vitor (base, contato e exposição idênticos ao nível de ruído de rasterização). A margem de adesão é baixa (peça oca de 71,2 mm presa por um anel de apenas ~143 mm², sem raft/brim/suporte) e a falha fica dependente de processo: nivelamento/Z=0, mesa oleosa ou contaminada, resina fria/mal misturada, película/detritos, ou variação aleatória. Se a 1ª tentativa deixou resina curada na película e não houve *Tank Clean* + filtragem, a 2ª tentativa repete a falha.
- **Hipótese B — soltou/rompeu por volta de 54,3 mm** (parte inferior de ~54 mm ficou na mesa): único gatilho candidato no arquivo é o relevo do nome do `Pelezin`, com salto de `+8,82 mm²` de área nova sem apoio em uma única camada em z=54,30 mm (maior que qualquer salto do `Vitor`).
- **Segurança antes de nova tentativa**: se houver resina curada na película, fazer *Tank Clean* curto (`10–15 s`, nunca `60 s`) e filtrar a resina; não usar espátula metálica. Conferir nivelamento dos 4 pontos, limpeza da mesa com IPA e temperatura da resina.
- **Ajuste único proposto (aguardando confirmação)**: se falhou na base, aumentar a área de adesão do `Pelezin` com **raft/brim ou suportes** (peça elevada, perfil `Ceramic Grey - PECAS COM SUPORTE (Base 26s)`); se falhou em ~54,3 mm, suportar o relevo do nome ou reorientar levemente para reduzir o salto de seção.
- **Lembrete de perfil CHITUBOX**: `Ceramic Grey - PECAS COM SUPORTE (Base 26s)` para peça sobre raft/suportes; `Ceramic Grey - CHAVEIROS NA MESA (Base 18s)` só para chaveiro chapado a 0° direto na mesa.
