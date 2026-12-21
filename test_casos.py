import unittest
from datetime import datetime, timedelta
from casos import CASOS, contexto, transicao

class Teste(unittest.TestCase):
    def test_contexto(self):
        self.assertFalse(contexto(CASOS[0])[1])
        self.assertTrue(contexto(CASOS[1])[1])
        self.assertEqual(contexto(CASOS[1])[2][0],'12:00')

    def test_decisao(self):
        t=datetime(2027,2,3,12,10)
        for nota,ok in [(' ',True),('teste',False)]:
            self.assertFalse(transicao({},'Aplicar',t,'PC',nota,ok).get('ativo'))
        self.assertFalse(transicao({},'Cancelar',t).get('ativo'))
        s=transicao({},'Aplicar',t,'PC','teste',True)
        self.assertTrue(s['ativo'])
        self.assertFalse(transicao(s,'Reverter',t)['ativo'])
        self.assertTrue(transicao(s,'Consultar',t+timedelta(minutes=14))['ativo'])
        self.assertFalse(transicao(s,'Consultar',t+timedelta(minutes=15))['ativo'])
