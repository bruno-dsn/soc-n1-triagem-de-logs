# SOC N1 · Triagem de autenticação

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
