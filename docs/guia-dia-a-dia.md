# Guia Rápido do Dia a Dia

> **Regra de ouro**: abra sempre a pasta `resin-3d-ai-skills` como **workspace** no Antigravity. Ele carrega tudo sozinho.

## Primeira vez (só uma vez)
```powershell
git pull
.\scripts\setup_env.ps1 -InstallUVtools
```

---

## Fluxo normal (4 passos)

1. **Baixe o STL** *(dica: modelos **"pre-supported"** já vêm prontos para fatiar)*.
2. **Mande pro Antigravity validar/reparar** → ele checa erros, partes finas, conserta a malha e gera preview.
3. **Fatie no CHITUBOX** → incline ~`35°–45°`, coloque *Auto-Support* *(se grande, faça Hollow `2 mm` + 2 furos `3–4 mm`)* e clique **Slice** (`.goo`).
4. **Mande o `.goo` pro Antigravity checar/corrigir no UVtools** → deu verde? Envie pelo Wi-Fi do CHITUBOX (ou pendrive) e imprima.

> **Depois que terminar**: luva nitrílica → lave na Mercury → **tire suportes antes de curar** (água morna facilita) → seque 100% → cure UV (2–5 min).

---

## Frases prontas pro Antigravity (copie e cole)

- **Validar/reparar STL**: *"Valida `C:\Downloads\peca.stl` pra Saturn 3 Ultra, vê se tem parte fina, gera preview e já repara se precisar."*
- **Checar e auto-corrigir `.goo`**: *"Checa `C:\Fatiados\peca.goo` no UVtools e já tenta auto-reparar ilhas se aparecer."*
- **Resina nova**: *"Comprei a resina [Marca/Cor], qual perfil base eu uso?"* *(Use o perfil pronto do CHITUBOX e imprima direto — só calibre se der ruim, usando o teste único do UVtools.)*
- **Deu ruim / terminou**: *(mande foto se falhou)* *"Imprimi `C:\Fatiados\peca.goo` na resina [Marca/Cor]: [deu bom / soltou no meio]."*

---

## 3 regras pra não quebrar a tela LCD

1. **Antes de dar Play**, confira se não há nenhum pedacinho curado no fundo do tanque.
2. **Nunca use espátula metálica no filme** — após falha, rode **Tank Clean** e filtre a resina.
3. **Nunca cure peça molhada** — espere secar totalmente antes da luz UV.
