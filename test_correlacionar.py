from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from correlacionar import Evento, correlacionar, ler_eventos


class CorrelacaoTest(unittest.TestCase):
    def setUp(self):
        self.t0 = datetime(2027, 2, 3, tzinfo=timezone.utc)

    def evento(self, minuto, resultado="falha", origem="192.0.2.25", conta="ana"):
        return Evento(f"{resultado}-{minuto}", self.t0 + timedelta(minutes=minuto),
                      "portal", conta, origem, resultado)

    def test_normaliza_fuso_e_lista_evidencias(self):
        eventos = ler_eventos(Path(__file__).with_name("eventos.jsonl"))
        [alerta] = correlacionar(eventos)
        self.assertEqual(alerta["evidencias"], ["F01", "F02", "F03", "F04", "F05", "S01"])
        self.assertEqual(alerta["primeira_falha_utc"], "2027-02-03T12:00:00+00:00")

    def test_falha_mais_antiga_fora_da_janela(self):
        falhas = [self.evento(i) for i in range(5)]
        self.assertEqual(correlacionar([*falhas, self.evento(11, "sucesso")]), [])

    def test_origens_e_contas_sao_independentes(self):
        falhas = [self.evento(i) for i in range(5)]
        outros_sucessos = [self.evento(5, "sucesso", origem="192.0.2.26"),
                           self.evento(6, "sucesso", conta="outra")]
        self.assertEqual(correlacionar([*falhas, *outros_sucessos]), [])

    def test_sucesso_limpa_historico(self):
        falhas = [self.evento(i) for i in range(5)]
        sucessos = [self.evento(i, "sucesso") for i in (5, 6)]
        self.assertEqual(len(correlacionar([*falhas, *sucessos])), 1)

    def test_horario_sem_fuso_indica_numero_da_linha(self):
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "sem-fuso.jsonl"
            caminho.write_text(
                '{"id":"E1","ts":"2027-02-03T12:00:00","host":"portal",'
                '"conta":"ana","origem":"192.0.2.25","resultado":"falha"}\n',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "linha 1.*fuso explícito"):
                ler_eventos(caminho)


if __name__ == "__main__":
    unittest.main()
