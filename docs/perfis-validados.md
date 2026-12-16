# Perfis de Resina Validados na Prática (Banco Vivo)

Tabela consolidada de combinações **realmente testadas e aprovadas** na sua impressora. Consulte este arquivo **antes** de calibrar do zero ou sugerir tempos de exposição.

> **Regras deste arquivo**:
> - **Só entra perfil comprovado em impressão real** (com log em `logs/`). Nunca preencha com estimativas genéricas da internet.
> - **Menor alcance**: registre sempre película (`ACF` / `PFA` / `FEP`) e faixa de temperatura ambiente — trocar película ou imprimir no frio muda a exposição.
> - Se um perfil aprovado começar a falhar com lote novo ou mudança de clima, adicione uma nova linha em vez de apagar o histórico.

---

## Tabela de Perfis Aprovados

| Data | Resina (Marca / Linha / Cor) | Película | Temp. (°C) | Camada (mm) | Base (camadas / s) | Normal (s) | Lift / Wait | Resultado | Log |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| *(aguardando 1ª impressão real)* | — | — | — | — | — | — | — | — | — |

---

## Como Adicionar um Perfil Novo

Assim que uma impressão ou calibração (`Exposure Time Finder`) der bom:
1. Gere o log automático a partir do `.goo`/`.ctb`:
   ```powershell
   .\.venv\Scripts\python.exe scripts\ler_fatiado.py "C:\Fatiados\peca.goo" --gerar-log --resina "Marca Linha Cor" --resultado "Sucesso"
   ```
2. Copie os números exatos do cabeçalho para uma nova linha da tabela acima com link para o log em `logs/`.
