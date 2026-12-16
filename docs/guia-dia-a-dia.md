# Guia do Dia a Dia — Impressão 3D em Resina com Antigravity

Guia prático (sem jargão) para ir do arquivo `.stl` até a peça lavada e curada na **ELEGOO Saturn 3 Ultra 12K + Mercury Plus V3.0**, deixando o Antigravity cuidar da parte chata.

---

## Antes de tudo (só na primeira vez)

1. **Abra a pasta `resin-3d-ai-skills` como workspace no Antigravity.**
   - Ele carrega automaticamente todas as regras (`AGENTS.md`), descobre as skills em `.agents/skills/` e **mantém o projeto atualizado sozinho** no início das sessões (`scripts/sync_repo.ps1`).
2. **Rode o setup único no PowerShell** (ou peça pro próprio Antigravity rodar):
   ```powershell
   .\scripts\setup_env.ps1 -InstallUVtools
   ```
   Instala o ambiente Python (`.venv`) e o **UVtools** (que acha e corrige erros antes de gastar resina).

---

## Mapa Rápido da Esteira

```mermaid
flowchart LR
    A["1. Baixar STL"] --> B["2. Validar / Reparar + Preview (Antigravity)"]
    B --> C["3. Inclinar, Suportes e Slice (CHITUBOX -> .goo)"]
    C --> D["4. Checar e Auto-Reparar Ilhas (Antigravity + UVtools)"]
    D -->|Precisa ajustar| C
    D -->|Aprovado| E["5. Imprimir (Saturn 3 Ultra)"]
    E --> F["6. Lavar, Tirar Suportes e Curar (Mercury Plus V3.0)"]
    F --> G["7. Log / Diagnóstico (Antigravity)"]
```

---

## E quando abrir uma resina nova? (Sem burocracia!)

- **Na maioria dos casos, NÃO precisa calibrar**: abra o **CHITUBOX One**, selecione o **perfil oficial pronto** da sua resina (*Resin Material Alliance* / tabela da ELEGOO Saturn 3 Ultra) e já imprima sua primeira peça direto.
- **Só calibre se a peça falhar ou se você quiser nitidez máxima** — e mesmo assim, faça em **1 única impressão de 10 minutos**:
  1. Abra o **UVtools** → `Tools → Exposure time finder` (ele gera **1 único `.goo`** com 6 a 8 tempos diferentes lado a lado na mesma bandeja, com os segundos gravados em cada bloquinho).
  2. Imprima uma vez só, lave, seque e mande **1 foto única no celular** pro Antigravity:
     > *"Imprimi esse Exposure Time Finder na resina [Marca/Cor] (foto anexa). Qual tempo ficou melhor?"*
  3. Ele te devolve o número exato (ex.: *"Usa `2.6 s`"*). Salve no CHITUBOX e acabou.

---

## Os 6 Passos do Dia a Dia

### 1. Conseguir ou editar o arquivo 3D (`.stl` / `.obj` / `.glb`) — *Você ou Antigravity*
- **Baixar pronto**: Cults3D, MyMiniFactory, Thingiverse, Printables ou Sketchfab (inclusive `.glb`).
- **Atalho de ouro**: modelos marcados como **"pre-supported"** já vêm inclinados e com suportes prontos (pula quase todo o passo 3).
- **Cortar, criar base ou customizar no Blender (opcional)**: conecte o Blender MCP ([`mcps/blender-mcp-setup.md`](../mcps/blender-mcp-setup.md)) e peça na skill `modelar-e-editar-blender`.

### 2. Checar erros, reparar a malha e ver o preview — *100% Antigravity*
Mande no chat:
> *"Valida `C:\Downloads\miniatura.stl` pra Saturn 3 Ultra, vê se tem parte fina e gera preview. Se tiver erro de malha, já repara."*

O Antigravity faz tudo sozinho:
- Confere dimensões em mm, volume estimado de **resina (mL)**, se cabe na mesa e se há buracos na malha (`validar_stl.py`).
- Avisa se existem partes finas demais (`< 1,2 mm`) que podem quebrar ao tirar suportes.
- Se houver erro de malha, conserta automaticamente sem alterar o arquivo original (`reparar_stl.py` / `prep_malha_blender.py`).
- Gera 2 imagens da peça (`render_preview.py`) para te dizer o melhor ângulo e se vale a pena ocar.

### 3. Preparar e fatiar no CHITUBOX — *Você (guiado pelo Antigravity)*
Abra o `.stl` aprovado no **CHITUBOX**:
1. **Inclinar**: gire `30°` a `45°` (evite grandes faces planas paralelas à tela).
2. **Ocar + Furos (só em peças médias/grandes)**:
   - Peças pequenas/miniaturas de RPG → **deixe maciças**.
   - Peças grandes/pesadas → **Hollow** (`2,0–2,5 mm`) + **Dig Hole** (mínimo **2 furos de `3–4 mm`**, um perto do lado da mesa para respiro e outro no lado oposto para escorrer resina).
3. **Suportes**: clique em **Auto-Support** e reforce o ponto mais baixo da peça com 2–3 suportes médios/pesados. *(Pule se o modelo já for `pre-supported`.)*
4. **Fatiar**: clique em **Slice** e salve como **`.goo`** (ou `.ctb`).

### 4. Trava de segurança + auto-reparo (UVtools) — *100% Antigravity*
Antes de imprimir, mande no chat:
> *"Checa `C:\Fatiados\miniatura.goo` no UVtools e já tenta auto-reparar se aparecer ilha."*

O Antigravity varre camada por camada (`validar_fatiado.py --auto-repair`):
- Procura **ilhas soltas** (pedaços no ar sem suporte), **efeito ventosa** (*suction cup*) e **bolsões de resina**.
- Se forem ilhas pequenas/médias, ele já gera `miniatura_reparado.goo` corrigido automaticamente (sem precisar voltar pro CHITUBOX!).
- Só pede pra você voltar no CHITUBOX se houver problema estrutural grande (ex.: ventosa sem furo ou peça inteira sem suporte).

### 5. Imprimir na Saturn 3 Ultra — *Você na impressora*
Envie o `.goo` aprovado via **Wi-Fi direto do CHITUBOX** (*Network Sending*) ou por **pendrive USB**.

**Checklist de 30 segundos antes de apertar Play:**
- [ ] Tanque sem nenhum pedacinho sólido de resina curada no fundo *(evita trincar a tela LCD 12K)*.
- [ ] Plataforma de impressão limpa e parafusos bem apertados.
- [ ] Resina agitada (sem espuma excessiva) e em quantidade suficiente para os mL estimados.
- [ ] Tampa fechada.

### 6. Lavar, curar e fechar o ciclo — *Mercury Plus V3.0 + Antigravity*
1. Coloque **luvas nitrílicas** (nunca encoste em resina líquida com a mão limpa).
2. Lave a peça na **Mercury Plus V3.0** (álcool isopropílico ou água, conforme a resina).
3. **Tire os suportes ANTES de curar na luz UV** — 20 segundos em água morna deixam os suportes macios e eles saem quase sem marcas.
4. Deixe **secar 100%** (peça úmida fica esbranquiçada e frágil ao curar).
5. Cure na luz UV da **Mercury Plus V3.0** (2 a 5 min).
6. **Se deu bom ou falhou**, avise o Antigravity (ele puxa todos os parâmetros direto do `.goo` e salva o histórico em `logs/`):
   > *"Imprimi `C:\Fatiados\miniatura.goo` na resina [Marca/Cor]: deu bom!"*
   > *(ou, com foto)*: *"Soltou dos suportes no meio, o que foi?"*

---

## Cola Rápida — Frases Prontas pro Antigravity

| Situação | Copie e cole no chat |
| :--- | :--- |
| **Acabei de baixar um STL** | *"Valida `C:\Downloads\peca.stl` pra Saturn 3 Ultra, vê se tem parte fina e gera preview em 4 ângulos."* |
| **STL com erro ou fora de escala** | *"Repara `C:\Downloads\peca.stl` e deixa com 90 mm de altura."* |
| **Cortar peça grande / fazer base / engrossar parte fina** | *"Corta `C:\Downloads\estatua.stl` em 2 partes com pino de encaixe (folga 0,25 mm) no Blender e valida os STLs."* |
| **Dúvida de como orientar/ocar** | *"Olhando o preview de 4 ângulos dessa peça, qual inclinação você sugere e devo ocar ou deixar maciça?"* |
| **Acabei de fatiar (`.goo` / `.ctb`)** | *"Checa `C:\Fatiados\peca.goo` no UVtools e já auto-repara ilhas se tiver."* |
| **Resina nova** | *"Comprei a resina [Marca/Cor], qual perfil pronto eu uso?"* |
| **Imprimi (sucesso ou falha)** | *(mande foto se falhou)* *"Imprimi `C:\Fatiados\peca.goo` na resina [Marca/Cor]: [deu bom / o que aconteceu]."* |

---

## 5 Cuidados que Evitam 90% dos Prejuízos

1. **Nunca use espátula metálica no filme do tanque**: se sobrar resina colada no fundo após falha, rode **Tank Clean** (usando um suporte velho no canto como puxador) e filtre a resina com coador.
2. **Nunca dê Play com detrito sólido no tanque**: um pedacinho duro esmagado pela mesa pode quebrar o LCD 12K.
3. **Nunca cure peça molhada**: espere secar completamente antes da luz UV.
4. **Não oque peças pequenas**: só oque peças médias/grandes — e peça oca **sempre** precisa de 2 furos (respiro + drenagem).
5. **Mude uma coisa por vez**: quando ajustar exposição ou suportes após falha, mexa em 1 variável por rodada.
