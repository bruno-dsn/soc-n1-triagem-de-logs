from pathlib import Path

import streamlit as st

from correlacionar import correlacionar, ler_eventos

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Cybersecurity · SOC N1", page_icon="🛡️", layout="wide")
from datetime import datetime, timedelta
from casos import CASOS, contexto, transicao

st.markdown("""<style>
.block-container{max-width:1190px;padding:3.2rem 2.8rem 3.3rem}
[data-testid=stHeader]{background:#fff}
[data-testid=stMetric]{border:1px solid #dce3ee;background:#f6f8fc;border-radius:6px;padding:12px 18px}
[data-testid=stMetricValue]{color:#204abc;letter-spacing:-.035em}
[data-testid=stCaptionContainer]{color:#535e72}
[data-testid=stMain] h1{color:white;background:url(data:image/svg+xml;base64,PHN2ZyB2aWV3Qm94PSIwIDAgNDYwIDI3MCIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj48ZGVmcz48bGluZWFyR3JhZGllbnQgaWQ9ImciIHgyPSIwLjgiIHkyPSIxIj48c3RvcCBzdG9wLWNvbG9yPSIjZDVlNmZmIi8+PHN0b3Agb2Zmc2V0PSIuMzUiIHN0b3AtY29sb3I9IiM3NmJhZmYiLz48c3RvcCBvZmZzZXQ9Ii43IiBzdG9wLWNvbG9yPSIjNDc3OWZmIi8+PHN0b3Agb2Zmc2V0PSIxIiBzdG9wLWNvbG9yPSIjZDJmNGZmIi8+PC9saW5lYXJHcmFkaWVudD48L2RlZnM+PGcgZmlsbD0ibm9uZSIgc3Ryb2tlPSJ1cmwoI2cpIiBzdHJva2Utd2lkdGg9IjEuMTUiPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjQ0LjAiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDE5NC4wIDExMC4wKSByb3RhdGUoLTc5LjApIiBvcGFjaXR5PSIwLjUzIi8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNDUuMCIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMTk2LjggMTExLjUpIHJvdGF0ZSgtNzYuNSkiIG9wYWNpdHk9IjAuNTQiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI0NS45IiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgxOTkuNSAxMTMuMSkgcm90YXRlKC03My45KSIgb3BhY2l0eT0iMC41NSIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjQ2LjkiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDIwMi4zIDExNC42KSByb3RhdGUoLTcxLjQpIiBvcGFjaXR5PSIwLjU2Ii8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNDcuOSIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjA1LjEgMTE2LjEpIHJvdGF0ZSgtNjguOSkiIG9wYWNpdHk9IjAuNTciLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI0OC45IiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyMDcuOCAxMTcuNikgcm90YXRlKC02Ni40KSIgb3BhY2l0eT0iMC41OCIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjQ5LjgiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDIxMC42IDExOS4yKSByb3RhdGUoLTYzLjgpIiBvcGFjaXR5PSIwLjU5Ii8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNTAuOCIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjEzLjQgMTIwLjcpIHJvdGF0ZSgtNjEuMykiIG9wYWNpdHk9IjAuNjAiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI1MS44IiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyMTYuMSAxMjIuMikgcm90YXRlKC01OC44KSIgb3BhY2l0eT0iMC42MSIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjUyLjciIHRyYW5zZm9ybT0idHJhbnNsYXRlKDIxOC45IDEyMy44KSByb3RhdGUoLTU2LjIpIiBvcGFjaXR5PSIwLjYzIi8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNTMuNyIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjIxLjYgMTI1LjMpIHJvdGF0ZSgtNTMuNykiIG9wYWNpdHk9IjAuNjQiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI1NC43IiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyMjQuNCAxMjYuOCkgcm90YXRlKC01MS4yKSIgb3BhY2l0eT0iMC42NSIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjU1LjYiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDIyNy4yIDEyOC40KSByb3RhdGUoLTQ4LjYpIiBvcGFjaXR5PSIwLjY2Ii8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNTYuNiIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjI5LjkgMTI5LjkpIHJvdGF0ZSgtNDYuMSkiIG9wYWNpdHk9IjAuNjciLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI1Ny42IiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyMzIuNyAxMzEuNCkgcm90YXRlKC00My42KSIgb3BhY2l0eT0iMC42OCIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjU4LjYiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDIzNS41IDEzMi45KSByb3RhdGUoLTQxLjEpIiBvcGFjaXR5PSIwLjY5Ii8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNTkuNSIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjM4LjIgMTM0LjUpIHJvdGF0ZSgtMzguNSkiIG9wYWNpdHk9IjAuNzAiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI2MC41IiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyNDEuMCAxMzYuMCkgcm90YXRlKC0zNi4wKSIgb3BhY2l0eT0iMC43MSIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjYxLjUiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI0My44IDEzNy41KSByb3RhdGUoLTMzLjUpIiBvcGFjaXR5PSIwLjcyIi8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNjIuNCIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjQ2LjUgMTM5LjEpIHJvdGF0ZSgtMzAuOSkiIG9wYWNpdHk9IjAuNzMiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI2My40IiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyNDkuMyAxNDAuNikgcm90YXRlKC0yOC40KSIgb3BhY2l0eT0iMC43NCIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjY0LjQiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI1Mi4xIDE0Mi4xKSByb3RhdGUoLTI1LjkpIiBvcGFjaXR5PSIwLjc1Ii8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNjUuNCIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjU0LjggMTQzLjYpIHJvdGF0ZSgtMjMuNCkiIG9wYWNpdHk9IjAuNzYiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI2Ni4zIiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyNTcuNiAxNDUuMikgcm90YXRlKC0yMC44KSIgb3BhY2l0eT0iMC43NyIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjY3LjMiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI2MC40IDE0Ni43KSByb3RhdGUoLTE4LjMpIiBvcGFjaXR5PSIwLjc4Ii8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNjguMyIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjYzLjEgMTQ4LjIpIHJvdGF0ZSgtMTUuOCkiIG9wYWNpdHk9IjAuNzkiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI2OS4yIiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyNjUuOSAxNDkuOCkgcm90YXRlKC0xMy4yKSIgb3BhY2l0eT0iMC44MSIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjcwLjIiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI2OC42IDE1MS4zKSByb3RhdGUoLTEwLjcpIiBvcGFjaXR5PSIwLjgyIi8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNzEuMiIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjcxLjQgMTUyLjgpIHJvdGF0ZSgtOC4yKSIgb3BhY2l0eT0iMC44MyIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9IjcyLjEiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI3NC4yIDE1NC40KSByb3RhdGUoLTUuNikiIG9wYWNpdHk9IjAuODQiLz48ZWxsaXBzZSByeD0iMTUzLjUiIHJ5PSI3My4xIiB0cmFuc2Zvcm09InRyYW5zbGF0ZSgyNzYuOSAxNTUuOSkgcm90YXRlKC0zLjEpIiBvcGFjaXR5PSIwLjg1Ii8+PGVsbGlwc2Ugcng9IjE1My41IiByeT0iNzQuMSIgdHJhbnNmb3JtPSJ0cmFuc2xhdGUoMjc5LjcgMTU3LjQpIHJvdGF0ZSgtMC42KSIgb3BhY2l0eT0iMC44NiIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9Ijc1LjEiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI4Mi41IDE1OC45KSByb3RhdGUoMS45KSIgb3BhY2l0eT0iMC44NyIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9Ijc2LjAiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI4NS4yIDE2MC41KSByb3RhdGUoNC41KSIgb3BhY2l0eT0iMC44OCIvPjxlbGxpcHNlIHJ4PSIxNTMuNSIgcnk9Ijc3LjAiIHRyYW5zZm9ybT0idHJhbnNsYXRlKDI4OC4wIDE2Mi4wKSByb3RhdGUoNy4wKSIgb3BhY2l0eT0iMC44OSIvPjwvZz48L3N2Zz4=) right -3% center / auto 124% no-repeat,radial-gradient(ellipse at 84% 110%,#204eb8,transparent 47%),linear-gradient(116deg,#101217,#141e30 60%,#112955);padding:32px 32% 38px 38px;font-size:clamp(34px,3.7vw,48px);letter-spacing:-.045em;line-height:1.07;border-radius:6px;text-wrap:balance}
[data-testid=stMain] h1:before{content:"SOC    /    AUTENTICAÇÃO SIMULADA";color:#d0e2ff;display:block;font:600 12px Arial;letter-spacing:.17em;margin-bottom:19px}
h2,h3{letter-spacing:-.03em}
[data-testid=stDownloadButton] button{background:#345ee5;color:white;border-color:#345ee5}
@media(max-width:850px){.block-container{padding:3.7rem 1rem 2rem}[data-testid=stMain] h1{font-size:30px;padding:24px 18px;background:linear-gradient(110deg,#0c1422,#224c9c)}}
</style>""", unsafe_allow_html=True)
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
