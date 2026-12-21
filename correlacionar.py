"""Correlacione eventos sintéticos de autenticação em um arquivo JSONL local."""

import argparse
from collections import defaultdict, deque
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import ipaddress
import json
from pathlib import Path

LIMIAR = 5
JANELA = timedelta(minutes=10)
CAMPOS = ("id", "ts", "host", "conta", "origem", "resultado")


@dataclass(frozen=True)
class Evento:
    id: str
    instante: datetime
    host: str
    conta: str
    origem: str
    resultado: str

    @property
    def chave(self):
        return self.host, self.conta, self.origem


def ler_eventos(caminho):
    eventos = []
    ids = set()
    with caminho.open(encoding="utf-8") as fonte:
        for numero, linha in enumerate(fonte, 1):
            if not linha.strip():
                continue
            try:
                item = json.loads(linha)
                if not isinstance(item, dict) or any(
                    not isinstance(item.get(campo), str) or not item[campo].strip()
                    for campo in CAMPOS
                ):
                    raise ValueError("campos obrigatórios ausentes ou inválidos")
                if item["id"] in ids:
                    raise ValueError("ID repetido")
                if item["resultado"] not in {"falha", "sucesso"}:
                    raise ValueError("resultado deve ser falha ou sucesso")
                carimbo = item["ts"]
                if carimbo.endswith("Z"):
                    carimbo = carimbo[:-1] + "+00:00"
                instante = datetime.fromisoformat(carimbo)
                if instante.tzinfo is None:
                    raise ValueError("o horário precisa de fuso explícito")
                origem = str(ipaddress.ip_address(item["origem"]))
            except ValueError as erro:
                raise ValueError(f"linha {numero}: {erro}") from erro
            ids.add(item["id"])
            eventos.append(Evento(item["id"], instante.astimezone(timezone.utc),
                                  item["host"], item["conta"], origem, item["resultado"]))
    return sorted(eventos, key=lambda evento: evento.instante)


def correlacionar(eventos):
    falhas = defaultdict(lambda: deque(maxlen=LIMIAR))
    alertas = []
    for evento in eventos:
        if evento.resultado == "falha":
            falhas[evento.chave].append(evento)
            continue
        recentes = [
            falha for falha in falhas.pop(evento.chave, ())
            if evento.instante - falha.instante <= JANELA
        ]
        if len(recentes) == LIMIAR:
            alertas.append({
                "classificacao": "revisar",
                "host": evento.host,
                "conta": evento.conta,
                "origem": evento.origem,
                "primeira_falha_utc": recentes[0].instante.isoformat(),
                "sucesso_utc": evento.instante.isoformat(),
                "evidencias": [falha.id for falha in recentes] + [evento.id],
            })
    return alertas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path, help="Arquivo local JSONL com eventos do laboratório")
    args = parser.parse_args()
    try:
        alertas = correlacionar(ler_eventos(args.arquivo))
    except (OSError, ValueError) as erro:
        parser.exit(2, f"Entrada inválida: {erro}\n")
    print(json.dumps(alertas, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
