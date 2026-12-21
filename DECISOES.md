# Por que um alerta precisa de contexto

O cenário é um portal fictício. Uma sequência de falhas seguida de sucesso merece revisão, mas o log sozinho não informa se era o usuário legítimo, um equipamento compartilhado ou outra pessoa.

**O que agrupar.** Usei host, conta e IP de origem. Se eu agrupasse apenas por IP, misturaria contas diferentes atrás de um mesmo ponto de saída. Se agrupasse só por conta, confundiria eventos vindos de outras origens. O agrupamento escolhido também pode deixar de observar eventos distribuídos entre IPs, uma limitação importante da regra.

**Por que olhar a janela.** Cinco falhas em dez minutos dão ao exercício um critério que pode ser reproduzido e questionado. A janela e o limiar são parâmetros didáticos. O horário é normalizado para UTC antes da comparação e o alerta conserva os IDs consultáveis.

**O que encaminhar.** Atribuo o estado “revisar”, registro a hipótese e anoto a fonte que falta. Em um SOC real, confirmaria o contexto com MFA, dispositivo, manutenção e procedimento de escalonamento. No exercício, os arquivos são sintéticos e locais.

## Como apresentar

“Eu queria praticar a diferença entre gerar um alerta e concluir um incidente. Contextualizei a regra por host, conta e origem e preservei os IDs dos eventos. Na amostra, um caso alertou e a outra conta ficou abaixo do limiar. Meu próximo passo seria buscar uma segunda fonte antes de confirmar a hipótese.”
