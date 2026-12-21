# SOC N1 · Triagem de autenticação

**O que muda quando a mesma sequência de logins ocorre durante uma manutenção?** Compare duas leituras de S01 sem alterar as dez linhas originais. O contexto adicional é fictício e aparece apenas no app.

![Seis eventos de autenticação e o dispositivo NB-19](SOC.png)

## Reproduza a decisão

1. Em **Dispositivo novo**, compare o inventário INV-01 (PC-07) com NB-19. F03 está em UTC−3 no arquivo e aparece às 12:03 UTC na tela. Confira os IDs antes de atribuir causa.
2. Em **Manutenção programada**, PC-07 coincide com CHG-08 entre 12:00 e 12:30. O alerta continua válido. Pergunte quem executou a mudança e se o MFA foi confirmado.
3. Para testar o fluxo, volte ao primeiro caso e escolha **Escalar**. Escreva um motivo fictício, selecione conta ou dispositivo e confirme. Cancelar descarta a proposta. Aplicar suspende o acesso ao portal apenas no modelo. Reverta manualmente ou avance o relógio 15 minutos. O registro mostra o retorno ao estado liberado.
4. Exporte a ficha antes de fechar a sessão. Cada hipótese tem relógio e histórico próprios. Não há alterações externas nem coleta de máquinas.

```mermaid
flowchart LR
 A[Eventos UTC] --> B[Regra 5 em 10 min]
 B --> C{Contexto}
 C --> D[NB-19 desconhecido]
 C --> E[PC-07 e CHG-08]
 D --> F[Revisão humana]
 E --> F
 F --> G[Decisão registrada]
```

**Validação local** · Rode `python -m unittest` após instalar as dependências. Oito testes cobrem o correlacionador, os casos e a interface, incluindo motivo obrigatório e retorno ao estado anterior.

[Decisões e triagem](DECISOES.md) · [Roteiro de testes e evidências](TESTES.md)

## Demonstração no Streamlit

O painel executa o correlacionador sobre a amostra sintética, destaca as evidências, permite filtrar a linha do tempo e exporta uma anotação de triagem.

Com Python 3.12, a partir da raiz do repositório:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

No [Streamlit Community Cloud](https://share.streamlit.io/), selecione este repositório, a branch `main` e `app.py` como arquivo principal. Selecione Python 3.12 nas configurações avançadas. O painel funciona sem segredos ou serviços externos.

**Objetivo.** Correlacionar eventos de login de um portal fictício e documentar o que um alerta permite concluir. Os eventos são sintéticos e usam endereços reservados para documentação.

![Fluxo de triagem de eventos locais e revisão humana](diagrama.svg)

## Rode o laboratório

Com **Python 3.10 ou posterior**, abra esta pasta no terminal:

```bash
python3 correlacionar.py eventos.jsonl
python3 -m unittest -v
```

O programa lê [eventos.jsonl](eventos.jsonl), imprime JSON e encerra. Veja a [saída gerada com a amostra](exemplo-alerta.json). Use os IDs do alerta para localizar suas linhas no arquivo. Nenhuma instalação adicional é necessária. Em caso de arquivo inválido, o processo indica a linha e sai com código 2.

## Regra de detecção

| Decisão | Configuração |
| --- | --- |
| Chave | Mesmo host, mesma conta e mesmo IP de origem |
| Condição | Um sucesso precedido por pelo menos cinco falhas pós-último sucesso, em até 10 minutos |
| Tempo | Normalizado para UTC. Empates seguem a ordem da entrada |
| Evidência | IDs das últimas cinco falhas na janela e do sucesso |
| Classificação | Revisar |
| Saída | Alerta local para revisão humana |

Com a amostra, espere **um alerta** com `F01–F05` e `S01`. O segundo sucesso da mesma conta não reaproveita a sequência de falhas. A outra conta tem somente duas falhas, abaixo do limiar. Para praticar a janela, copie a amostra e mova o sucesso `S01` para `12:11:01Z`, e `S02` para `12:12:00Z`. Nenhum dos dois deve alertar. Fuso ausente ou ID repetido é erro de ingestão.

## Registre a triagem

1. **Evidência.** Anote host, conta, horário UTC e IDs correlacionados.
2. **Hipóteses.** Considere erro de senha, serviço legítimo com credencial antiga ou uso indevido da conta.
3. **Confirmação.** Em um ambiente real e autorizado, consulte contexto de MFA, registro de dispositivo, manutenção recente e confirmação com o responsável pelo fluxo da empresa.
4. **Decisão.** Escale conforme o procedimento da equipe se houver evidência adicional. Registre quem revisou e o que está faltando para concluir.

**Exemplo de anotação.** “O portal de laboratório registrou cinco falhas e, em seguida, um sucesso para a mesma conta e origem. O padrão merece revisão. Para confirmar o contexto, eu cruzaria os horários com MFA e histórico do usuário.”

O log vem da aplicação e o IP é um campo de contexto de camada 3. Correlação mostra coincidência sob uma regra. Um IP compartilhado pode representar mais de uma pessoa. Este projeto processa arquivos locais, sem coleta real, bloqueio de contas, ações automatizadas ou conexões de rede.
