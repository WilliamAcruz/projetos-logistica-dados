"""Testes das funções de dados e cálculos do Control Tower."""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from data import (  # noqa: E402
    calcular_atingimento,
    calcular_otif,
    calcular_produtividade,
    calcular_taxa_retrabalho,
    detectar_gargalos,
    gerar_dados,
)


def _df_exemplo() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {
                "data": pd.Timestamp("2026-12-01"),
                "turno": "Manhã",
                "processo": "Picking",
                "planejado": 1000,
                "realizado": 900,
                "horas_trabalhadas": 9.0,
                "retrabalho": 18,
                "pedidos": 100,
                "pedidos_no_prazo": 95,
                "pedidos_completos": 97,
                "pedidos_no_prazo_e_completos": 92,
            },
            {
                "data": pd.Timestamp("2026-12-01"),
                "turno": "Manhã",
                "processo": "Packing",
                "planejado": 1000,
                "realizado": 1000,
                "horas_trabalhadas": 10.0,
                "retrabalho": 10,
                "pedidos": 100,
                "pedidos_no_prazo": 98,
                "pedidos_completos": 99,
                "pedidos_no_prazo_e_completos": 96,
            },
        ]
    )


def test_otif_e_atingimento():
    df = _df_exemplo()
    # OTIF: (92 + 96) / 200 = 94,0%
    assert calcular_otif(df) == 94.0
    # Atingimento: 1900 / 2000 = 95,0%
    assert calcular_atingimento(df) == 95.0


def test_produtividade_e_retrabalho():
    df = _df_exemplo()
    # Produtividade: 1900 unidades / 19 horas = 100,0 un/h
    assert calcular_produtividade(df) == 100.0
    # Retrabalho: 28 / 1900 = 1,47%
    assert calcular_taxa_retrabalho(df) == 1.47


def test_gargalo_detecta_processo_abaixo_da_media():
    df = pd.DataFrame(
        [
            {
                "processo": "Picking",
                "realizado": 500,
                "horas_trabalhadas": 10.0,
            },
            {
                "processo": "Expedição",
                "realizado": 1600,
                "horas_trabalhadas": 10.0,
            },
            {
                "processo": "Recebimento",
                "realizado": 1500,
                "horas_trabalhadas": 10.0,
            },
        ]
    )
    gargalos = detectar_gargalos(df)
    # Média = (50 + 160 + 150) / 3 = 120; 85% = 102; só Picking (50) está abaixo.
    assert list(gargalos["processo"]) == ["Picking"]
    assert gargalos.iloc[0]["produtividade"] == 50.0


def test_gerar_dados_reprodutivel_e_completo():
    df1 = gerar_dados(seed=42, dias=7)
    df2 = gerar_dados(seed=42, dias=7)
    pd.testing.assert_frame_equal(df1, df2)
    # 7 dias x 3 turnos x 5 processos = 105 linhas
    assert len(df1) == 105
    assert set(df1["processo"].unique()) == {
        "Recebimento",
        "Putaway",
        "Picking",
        "Packing",
        "Expedição",
    }
    assert (df1["realizado"] > 0).all()
    assert (df1["pedidos_no_prazo_e_completos"] <= df1["pedidos"]).all()


def test_funcoes_com_dataframe_vazio():
    vazio = pd.DataFrame(
        columns=[
            "pedidos",
            "pedidos_no_prazo_e_completos",
            "realizado",
            "horas_trabalhadas",
            "retrabalho",
            "planejado",
        ]
    )
    assert calcular_otif(vazio) == 0.0
    assert calcular_produtividade(vazio) == 0.0
    assert calcular_taxa_retrabalho(vazio) == 0.0
    assert calcular_atingimento(vazio) == 0.0
