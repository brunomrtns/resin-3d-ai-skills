---
name: evolucao-continua
description: Lei da Evolução Contínua ("Um PR não é demais") e auto-sincronização — mantém a cópia local atualizada com origin/main no início das sessões e abre/atualiza automaticamente um Pull Request em branch dedicada sempre que a sessão descobrir um aprendizado novo, solução de erro, perfil validado, script ou integração útil que ainda não esteja no repositório.
---

# Skill: Evolução Contínua e Auto-Atualização (`evolucao-continua`)

Esta skill garante que o repositório **evolua sozinho com o uso real**, sem depender de o usuário lembrar de atualizar a pasta ou pedir para documentar descobertas novas.

---

## 1. Auto-Sincronização no Início da Sessão

Antes de executar qualquer fluxo de trabalho, rode silenciosamente:

```powershell
.\scripts\sync_repo.ps1
```

O script:
- Só faz `git pull --ff-only origin main` se estiver na `main` com working tree limpo (nunca sobrescreve nada nem trava se estiver offline).
- Se `.venv` não existir ou `pyproject.toml` tiver mudado, atualiza o ambiente Python automaticamente via `.\scripts\setup_env.ps1`.
- Se houve atualização real, avise o usuário em 1 frase curta (*"Atualizei a base com as últimas melhorias antes de começar."*).

---

## 2. Lei: "Um PR (ou commit em PR) não é demais"

### Quando acionar proativamente (sem esperar o usuário pedir)
Sempre que, durante o atendimento de qualquer pedido, surgir algo **reutilizável** que ainda não esteja coberto pelo repositório:
- **Perfil/parâmetro validado**: resina nova ou combinação resina + temperatura + película que imprimiu bem → registrar em `docs/perfis-validados.md` (com link para o log em `logs/`).
- **Regra aprendida em 1 frase**: correção ditada pelo usuário ou erro que não deve se repetir → registrar em `docs/aprendizados.md` seguindo duas travas:
  1. **Menor alcance**: registre exatamente para o escopo comprovado (ex.: *"Resina X abaixo de 20 °C"*), sem generalizar para *"toda resina"*.
  2. **Checagem de reincidência**: antes de adicionar, confira se já existe regra parecida em `docs/aprendizados.md`. Se já existia e o erro se repetiu, sinalize **reincidência** e mova/reforce a regra diretamente na skill correspondente.
- **Nova automação ou integração**: novo script, flag útil, comando descoberto ou melhoria clara em alguma skill/documentação.

### Quando NÃO abrir PR (anti-ruído)
- Não abra PR para dúvidas simples que já estão documentadas nem para execuções rotineiras sem aprendizado novo.

---

## 3. Protocolo Seguro de PR Automático

1. **Resolva primeiro o que o usuário pediu** (a captura de conhecimento não deve atrasar a resposta principal).
2. **Crie uma branch dedicada a partir de `origin/main`** (nunca dê push direto na `main`!):
   ```powershell
   git fetch origin main
   git checkout -b auto/AAAA-MM-DD-<slug-curto> origin/main
   ```
   *(Se já existir um PR aberto sobre o mesmo tema, adicione um novo commit naquela mesma branch em vez de duplicar PRs.)*
3. **Aplique a melhoria** (doc, skill, script ou log sanitizado).
4. **Checklist obrigatório antes do commit**:
   - **Privacidade**: confira `git diff --cached` — **proibido** commitar caminhos pessoais (`C:\Users\<nome>`), `.env`, IPs privados, credenciais, `hardware/ambiente-local.md` ou arquivos 3D pesados (`.stl`/`.goo`/`.ctb`).
   - **Testes**: se alterou qualquer arquivo em `scripts/`, rode `.\.venv\Scripts\python.exe -m pytest -q` e confirme 100% passando.
5. **Commit, push e Pull Request**:
   ```powershell
   git commit -m "<tipo>: <resumo objetivo>"
   git push -u origin <branch>
   gh pr create --base main --head <branch> --title "<título claro>" --body "<o que foi descoberto/resolvido e por que é útil>"
   ```
   *(Se `gh` não estiver autenticado ou o PC estiver offline, mantenha o commit salvo na branch local e avise em 1 linha.)*
6. **Volte imediatamente para a `main`** ao finalizar:
   ```powershell
   git checkout main
   ```
   Isso garante que o `.\scripts\sync_repo.ps1` continue funcionando automaticamente na próxima sessão.
7. **Informe o usuário em 1 linha** no fim da resposta com o link do PR criado/atualizado (ex.: *"Registrei essa solução no PR #X para não perdermos esse aprendizado."*).
