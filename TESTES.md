# Testes do correlacionador e triagem

A saída da amostra está em [exemplo-alerta.json](exemplo-alerta.json). Para reproduzir, use Python 3.10 ou superior na raiz do repositório.

```bash
python3 correlacionar.py eventos.jsonl
python3 -m unittest -v
```

| Caso | Variação | O que verificar |
| --- | --- | --- |
| S01 | Amostra original | Um alerta com IDs F01–F05 e S01 |
| S02 | Cinco falhas, com a mais antiga fora da janela | Nenhum alerta |
| S03 | Cinco falhas e sucesso de outra origem ou conta | Nenhum alerta |
| S04 | Dois sucessos após as mesmas falhas | Um alerta, sem reutilizar a sequência |
| S05 | Evento com timestamp sem fuso | Erro de ingestão com número da linha |

## Exercício de revisão

Abra a saída gerada e localize o evento F03. O horário original tem deslocamento de fuso. Compare-o com o restante da linha do tempo em UTC. Em seguida, escreva uma nota de triagem com a hipótese, os seis IDs da evidência e uma fonte adicional que ajude a confirmar ou refutar o alerta.

**Registro inicial ilustrativo.** “A amostra tem falhas e sucesso no portal para a mesma conta e origem dentro da janela. Classificação provisória: revisar. Próximas evidências: contexto de MFA e confirmação do dispositivo. Decisão final pendente enquanto esses dados não estiverem disponíveis.”
