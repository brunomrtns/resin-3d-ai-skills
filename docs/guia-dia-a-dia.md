# Guia do Dia a Dia — Impressão 3D em Resina com Antigravity

Este é o **guia prático (sem jargão)** para usar este projeto do zero até tirar a peça pronta e curada da **ELEGOO Saturn 3 Ultra 12K + Mercury Plus V3.0**, deixando o Antigravity fazer o trabalho pesado por você.

---

## Antes de tudo (só na primeira vez)

1. **Abra a pasta `resin-3d-ai-skills` como workspace no Antigravity.**
   - Fazendo isso, o Antigravity lê automaticamente o `AGENTS.md` e ativa sozinho as 5 skills em `.agents/skills/` — você **não precisa configurar nada extra** nem decorar comandos.
2. **Rode o setup único no PowerShell** (ou peça pro próprio Antigravity rodar):
   ```powershell
   git pull
   .\scripts\setup_env.ps1 -InstallUVtools
   ```
   Isso prepara o Python (`.venv`) e instala o **UVtools** (a trava de segurança que encontra erros antes de imprimir).

---

## Visão Geral da Esteira

```mermaid
flowchart LR
    A["1. Baixar STL"] --> B["2. Validar / Reparar + Preview (Antigravity)"]
    B --> C["3. Inclinar, Ocar, Suportes e Slice (CHITUBOX -> .goo)"]
    C --> D["4. Checar Ilhas e Ventosa (Antigravity + UVtools)"]
    D -->|Erro encontrado| C
    D -->|Aprovado| E["5. Enviar e Imprimir (Saturn 3 Ultra)"]
    E --> F["6. Lavar, Tirar Suportes, Secar e Curar (Mercury Plus V3.0)"]
    F --> G["7. Log Automático / Diagnóstico (Antigravity + foto)"]
```

---

## Passo 0 — Só quando abrir uma resina nova (15 min)

Cada marca/cor de resina precisa de um tempo diferente de luz UV (ex.: `2.3 s`, `2.7 s`, `3.2 s`). Você só faz isso **uma vez por resina**:

1. Baixe um teste gratuito como **XP2 Validation Matrix v2** (rápido, ~12 min) ou **Cones of Calibration**.
2. Fatie no CHITUBOX usando o tempo recomendado na garrafa da resina como chute inicial *(no XP2, use apenas 4 camadas base e 0–2 camadas de transição)*.
3. Imprima, lave, seque, tire uma **foto de perto no celular** e jogue no chat do Antigravity:
   > *"Imprimi esse XP2 usando `C:\Fatiados\xp2.goo` na resina [Marca/Cor] (foto anexa). O que ajusto na exposição?"*
4. O Antigravity lê o tempo direto do `.goo`, analisa a foto e diz exatamente **1 ajuste** (ex.: *"suba de 2.5s para 2.7s"*). Acertou? Salve o perfil no CHITUBOX e use em todas as próximas peças.

---

## Os 6 Passos do Dia a Dia (para qualquer peça)

### Passo 1 — Pegar o arquivo 3D (`.stl` / `.obj`) — *Você*
- Baixe de sites como Cults3D, MyMiniFactory, Thingiverse ou Printables.
- **Dica de ouro para começar sem dor de cabeça**: procure modelos marcados como **"pre-supported"** (já vêm inclinados e com suportes prontos).

---

### Passo 2 — Checar erros, consertar a malha e ver o preview — *100% Antigravity*
Mande no chat do Antigravity:
> *"Valida `C:\Downloads\miniatura.stl` pra Saturn 3 Ultra, vê se tem parte fina demais e gera um preview pra gente ver. Se tiver erro de malha, já repara."*

O que o Antigravity faz sozinho:
- Checa tamanho em mm, se cabe na mesa, quantos **mL de resina** vai gastar e se há **buracos ou erros na malha** (`scripts/validar_stl.py`).
- Avisa se tem detalhes finos demais (`< 1,2 mm`) que podem quebrar ao remover suportes.
- Se o arquivo estiver quebrado, conserta automaticamente (`scripts/reparar_stl.py` ou `scripts/prep_malha_blender.py`) sem sobrescrever o original.
- Gera 2 fotos da peça (`scripts/render_preview.py`) e sugere como inclinar e se vale a pena ocar.

---

### Passo 3 — "Estruturar" e fatiar no CHITUBOX — *Você (guiado pelo Antigravity)*
Abra o `.stl` aprovado no **CHITUBOX** e siga esta ordem:
1. **Inclinar**: gire a peça cerca de **`30°` a `45°`** (evite deixar superfícies grandes chapadas paralelas à tela).
2. **Ocar + Furos (só se a peça for grande/pesada)**:
   - Peças pequenas/miniaturas de RPG: **deixe maciças**.
   - Peças médias/grandes: use **Hollow** (`2,0` a `2,5 mm` de parede) + **Dig Hole** (coloque **pelo menos 2 furos de `3` a `4 mm`** — um perto do início da cavidade voltado para a mesa e outro no lado oposto para escorrer resina).
3. **Suportes**: clique em **Auto-Support** e adicione 2 ou 3 suportes médios/pesados no ponto mais baixo da peça (a primeira ponta que começa a imprimir). *(Se o modelo já veio `pre-supported`, pule esta parte.)*
4. **Fatiar (Slice)**: clique em **Slice** e salve como **`.goo`** (ou `.ctb`).

---

### Passo 4 — Trava de segurança antes de imprimir (UVtools) — *100% Antigravity*
Antes de mandar para a impressora, mande no Antigravity:
> *"Checa `C:\Fatiados\miniatura.goo` no UVtools antes de eu imprimir."*

O Antigravity analisa fatia por fatia (`scripts/validar_fatiado.py`) para procurar:
- **Ilhas (`Island`)**: pedaços curando no ar sem suporte (ficam colados no fundo do tanque e podem quebrar a tela!).
- **Efeito ventosa (`SuctionCup`)**: cavidade fechada criando vácuo que arranca a peça dos suportes.
- **Bolsões (`ResinTrap`)**: resina líquida presa dentro de peça oca.

Se aparecer erro grave, corrija no CHITUBOX (ou no UVtools) e cheque de novo. **Deu verde? Pode imprimir!**

---

### Passo 5 — Mandar para a Saturn 3 Ultra — *Você na impressora*
1. Envie o `.goo` para a impressora:
   - Pelo **Wi-Fi** direto do CHITUBOX (*Network Sending* / ChituManager), **ou**
   - Copiando para um **pendrive USB** e espetando na impressora.
2. **Checklist de 30 segundos antes de apertar Play** *(por segurança física, o Antigravity não aperta Play sozinho)*:
   - [ ] Tanque sem nenhum pedacinho de resina curada solto no fundo *(se tiver, a mesa esmaga e quebra o LCD 12K!)*.
   - [ ] Plataforma de impressão limpa e parafusos bem apertados.
   - [ ] Resina agitada (sem espuma excessiva) e em quantidade suficiente para os mL estimados.
   - [ ] Tampa fechada.

---

### Passo 6 — Lavar, curar e registrar — *Você na Mercury Plus V3.0 + Antigravity*
1. Coloque **luvas nitrílicas** (nunca encoste em resina líquida sem luva).
2. Retire a peça da plataforma e lave na **Mercury Plus V3.0** com o solvente da sua resina (álcool isopropílico ou água, se for *water-washable*).
3. **Remova os suportes ANTES de curar na luz UV** — mergulhar a peça por 15–30 segundos em água morna faz os suportes saírem quase sozinhos sem deixar marcas.
4. Deixe a peça **secar 100%** (peça úmida fica esbranquiçada e frágil ao curar).
5. Cure na luz UV da **Mercury Plus V3.0** (normalmente 2 a 5 minutos; se for oca, garanta lavagem interna com seringa e cura interna antes de tapar furos).
6. **Feche o ciclo no Antigravity** (leva 10 segundos e evita esquecer o que funcionou):
   - Se deu certo:
     > *"Imprimi `C:\Fatiados\miniatura.goo` com resina [Marca/Cor]. Deu bom!"*
   - Se deu falha:
     > *(anexa foto do celular)* *"Imprimi `C:\Fatiados\miniatura.goo` com resina [Marca/Cor], mas soltou dos suportes no meio. O que foi?"*

O Antigravity extrai automaticamente todos os parâmetros do `.goo`, salva o registro em `logs/` e (em caso de falha) indica o ajuste certo para a próxima tentativa.

---

## Cola Rápida de Frases Prontas para o Antigravity

| Situação | O que mandar no chat |
| :--- | :--- |
| **Acabei de baixar um STL** | *"Valida `C:\Downloads\peca.stl` pra Saturn 3 Ultra, vê se tem parte fina e gera preview."* |
| **STL veio com erro / tamanho errado** | *"Repara `C:\Downloads\peca.stl` e deixa com 90 mm de altura."* |
| **Dúvida de como preparar no CHITUBOX** | *"Olhando o preview dessa peça, qual ângulo você sugere e devo ocar ou deixar maciça?"* |
| **Acabei de fatiar (`.goo` / `.ctb`)** | *"Checa `C:\Fatiados\peca.goo` no UVtools pra ver se tem ilha ou suction cup."* |
| **Calibrar resina nova** | *(anexa foto)* *"Imprimi esse XP2/Cones usando `C:\Fatiados\teste.goo`, o que mudo na exposição?"* |
| **Deu falha ou deu certo** | *(anexa foto se falhou)* *"Imprimi `C:\Fatiados\peca.goo` na resina [Marca/Cor]: [deu bom / o que aconteceu]."* |

---

## 5 Cuidados que Evitam 90% dos Prejuízos de Iniciante

1. **Nunca use espátula metálica no filme do tanque**: se ficar resina grudada no fundo após uma falha, use a função **Tank Clean** da impressora (com um pedaço de suporte velho no canto como puxador) e filtre a resina com coador antes de imprimir de novo.
2. **Nunca dê Play com pedaço sólido no tanque**: um fragmento pequeno entre a mesa e o filme pode trincar a tela LCD 12K.
3. **Nunca cure peça molhada de álcool/água**: espere secar completamente antes da luz UV.
4. **Não oque peças pequenas**: só vale a pena ocar peças médias/grandes — e peça oca **sempre** precisa de furos de respiro e drenagem.
5. **Mude uma coisa por vez**: quando calibrar ou corrigir falha, altere apenas 1 parâmetro por teste para saber o que resolveu.
