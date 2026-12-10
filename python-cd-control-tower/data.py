"""Geração de dados simulados e cálculos do Control Tower.

Todos os dados são fictícios e gerados com semente fixa, apenas para
demonstração. Nenhum dado real de empresa é usado aqui.
"""

import numpy as np
import pandas as pd

PROCESSOS = ["Recebimento", "Putaway", "Picking", "Packing", "Expedição"]
TURNOS = ["Manhã", "Tarde", "Noite"]

# Produtividade típica (unidades/hora) por processo, usada só para simular.
_BASE_PRODUTIVIDADE = {
    "Recebimento": 145,
    "Putaway": 110,
    "Picking": 125,
    "Packing": 95,
    "Expedição": 160,
}


def gerar_dados(seed: int = 42, dias: int = 30) -> pd.DataFrame:
    """Gera um DataFrame simulado de operação de CD por dia, turno e processo."""
    rng = np.random.default_rng(seed)
    datas = pd.date_range(end=pd.Timestamp.today().normalize(), periods=dias)
    linhas = []
    for data in datas:
        # Efeito de dia da semana: segunda e sexta com mais volume.
        fator_dia = 1.15 if data.day_of_week in (0, 4) else 1.0
        for turno in TURNOS:
            fator_turno = {"Manhã": 1.0, "Tarde": 0.9, "Noite": 0.55}[turno]
            for processo in PROCESSOS:
                planejado = int(
                    rng.integers(1800, 4200) * fator_dia * fator_turno
                )
                # Atingimento entre 82% e 103%, com Picking e Packing mais instáveis.
                desvio = rng.normal(0.95, 0.07 if processo in ("Picking", "Packing") else 0.04)
                realizado = int(planejado * max(0.78, min(1.05, desvio)))
                horas = realizado / max(
                    1.0, _BASE_PRODUTIVIDADE[processo] * rng.normal(1.0, 0.06)
                )
                retrabalho = int(realizado * rng.uniform(0.005, 0.035))
                pedidos = int(realizado / rng.uniform(2.2, 3.4))
                no_prazo = int(pedidos * rng.uniform(0.90, 0.98))
                completos = int(pedidos * rng.uniform(0.92, 0.99))
                ambos = int(pedidos * rng.uniform(0.86, 0.96))
                linhas.append(
                    {
                        "data": data,
                        "turno": turno,
                        "processo": processo,
                        "planejado": planejado,
                        "realizado": realizado,
                        "horas_trabalhadas": round(horas, 1),
                        "retrabalho": retrabalho,
                        "pedidos": pedidos,
                        "pedidos_no_prazo": no_prazo,
                        "pedidos_completos": completos,
                        "pedidos_no_prazo_e_completos": ambos,
                    }
                )
    return pd.DataFrame(linhas)


def calcular_otif(df: pd.DataFrame) -> float:
    """OTIF (%) = pedidos no prazo e completos / total de pedidos x 100."""
    total = int(df["pedidos"].sum())
    if total == 0:
        return 0.0
    return round(int(df["pedidos_no_prazo_e_completos"].sum()) / total * 100, 1)


def calcular_produtividade(df: pd.DataFrame) -> float:
    """Produtividade (unidades/hora) = unidades realizadas / horas trabalhadas."""
    horas = float(df["horas_trabalhadas"].sum())
    if horas == 0:
        return 0.0
    return round(float(df["realizado"].sum()) / horas, 1)


def calcular_taxa_retrabalho(df: pd.DataFrame) -> float:
    """Taxa de retrabalho (%) = unidades de retrabalho / unidades realizadas x 100."""
    realizado = int(df["realizado"].sum())
    if realizado == 0:
        return 0.0
    return round(int(df["retrabalho"].sum()) / realizado * 100, 2)


def calcular_atingimento(df: pd.DataFrame) -> float:
    """Atingimento do plano (%) = realizado / planejado x 100."""
    planejado = int(df["planejado"].sum())
    if planejado == 0:
        return 0.0
    return round(int(df["realizado"].sum()) / planejado * 100, 1)


def detectar_gargalos(df: pd.DataFrame, limiar: float = 0.85) -> pd.DataFrame:
    """Processos com produtividade abaixo de `limiar` x média dos processos.

    Retorna um DataFrame com processo, produtividade e média, ordenado pela
    menor produtividade. É uma triagem inicial, não prova de causa.
    """
    por_processo = (
        df.groupby("processo")
        .apply(
            lambda g: pd.Series(
                {
                    "produtividade": g["realizado"].sum()
                    / max(1.0, g["horas_trabalhadas"].sum())
                }
            ),
            include_groups=False,
        )
        .reset_index()
    )
    media = por_processo["produtividade"].mean()
    por_processo["media_geral"] = round(media, 1)
    por_processo["produtividade"] = por_processo["produtividade"].round(1)
    gargalos = por_processo[por_processo["produtividade"] < limiar * media]
    return gargalos.sort_values("produtividade").reset_index(drop=True)


def resumo_por_processo(df: pd.DataFrame) -> pd.DataFrame:
    """Agrega planejado, realizado, atingimento e produtividade por processo."""
    agg = df.groupby("processo").agg(
        planejado=("planejado", "sum"),
        realizado=("realizado", "sum"),
        horas_trabalhadas=("horas_trabalhadas", "sum"),
        retrabalho=("retrabalho", "sum"),
    )
    agg["atingimento"] = (agg["realizado"] / agg["planejado"] * 100).round(1)
    agg["produtividade"] = (agg["realizado"] / agg["horas_trabalhadas"]).round(1)
    agg["taxa_retrabalho"] = (agg["retrabalho"] / agg["realizado"] * 100).round(2)
    return agg.reset_index()
