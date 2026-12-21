from pathlib import Path

import streamlit as st

from correlacionar import correlacionar, ler_eventos

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Cybersecurity · SOC N1", page_icon="🛡️", layout="wide")
st.markdown("""<style>
.block-container{max-width:1120px;padding-top:3.8rem}
h1,h2,h3{letter-spacing:-.03em}
[data-testid=stMetric]{border:1px solid #30515f;border-radius:12px;padding:12px 18px;background:linear-gradient(125deg,#173339,#142433)}
[data-testid=stMetricValue]{color:#70eed2}
[data-testid=stCaptionContainer]{color:#abc7d4}
</style>""",unsafe_allow_html=True)
from datetime import datetime, timedelta
from casos import CASOS, contexto, transicao

st.caption('🟢  AURORA    /    BLUE TEAM     •     AUTENTICAÇÃO     /     SIMULAÇÃO OFFLINE')
st.title('SOC N1 • Triagem de acesso')
caso = st.radio('Contexto de S01', CASOS, horizontal=True)
eventos = ler_eventos(ROOT / 'eventos.jsonl')
alerta = correlacionar(eventos)[0]
ids = alerta['evidencias']
device, conhecido, janela = contexto(caso)
for col, nome, valor in zip(st.columns(4),['Conta','Falhas','Sucesso UTC','Dispositivo'],
                           [alerta['conta'],len(ids)-1,'12:10',device]):
    col.metric(nome,valor)
if conhecido:
    st.info('Conferir mudança  /  CHG-08 • PC-07 em manutenção das 12:00 às 12:30 UTC. Confirme o executor.')
else:
    st.warning('Revisar  /  NB-19 fora do inventário da conta. A origem isolada não confirma intrusão.')
st.subheader('Linha do tempo  ·  03 fev 2027')
st.caption('Portal-lab   /   Registros sintéticos   •   Cinco falhas seguidas de sucesso em até dez minutos')
linhas = [{'ID':e.id,'UTC':e.instante.strftime('%H:%M:%S'),'Conta':e.conta,'Origem':e.origem,
           'Resultado':e.resultado,'Dispositivo':device if e.id=='S01' else '—'} for e in eventos]
provas = [r for r in linhas if r['ID'] in ids]
st.dataframe(provas,hide_index=True,width='stretch')
a,b=st.columns(2)
a.markdown('**Hipótese de trabalho**')
a.write('A mudança CHG-08 pode explicar o acesso.' if conhecido else 'Acesso por equipamento não reconhecido ou substituição ainda sem registro.')
b.markdown('**O que falta confirmar**')
b.write('INV-01 associa ana-demo a PC-07. Consulte o responsável pela conta e o registro MFA. Só S01 tem dispositivo informado.')
with st.expander('Explorar todos os eventos'):
    contas=st.multiselect('Filtrar contas',sorted({e.conta for e in eventos}),default=['ana-demo'])
    st.dataframe([r for r in linhas if r['Conta'] in contas],hide_index=True)
st.subheader('Decisão do analista')
if st.session_state.pop('reset'+caso,False):
    st.session_state['d'+caso]='Revisar'
    st.session_state.pop('ok'+caso,None)
decisao=st.radio('Encaminhamento',['Revisar','Escalar','Provável atividade prevista'],horizontal=True,key='d'+caso)
nota=st.text_area('Justificativa • use apenas dados fictícios',key='n'+caso,max_chars=350)
st.caption('Contenção simulada • somente nesta sessão. O relógio avança pelo botão. Estado inicial liberado.')
base=datetime.fromisoformat(alerta['sucesso_utc'])
ss=st.session_state
chave='tempo'+caso
if st.button('Avançar 15 minutos'):
    ss[chave]=ss.get(chave,0)+15
agora=base+timedelta(minutes=ss.get(chave,0))
estado=transicao(ss.get(caso,{}),'Consultar',agora)
st.write(f'Relógio UTC • {agora:%H:%M}')
if estado.get('ativo'):
    if st.button('Reverter'):
        ss[caso]=transicao(estado,'Reverter',agora)
        st.rerun()
elif decisao=='Escalar':
    alvo=st.selectbox('Suspender acesso por 15 minutos',['Conta ana-demo','Dispositivo '+device],key='a'+caso)
    st.write('Impacto previsto • '+('todas as sessões da conta' if alvo.startswith('Conta') else 'somente o dispositivo indicado')+' sem acesso ao portal.')
    ok=st.checkbox('Confirmo a simulação',key='ok'+caso)
    a,b=st.columns(2)
    if a.button('Aplicar',disabled=not (ok and nota.strip())):
        ss[caso]=transicao(estado,'Aplicar',agora,alvo,nota,ok)
        st.rerun()
    if b.button('Cancelar'):
        ss[caso]=transicao(estado,'Cancelar',agora)
        ss['reset'+caso]=True
        st.rerun()
ss[caso]=estado
status=f"{estado['alvo']} suspenso até {estado['fim']} • acesso ao portal interrompido" if estado.get('ativo') else 'Acesso liberado'
st.info(status)
for item in estado['historico']:
    st.text(item)
ficha = [f'# Aurora / Simulação • {caso}',str(agora), 'portal-lab • INV-01 / PC-07 • MFA ausente',
         f'Janela CHG-08: {janela or "sem mudança"}', *map(str,provas),decisao,nota,status,*estado['historico']]
st.download_button('Exportar ficha de incidente','\n\n'.join(ficha),'incidente.md','text/markdown')
