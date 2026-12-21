"""Contextos contrafactuais para a mesma janela de eventos sintéticos."""
from datetime import timedelta

CASOS = ('Dispositivo novo', 'Manutenção programada')


def contexto(caso):
    inventario = {'ana-demo':'PC-07'}
    observado = 'NB-19' if caso==CASOS[0] else 'PC-07'
    janela = None if caso==CASOS[0] else ('12:00','12:30','PC-07')
    conhecido = inventario['ana-demo']==observado
    return observado, conhecido, janela


def transicao(estado, acao, agora, alvo='', motivo='', confirmado=False):
    atual = estado.copy()
    historico = list(estado.get('historico',[]))
    if atual.get('ativo') and agora >= atual['fim']:
        historico.append(f"{atual['fim']} • Expirou. Acesso restaurado.")
        atual['ativo'] = False
    if acao=='Aplicar' and not atual.get('ativo') and confirmado and motivo.strip() and alvo:
        atual.update(ativo=True, alvo=alvo, inicio=agora, fim=agora+timedelta(minutes=15))
        historico.append(f"{agora} • Suspensão de {alvo} até {atual['fim']} • {motivo.strip()}")
    elif acao=='Reverter' and atual.get('ativo'):
        atual['ativo'] = False
        historico.append(f'{agora} • Reversão manual. Acesso restaurado.')
    elif acao=='Cancelar':
        historico.append(f'{agora} • Proposta cancelada.')
    atual['historico'] = historico
    return atual
