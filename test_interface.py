from streamlit.testing.v1 import AppTest
import unittest

class Interface(unittest.TestCase):
    def test_fluxo(self):
        a=AppTest.from_file('app.py',default_timeout=15).run()
        self.assertFalse(a.exception)
        self.assertEqual(list(a.dataframe[0].value.ID),['F01','F02','F03','F04','F05','S01'])
        a.multiselect[0].set_value(['bruno-demo']).run()
        self.assertEqual(len(a.dataframe[1].value),3)
        a.radio[0].set_value('Manutenção programada').run()
        self.assertIn('CHG-08',a.info[0].value)
        a.radio[0].set_value('Dispositivo novo').run()
        def clicar(nome):
            next(b for b in a.button if b.label==nome).click().run()
            self.assertFalse(a.exception)
        for botao in ('Cancelar','Reverter','Avançar 15 minutos'):
            a.radio[1].set_value('Escalar').run()
            a.text_area[0].set_value('Validar').run()
            self.assertTrue(a.button[1].disabled)
            a.checkbox[0].check().run()
            if botao!='Cancelar':
                clicar('Aplicar')
                self.assertIn('suspenso',a.info[-1].value)
            clicar(botao)
            self.assertEqual(a.info[-1].value,'Acesso liberado')
