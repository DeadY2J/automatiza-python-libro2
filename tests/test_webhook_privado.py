"""La URL del webhook de Discord es secreta: no debe salir
por pantalla ni en el registro cuando falla el envío."""

import logging
from unittest import mock

import pytest
import requests

import cap13_aviso_discord as cap13d
import cap18_el_mayordomo as cap18
import mision13_alerta_espacio as m13

URL = "https://discord.invalid/api/webhooks/123/SECRETO"


def respuesta_404(*args, **kwargs):
    resp = requests.Response()
    resp.status_code = 404
    resp.reason = "Not Found"
    resp.url = URL
    return resp


def sin_red(*args, **kwargs):
    raise requests.ConnectionError(
        "Max retries exceeded with url: "
        "/api/webhooks/123/SECRETO"
    )


@pytest.mark.parametrize(
    "fallo, tipo",
    [
        (respuesta_404, "HTTPError"),
        (sin_red, "ConnectionError"),
    ],
)
@pytest.mark.parametrize(
    "enviar",
    [
        lambda: cap13d.enviar_aviso_discord("T", "D"),
        lambda: m13.enviar_aviso_discord("Hola"),
        lambda: cap18.notificar_parte("Hola"),
    ],
    ids=["cap13", "mision13", "cap18"],
)
def test_no_se_escribe_la_url(
    taller, monkeypatch, capsys, caplog, enviar, fallo, tipo
):
    monkeypatch.setenv("DISCORD_WEBHOOK_URL", URL)
    with mock.patch("requests.post", fallo), \
            caplog.at_level(logging.DEBUG):
        enviar()
    pantalla = capsys.readouterr()
    todo = pantalla.out + pantalla.err + caplog.text
    assert "SECRETO" not in todo
    assert tipo in todo
