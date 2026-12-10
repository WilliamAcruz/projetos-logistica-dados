#!/usr/bin/env python3
"""Gera os dois apps Power Apps (canvas) em formato de origem e empacota com pac.

Uso: python3 build.py
Saida: conferencia-recebimento.msapp e apontamento-produtividade.msapp
Base: modelo de origem valido (Dataverse-Admin, formato 0.30) adaptado.
"""
import json
import os
import shutil
import subprocess
import uuid

from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = "/tmp/dva/test030"
DOTNET = os.path.expanduser("~/.dotnet10/dotnet")
PAC_DLL = os.path.expanduser("~/workspace/.tools/pac/pac.dll")

NAVY = "RGBA(11, 31, 58, 1)"
TEAL = "RGBA(14, 154, 139, 1)"
AMBER = "RGBA(245, 166, 35, 1)"
RED = "RGBA(228, 87, 46, 1)"
GRAY = "RGBA(91, 107, 127, 1)"
LIGHT = "RGBA(244, 247, 250, 1)"
WHITE = "RGBA(255, 255, 255, 1)"
BORDER = "RGBA(166, 166, 166, 1)"
DARK = "RGBA(51, 51, 51, 1)"
FAINT = "RGBA(0, 0, 0, 0)"

W, H = 1366, 768


# ---------------------------------------------------------------------------
# Renderizacao YAML
# ---------------------------------------------------------------------------
def ctrl(name, ctype, props, children=None, indent=4):
    pad = " " * indent
    out = [f"{pad}{name} As {ctype}:"]
    for k, v in props.items():
        v = str(v)
        if "\n" in v or ": " in v:
            # Bloco literal: evita que ": " dentro da formula quebre o YAML
            out.append(f"{pad}    {k}: |-")
            for line in v.split("\n"):
                out.append(f"{pad}        {line}")
        else:
            out.append(f"{pad}    {k}: {v}")
    for ch in children or []:
        out.append(ctrl(*ch, indent=indent + 4))
    return "\n".join(out)


def assign_zindex(children):
    """Atribui ZIndex sequencial a todos os controles (inclusive de galeria)."""
    counter = [0]

    def walk(items):
        for item in items:
            counter[0] += 1
            item[2]["ZIndex"] = f"={counter[0]}"
            if len(item) > 3 and item[3]:
                walk(item[3])

    walk(children)


def screen(name, children):
    assign_zindex(children)
    lines = [f"\"'{name}' As screen\":"]
    lines.append(f"    Fill: ={LIGHT}")
    lines.append(f"    LoadingSpinnerColor: ={TEAL}")
    for ch in children:
        lines.append(ctrl(*ch, indent=4))
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Controles
# ---------------------------------------------------------------------------
_header_counter = [0]


def header(title, back_to=None):
    _header_counter[0] += 1
    sfx = f"_{_header_counter[0]}"
    items = [
        ("rectHeader" + sfx, "rectangle", {
            "BorderColor": f"={FAINT}", "BorderStyle": "=BorderStyle.None",
            "DisabledFill": f"={GRAY}", "Fill": f"={NAVY}",
            "FocusedBorderThickness": "=4", "Height": "=80",
            "HoverFill": f"={NAVY}", "PressedFill": f"={NAVY}",
            "Width": f"={W}", "X": "=0", "Y": "=0",
        }),
        ("lblTitulo" + sfx, "label", {
            "Align": "=Align.Left", "BorderColor": f"={FAINT}",
            "BorderStyle": "=BorderStyle.None", "Color": f"={WHITE}",
            "Fill": f"={FAINT}", "Font": "=Font.'Segoe UI'",
            "FontWeight": "=FontWeight.Bold", "Height": "=48",
            "Size": "=24", "Text": f'="{title}"', "Width": "=900",
            "X": "=40", "Y": "=16",
        }),
    ]
    if back_to:
        items.append(button(
            "btnVoltar" + sfx, "Voltar", 1180, 20, 146, 40,
            f"=Navigate('{back_to}')",
        ))
    return items


def button(name, text, x, y, w, h, onselect, fill=TEAL, size=14):
    return (name, "button", {
        "BorderColor": f"={FAINT}", "BorderStyle": "=BorderStyle.None",
        "Color": f"={WHITE}", "DisabledColor": f"={GRAY}",
        "DisabledFill": f"={LIGHT}", "Fill": f"={fill}",
        "FocusedBorderColor": f"={TEAL}", "Font": "=Font.'Segoe UI'",
        "FontWeight": "=FontWeight.Semibold", "Height": f"={h}",
        "HoverColor": f"={WHITE}", "HoverFill": f"={TEAL}",
        "OnSelect": onselect, "PressedColor": f"={WHITE}",
        "PressedFill": f"={TEAL}", "RadiusBottomLeft": "=8",
        "RadiusBottomRight": "=8", "RadiusTopLeft": "=8",
        "RadiusTopRight": "=8", "Size": f"={size}", "Text": f'="{text}"',
        "Width": f"={w}", "X": f"={x}", "Y": f"={y}",
    })


def label(name, x, y, w, h, text, size=14, color=DARK, bold=False):
    props = {
        "BorderColor": f"={FAINT}", "BorderStyle": "=BorderStyle.None",
        "Color": f"={color}", "Fill": f"={FAINT}",
        "Font": "=Font.'Segoe UI'", "Height": f"={h}",
        "Size": f"={size}", "Text": text, "Width": f"={w}",
        "X": f"={x}", "Y": f"={y}",
    }
    if bold:
        props["FontWeight"] = "=FontWeight.Bold"
    return (name, "label", props)


def textinput(name, x, y, w, h, hint="", default='=""', fmt=None, onchange=None):
    props = {
        "BorderColor": f"={BORDER}", "BorderThickness": "=2",
        "Clear": "=true", "Color": f"={DARK}", "Default": default,
        "DisabledBorderColor": f"={FAINT}", "DisabledColor": f"={GRAY}",
        "DisabledFill": f"={LIGHT}", "FocusedBorderColor": f"={TEAL}",
        "FocusedBorderThickness": "=4", "Font": "=Font.'Segoe UI'",
        "Height": f"={h}", "HintText": f'="{hint}"',
        "HoverBorderColor": f"={TEAL}", "HoverColor": f"={DARK}",
        "HoverFill": f"={WHITE}", "PressedBorderColor": f"={TEAL}",
        "PressedColor": f"={DARK}", "PressedFill": f"={WHITE}",
        "RadiusBottomLeft": "=8", "RadiusBottomRight": "=8",
        "RadiusTopLeft": "=8", "RadiusTopRight": "=8",
        "Size": "=14", "Width": f"={w}", "X": f"={x}", "Y": f"={y}",
    }
    if fmt:
        props["Format"] = f"={fmt}"
    if onchange:
        props["OnChange"] = onchange
    return (name, "text", props)


def dropdown(name, x, y, w, h, items, default):
    return (name, "dropdown", {
        "BorderColor": f"={BORDER}",
        "ChevronBackground": f"={WHITE}",
        "ChevronDisabledBackground": f"={LIGHT}",
        "ChevronDisabledFill": f"={GRAY}",
        "ChevronFill": f"={DARK}",
        "ChevronHoverBackground": f"={LIGHT}",
        "ChevronHoverFill": f"={DARK}",
        "Color": f"={DARK}", "Default": default,
        "DisabledBorderColor": f"={FAINT}", "DisabledColor": f"={GRAY}",
        "DisabledFill": f"={LIGHT}", "Font": "=Font.'Segoe UI'",
        "Height": f"={h}", "HoverBorderColor": f"={TEAL}",
        "HoverColor": f"={DARK}", "HoverFill": f"={LIGHT}",
        "Items": items, "PressedBorderColor": f"={TEAL}",
        "PressedColor": f"={WHITE}", "PressedFill": f"={TEAL}",
        "SelectionFill": f"={TEAL}", "Size": "=14",
        "Width": f"={w}", "X": f"={x}", "Y": f"={y}",
    })


def gallery(name, x, y, w, h, items, template_size, children, onselect=None):
    props = {
        "BorderColor": f"={FAINT}", "Fill": f"={WHITE}",
        "Height": f"={h}", "Items": items,
        "Layout": "=Layout.Vertical", "ShowScrollbar": "=false",
        "TemplateSize": f"={template_size}", "Width": f"={w}",
        "X": f"={x}", "Y": f"={y}",
    }
    if onselect:
        props["OnSelect"] = onselect
    return (name, "gallery.galleryVertical", props, children)


def gal_label(name, x, y, w, h, text, size=14, color=DARK, bold=False):
    props = {
        "BorderColor": f"={FAINT}", "BorderStyle": "=BorderStyle.None",
        "Color": f"={color}", "Fill": f"={FAINT}",
        "Font": "=Font.'Segoe UI'", "Height": f"={h}",
        "OnSelect": "=Select(Parent)",
        "Size": f"={size}", "Text": text, "Width": f"={w}",
        "X": f"={x}", "Y": f"={y}",
    }
    if bold:
        props["FontWeight"] = "=FontWeight.Bold"
    return (name, "label", props)


def gal_textinput(name, x, y, w, h, default, onchange):
    return (name, "text", {
        "BorderColor": f"={BORDER}", "BorderThickness": "=2",
        "Clear": "=false", "Color": f"={DARK}", "Default": default,
        "DisabledBorderColor": f"={FAINT}", "DisabledColor": f"={GRAY}",
        "DisabledFill": f"={LIGHT}", "FocusedBorderColor": f"={TEAL}",
        "FocusedBorderThickness": "=4", "Font": "=Font.'Segoe UI'",
        "Format": "=TextFormat.Number", "Height": f"={h}",
        "HoverBorderColor": f"={TEAL}", "HoverColor": f"={DARK}",
        "HoverFill": f"={WHITE}", "OnChange": onchange,
        "OnSelect": "=Select(Parent)",
        "PressedBorderColor": f"={TEAL}", "PressedColor": f"={DARK}",
        "PressedFill": f"={WHITE}", "RadiusBottomLeft": "=8",
        "RadiusBottomRight": "=8", "RadiusTopLeft": "=8",
        "RadiusTopRight": "=8", "Size": "=14",
        "Width": f"={w}", "X": f"={x}", "Y": f"={y}",
    })


# ---------------------------------------------------------------------------
# Logo
# ---------------------------------------------------------------------------
def make_logo(path):
    img = Image.new("RGB", (256, 256), (11, 31, 58))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([28, 28, 228, 228], radius=24,
                        outline=(43, 187, 173), width=6)
    d.rectangle([78, 96, 178, 126], fill=(255, 255, 255))
    d.rectangle([78, 140, 178, 160], fill=(245, 166, 35))
    d.rectangle([78, 174, 148, 194], fill=(255, 255, 255))
    img.save(path, "JPEG", quality=90)


# ---------------------------------------------------------------------------
# Base do app
# ---------------------------------------------------------------------------
def new_app_src(dst, manifest_name, display_name, description, icon, screens):
    if os.path.exists(dst):
        shutil.rmtree(dst)
    shutil.copytree(TEMPLATE, dst)
    # Remove telas e dados do modelo
    src = os.path.join(dst, "Src")
    for f in os.listdir(src):
        if f.endswith(".fx.yaml") or f == "EditorState":
            p = os.path.join(src, f)
            if os.path.isdir(p):
                shutil.rmtree(p)
            else:
                os.remove(p)
    for sub in ("Entropy",):
        p = os.path.join(dst, sub)
        if os.path.exists(p):
            shutil.rmtree(p)
    # pkgs: manter os modelos de controle (*.xml); remover definicoes
    # do Dataverse e Wadl dos conectores do modelo
    for sub in ("TableDefinitions", "Wadl"):
        p = os.path.join(dst, "pkgs", sub)
        if os.path.exists(p):
            shutil.rmtree(p)
    for f in os.listdir(os.path.join(dst, "DataSources")):
        os.remove(os.path.join(dst, "DataSources", f))
    for f in ("SampleImage.json",):
        p = os.path.join(dst, "Assets", f)
        if os.path.exists(p):
            os.remove(p)
    make_logo(os.path.join(dst, "Assets", "logo.jpg"))
    # Manifesto
    mp = os.path.join(dst, "CanvasManifest.json")
    m = json.load(open(mp))
    m["Properties"]["Id"] = str(uuid.uuid4())
    m["Properties"]["FileID"] = str(uuid.uuid4())
    m["Properties"]["Name"] = manifest_name + ".msapp"
    m["Properties"]["AppDescription"] = description
    m["PublishInfo"]["AppName"] = display_name
    m["PublishInfo"]["BackgroundColor"] = "rgba(11, 31, 58, 1)"
    m["PublishInfo"]["IconName"] = icon
    m["ScreenOrder"] = screens
    json.dump(m, open(mp, "w"), indent=1, ensure_ascii=False)
    # Conexoes vazias
    json.dump({}, open(os.path.join(dst, "Connections",
                                    "Connections.json"), "w"))
    return dst


def write_collection(src_dir, name):
    data = [{
        "IsComponentScoped": False,
        "IsSampleData": False,
        "IsWritable": True,
        "Name": name,
        "Type": "CollectionDataSourceInfo",
    }]
    json.dump(data, open(os.path.join(src_dir, "DataSources",
                                      name + ".json"), "w"),
              indent=1, ensure_ascii=False)


def write_screen(src_dir, name, content):
    with open(os.path.join(src_dir, "Src", name + ".fx.yaml"),
              "w", encoding="utf-8") as f:
        f.write(content)


def write_app_yaml(src_dir, onstart):
    content = "App As appinfo:\n    BackEnabled: =false\n    OnStart: |-\n"
    for line in onstart.strip().split("\n"):
        content += "        " + line + "\n"
    with open(os.path.join(src_dir, "Src", "App.fx.yaml"),
              "w", encoding="utf-8") as f:
        f.write(content)


def pack(src_dir, msapp):
    r = subprocess.run(
        [DOTNET, PAC_DLL, "canvas", "pack", "--sources", src_dir,
         "--msapp", msapp, "--overwrite"],
        capture_output=True, text=True, timeout=300)
    print(r.stdout[-1500:])
    print(r.stderr[-500:])
    return r.returncode == 0 and os.path.exists(msapp)


# ===========================================================================
# APP 1 — Conferencia de Recebimento por ASN
# ===========================================================================
APP1_ONSTART = """=ClearCollect(
    colASN,
    {NumeroASN: "ASN-100234", Fornecedor: "Distribuidora Horizonte", DataPrevista: Date(2026, 12, 10), Status: "Aguardando", Volumes: 12},
    {NumeroASN: "ASN-100235", Fornecedor: "Logistica Sul", DataPrevista: Date(2026, 12, 10), Status: "Em recebimento", Volumes: 8},
    {NumeroASN: "ASN-100236", Fornecedor: "Comercial Alfa", DataPrevista: Date(2026, 12, 11), Status: "Aguardando", Volumes: 20}
);
ClearCollect(
    colItensASN,
    {NumeroASN: "ASN-100234", SKU: "SKU-001", Descricao: "Caixa de papelao 40x30x30", Previsto: 120, Contado: 0},
    {NumeroASN: "ASN-100234", SKU: "SKU-002", Descricao: "Fita adesiva 48mm", Previsto: 50, Contado: 0},
    {NumeroASN: "ASN-100234", SKU: "SKU-003", Descricao: "Palete PBR", Previsto: 12, Contado: 0},
    {NumeroASN: "ASN-100234", SKU: "SKU-004", Descricao: "Filme stretch", Previsto: 30, Contado: 0},
    {NumeroASN: "ASN-100234", SKU: "SKU-005", Descricao: "Etiqueta termica", Previsto: 200, Contado: 0},
    {NumeroASN: "ASN-100235", SKU: "SKU-006", Descricao: "Caixa plastica", Previsto: 40, Contado: 0},
    {NumeroASN: "ASN-100235", SKU: "SKU-007", Descricao: "Cantoneira", Previsto: 60, Contado: 0},
    {NumeroASN: "ASN-100235", SKU: "SKU-008", Descricao: "Sacola plastica", Previsto: 500, Contado: 0},
    {NumeroASN: "ASN-100236", SKU: "SKU-009", Descricao: "Papelao ondulado", Previsto: 80, Contado: 0},
    {NumeroASN: "ASN-100236", SKU: "SKU-010", Descricao: "Cinta plastica", Previsto: 25, Contado: 0}
);
ClearCollect(
    colDivergencias,
    {NumeroASN: "ASN-100234", SKU: "SKU-002", Descricao: "Fita adesiva 48mm", Previsto: 50, Contado: 47, Diferenca: -3}
);
Set(varASNSelecionada, "ASN-100234")"""

APP1_SCREENS = ["Inicio", "Consultar ASN", "Contagem", "Resumo Divergencias"]


def app1_inicio():
    children = header("Conferencia de Recebimento — ASN")
    children += [
        label("lblKpiASN", 40, 110, 400, 30,
              '="ASNs aguardando: " & Text(CountRows(Filter(colASN, Status = "Aguardando")), "0")',
              size=16, bold=True, color=NAVY),
        label("lblKpiDiv", 460, 110, 400, 30,
              '="Divergencias registradas: " & Text(CountRows(colDivergencias), "0")',
              size=16, bold=True, color=NAVY),
        label("lblKpiItens", 880, 110, 440, 30,
              '="Itens previstos na ASN: " & Text(Sum(Filter(colItensASN, NumeroASN = varASNSelecionada), Previsto), "0")',
              size=16, bold=True, color=NAVY),
        button("btnConsultar", "Consultar ASN", 40, 170, 300, 56,
               "=Navigate('Consultar ASN')"),
        button("btnContagem", "Nova contagem", 360, 170, 300, 56,
               "=Navigate('Contagem')"),
        button("btnDivergencias", "Ver divergencias", 680, 170, 300, 56,
               "=Navigate('Resumo Divergencias')"),
        label("lblLista", 40, 250, 700, 30,
              '="ASNs — selecione para consultar"', size=18, bold=True,
              color=NAVY),
        gallery("galASN", 40, 290, 1286, 400, "=colASN", 72, [
            gal_label("lblASNNumero", 16, 8, 220, 28,
                      "=ThisItem.NumeroASN", size=16, bold=True, color=NAVY),
            gal_label("lblASNFornecedor", 250, 8, 420, 28,
                      "=ThisItem.Fornecedor", size=16),
            gal_label("lblASNStatus", 690, 8, 220, 28,
                      "=ThisItem.Status", size=16),
            gal_label("lblASNData", 930, 8, 200, 28,
                      '=Text(ThisItem.DataPrevista, "dd/mm/yyyy")', size=16),
            gal_label("lblASNVolumes", 1150, 8, 120, 28,
                      '="Vol: " & Text(ThisItem.Volumes, "0")', size=16),
        ], onselect="=Set(varASNSelecionada, ThisItem.NumeroASN); Navigate('Consultar ASN')"),
    ]
    return screen("Inicio", children)


def app1_consultar():
    children = header("Consultar ASN", back_to="Inicio")
    children += [
        textinput("txtASN", 40, 110, 300, 48, hint="Numero da ASN",
                  default="=varASNSelecionada"),
        button("btnBuscar", "Buscar", 360, 110, 160, 48,
               "=Set(varASNSelecionada, txtASN.Text)"),
        label("lblItens", 40, 180, 600, 30, '="Itens previstos"',
              size=18, bold=True, color=NAVY),
        gallery("galItens", 40, 220, 1286, 380,
                "=Filter(colItensASN, NumeroASN = varASNSelecionada)", 56, [
            gal_label("lblSKU", 16, 6, 160, 28, "=ThisItem.SKU",
                      size=15, bold=True, color=NAVY),
            gal_label("lblDesc", 190, 6, 520, 28, "=ThisItem.Descricao",
                      size=15),
            gal_label("lblPrev", 730, 6, 220, 28,
                      '="Previsto: " & Text(ThisItem.Previsto, "0")',
                      size=15),
            gal_label("lblCont", 970, 6, 220, 28,
                      '="Contado: " & Text(ThisItem.Contado, "0")',
                      size=15),
        ]),
        button("btnIniciarContagem", "Iniciar contagem", 40, 630, 300, 56,
               "=Navigate('Contagem')"),
    ]
    return screen("Consultar ASN", children)


def app1_contagem():
    children = header("Contagem de itens", back_to="Consultar ASN")
    children += [
        label("lblASNAtual", 40, 110, 800, 30,
              '="ASN: " & varASNSelecionada', size=18, bold=True, color=NAVY),
        gallery("galContagem", 40, 150, 1286, 400,
                "=Filter(colItensASN, NumeroASN = varASNSelecionada)", 64, [
            gal_label("lblSKU2", 16, 8, 150, 28, "=ThisItem.SKU",
                      size=15, bold=True, color=NAVY),
            gal_label("lblDesc2", 180, 8, 420, 28, "=ThisItem.Descricao",
                      size=15),
            gal_label("lblPrev2", 620, 8, 170, 28,
                      '="Previsto: " & Text(ThisItem.Previsto, "0")',
                      size=15),
            gal_textinput("txtContado", 810, 6, 170, 48,
                          '=Text(ThisItem.Contado, "0")',
                          "=Patch(colItensASN, ThisItem, {Contado: Value(Self.Text)})"),
            gal_label("lblUn", 1000, 8, 120, 28, '="unidades"', size=14,
                      color=GRAY),
        ]),
        label("lblTotalContado", 40, 570, 700, 30,
              '="Total contado: " & Text(Sum(Filter(colItensASN, NumeroASN = varASNSelecionada), Contado), "0")',
              size=16, bold=True, color=NAVY),
        button("btnSalvar", "Salvar contagem", 40, 620, 300, 56,
               "=ClearCollect(\n    colDivergencias,\n    Filter(\n        AddColumns(\n            Filter(colItensASN, NumeroASN = varASNSelecionada),\n            \"Diferenca\",\n            Contado - Previsto\n        ),\n        Diferenca <> 0\n    )\n);\nNavigate('Resumo Divergencias')"),
    ]
    return screen("Contagem", children)


def app1_resumo():
    children = header("Resumo de divergencias", back_to="Inicio")
    children += [
        label("lblQtd", 40, 110, 800, 30,
              '="Itens com divergencia: " & Text(CountRows(colDivergencias), "0")',
              size=18, bold=True, color=NAVY),
        gallery("galDivergencias", 40, 150, 1286, 380,
                "=colDivergencias", 64, [
            gal_label("lblSKU3", 16, 8, 150, 28, "=ThisItem.SKU",
                      size=15, bold=True, color=NAVY),
            gal_label("lblDesc3", 180, 8, 380, 28, "=ThisItem.Descricao",
                      size=15),
            gal_label("lblPrev3", 580, 8, 160, 28,
                      '="Previsto: " & Text(ThisItem.Previsto, "0")',
                      size=15),
            gal_label("lblCont3", 760, 8, 160, 28,
                      '="Contado: " & Text(ThisItem.Contado, "0")',
                      size=15),
            gal_label("lblDif", 940, 8, 220, 28,
                      '="Diferenca: " & Text(ThisItem.Diferenca, "+0;-0;0")',
                      size=15, bold=True, color=RED),
            gal_label("lblTipo", 1180, 8, 90, 28,
                      '=If(ThisItem.Diferenca < 0, "Falta", "Sobra")',
                      size=15, bold=True, color=AMBER),
        ]),
        label("lblPassos", 40, 550, 1286, 90,
              '="Proximos passos: 1. Conferir novamente os itens divergentes. 2. Registrar a divergencia no WMS. 3. Acionar o fornecedor quando a falta for confirmada."',
              size=14, color=GRAY),
        button("btnInicio", "Voltar ao inicio", 40, 660, 300, 56,
               "=Navigate('Inicio')"),
    ]
    return screen("Resumo Divergencias", children)


# ===========================================================================
# APP 2 — Apontamento de Produtividade da Expedicao
# ===========================================================================
APP2_ONSTART = """=ClearCollect(
    colOperadores,
    {Nome: "Ana Souza"},
    {Nome: "Bruno Lima"},
    {Nome: "Carla Mendes"},
    {Nome: "Diego Rocha"}
);
ClearCollect(
    colProcessos,
    {Processo: "Recebimento", MetaUnHora: 110},
    {Processo: "Picking", MetaUnHora: 120},
    {Processo: "Packing", MetaUnHora: 100},
    {Processo: "Expedicao", MetaUnHora: 130},
    {Processo: "Putaway", MetaUnHora: 105}
);
ClearCollect(
    colTurnos,
    {Turno: "Manha"},
    {Turno: "Tarde"},
    {Turno: "Noite"}
);
ClearCollect(
    colApontamentos,
    {Operador: "Ana Souza", Turno: "Manha", Processo: "Picking", Volumes: 1250, Horas: 8, Data: Today()},
    {Operador: "Ana Souza", Turno: "Manha", Processo: "Packing", Volumes: 820, Horas: 8, Data: Today()},
    {Operador: "Bruno Lima", Turno: "Tarde", Processo: "Expedicao", Volumes: 980, Horas: 8, Data: Today()},
    {Operador: "Bruno Lima", Turno: "Tarde", Processo: "Picking", Volumes: 900, Horas: 8, Data: Today()},
    {Operador: "Carla Mendes", Turno: "Manha", Processo: "Recebimento", Volumes: 760, Horas: 8, Data: Today()},
    {Operador: "Carla Mendes", Turno: "Noite", Processo: "Putaway", Volumes: 700, Horas: 8, Data: Today()},
    {Operador: "Diego Rocha", Turno: "Tarde", Processo: "Packing", Volumes: 640, Horas: 8, Data: Today()},
    {Operador: "Diego Rocha", Turno: "Noite", Processo: "Expedicao", Volumes: 1100, Horas: 8, Data: Today()}
)"""

APP2_SCREENS = ["Inicio", "Apontar", "Resumo Diario", "Gargalos"]


def app2_inicio():
    children = header("Apontamento de Produtividade — Expedicao")
    children += [
        label("lblKpiVol", 40, 110, 400, 30,
              '="Volume do dia: " & Text(Sum(colApontamentos, Volumes), "0") & " un"',
              size=16, bold=True, color=NAVY),
        label("lblKpiProd", 460, 110, 420, 30,
              '="Produtividade media: " & Text(Sum(colApontamentos, Volumes) / Sum(colApontamentos, Horas), "0.0") & " un/h"',
              size=16, bold=True, color=NAVY),
        label("lblKpiApont", 900, 110, 380, 30,
              '="Apontamentos hoje: " & Text(CountRows(colApontamentos), "0")',
              size=16, bold=True, color=NAVY),
        button("btnApontar", "Novo apontamento", 40, 170, 300, 56,
               "=Navigate('Apontar')"),
        button("btnResumo", "Resumo do dia", 360, 170, 300, 56,
               "=Navigate('Resumo Diario')"),
        button("btnGargalos", "Gargalos", 680, 170, 300, 56,
               "=Navigate('Gargalos')"),
        label("lblLista2", 40, 250, 700, 30,
              '="Apontamentos de hoje"', size=18, bold=True, color=NAVY),
        gallery("galApontamentosMini", 40, 290, 1286, 400,
                "=colApontamentos", 56, [
            gal_label("lblOp", 16, 6, 220, 28, "=ThisItem.Operador",
                      size=15, bold=True, color=NAVY),
            gal_label("lblTP", 250, 6, 320, 28,
                      "=ThisItem.Turno & \" — \" & ThisItem.Processo",
                      size=15),
            gal_label("lblVol", 590, 6, 180, 28,
                      '="Volumes: " & Text(ThisItem.Volumes, "0")', size=15),
            gal_label("lblProd", 790, 6, 200, 28,
                      '="Prod: " & Text(If(ThisItem.Horas > 0, ThisItem.Volumes / ThisItem.Horas, 0), "0.0") & " un/h"',
                      size=15),
            gal_label("lblMetaMini", 1010, 6, 200, 28,
                      '=If(If(ThisItem.Horas > 0, ThisItem.Volumes / ThisItem.Horas, 0) >= LookUp(colProcessos, Processo = ThisItem.Processo, MetaUnHora), "Meta atingida", "Abaixo da meta")',
                      size=15, bold=True, color=TEAL),
        ]),
    ]
    return screen("Inicio", children)


def app2_apontar():
    children = header("Novo apontamento", back_to="Inicio")
    children += [
        label("lblOperador", 40, 110, 400, 28, '="Operador"',
              size=14, bold=True, color=NAVY),
        dropdown("ddOperador", 40, 140, 400, 48, "=colOperadores.Nome",
                 '="Ana Souza"'),
        label("lblTurno", 480, 110, 240, 28, '="Turno"',
              size=14, bold=True, color=NAVY),
        dropdown("ddTurno", 480, 140, 240, 48, "=colTurnos.Turno",
                 '="Manha"'),
        label("lblProcesso", 760, 110, 400, 28, '="Processo"',
              size=14, bold=True, color=NAVY),
        dropdown("ddProcesso", 760, 140, 400, 48, "=colProcessos.Processo",
                 '="Picking"'),
        label("lblVolumes", 40, 210, 300, 28, '="Volumes produzidos"',
              size=14, bold=True, color=NAVY),
        textinput("txtVolumes", 40, 240, 300, 48, hint="Ex.: 1200",
                  default='=""', fmt="TextFormat.Number"),
        label("lblHoras", 380, 210, 300, 28, '="Horas trabalhadas"',
              size=14, bold=True, color=NAVY),
        textinput("txtHoras", 380, 240, 300, 48, hint="Ex.: 8",
                  default='=""', fmt="TextFormat.Number"),
        label("lblProdCalc", 720, 240, 560, 48,
              '=If(Value(txtHoras.Text) > 0, "Produtividade: " & Text(Value(txtVolumes.Text) / Value(txtHoras.Text), "0.0") & " un/h", "Informe volumes e horas trabalhadas")',
              size=16, bold=True, color=NAVY),
        button("btnRegistrar", "Registrar apontamento", 40, 320, 320, 56,
               "=Collect(\n    colApontamentos,\n    {\n        Operador: ddOperador.Selected.Value,\n        Turno: ddTurno.Selected.Value,\n        Processo: ddProcesso.Selected.Value,\n        Volumes: Value(txtVolumes.Text),\n        Horas: Value(txtHoras.Text),\n        Data: Today()\n    }\n);\nReset(txtVolumes);\nReset(txtHoras);\nNavigate('Resumo Diario')"),
        label("lblMetaProc", 40, 400, 900, 30,
              '="Meta do processo: " & Text(LookUp(colProcessos, Processo = ddProcesso.Selected.Value, MetaUnHora), "0") & " un/h"',
              size=15, color=GRAY),
    ]
    return screen("Apontar", children)


def app2_resumo():
    children = header("Resumo do dia", back_to="Inicio")
    children += [
        label("lblTotais", 40, 110, 1200, 30,
              '="Volume total: " & Text(Sum(colApontamentos, Volumes), "0") & " un   |   Produtividade media: " & Text(Sum(colApontamentos, Volumes) / Sum(colApontamentos, Horas), "0.0") & " un/h"',
              size=16, bold=True, color=NAVY),
        gallery("galApontamentos", 40, 150, 1286, 480,
                "=colApontamentos", 64, [
            gal_label("lblOp2", 16, 8, 220, 28, "=ThisItem.Operador",
                      size=15, bold=True, color=NAVY),
            gal_label("lblTP2", 250, 8, 320, 28,
                      "=ThisItem.Turno & \" — \" & ThisItem.Processo",
                      size=15),
            gal_label("lblVol2", 590, 8, 170, 28,
                      '="Volumes: " & Text(ThisItem.Volumes, "0")', size=15),
            gal_label("lblHor2", 780, 8, 140, 28,
                      '="Horas: " & Text(ThisItem.Horas, "0")', size=15),
            gal_label("lblProd2", 940, 8, 190, 28,
                      '=Text(If(ThisItem.Horas > 0, ThisItem.Volumes / ThisItem.Horas, 0), "0.0") & " un/h"',
                      size=15),
            gal_label("lblMeta2", 1150, 8, 130, 28,
                      '=If(If(ThisItem.Horas > 0, ThisItem.Volumes / ThisItem.Horas, 0) >= LookUp(colProcessos, Processo = ThisItem.Processo, MetaUnHora), "Meta atingida", "Abaixo")',
                      size=15, bold=True, color=TEAL),
        ]),
    ]
    return screen("Resumo Diario", children)


def app2_gargalos():
    items = ("=Filter(\n    AddColumns(\n        Distinct(colApontamentos, Processo),\n"
             "        \"ProdMedia\",\n"
             "        Sum(Filter(colApontamentos, Processo = Result), Volumes) / Sum(Filter(colApontamentos, Processo = Result), Horas),\n"
             "        \"Meta\",\n"
             "        LookUp(colProcessos, Processo = Result, MetaUnHora)\n"
             "    ),\n"
             "    ProdMedia < Meta * 0.85\n)")
    children = header("Gargalos — processos abaixo da meta", back_to="Inicio")
    children += [
        label("lblAlerta", 40, 110, 1286, 40,
              '="Processos com produtividade abaixo de 85% da meta — priorizar apoio e revisao do fluxo."',
              size=16, bold=True, color=RED),
        gallery("galGargalos", 40, 160, 1286, 420, items, 72, [
            gal_label("lblProc", 16, 8, 250, 28, "=ThisItem.Result",
                      size=16, bold=True, color=NAVY),
            gal_label("lblProdMedia", 280, 8, 340, 28,
                      '="Produtividade media: " & Text(ThisItem.ProdMedia, "0.0") & " un/h"',
                      size=15),
            gal_label("lblMetaG", 640, 8, 200, 28,
                      '="Meta: " & Text(ThisItem.Meta, "0") & " un/h"',
                      size=15),
            gal_label("lblAting", 860, 8, 220, 28,
                      '="Atingimento: " & Text(ThisItem.ProdMedia / ThisItem.Meta * 100, "0") & "%"',
                      size=15, bold=True, color=RED),
        ]),
        button("btnInicio2", "Voltar ao inicio", 40, 620, 300, 56,
               "=Navigate('Inicio')"),
    ]
    return screen("Gargalos", children)


# ===========================================================================
# Construcao
# ===========================================================================
def build_app(key, display, description, icon, screens, onstart,
              collections, screen_funcs):
    src_dir = os.path.join(ROOT, key + "-src")
    new_app_src(src_dir, key, display, description, icon, screens)
    write_app_yaml(src_dir, onstart)
    for name, content in screen_funcs:
        write_screen(src_dir, name, content)
    for col in collections:
        write_collection(src_dir, col)
    msapp = os.path.join(ROOT, key + ".msapp")
    ok = pack(src_dir, msapp)
    print(f"[{key}] pack {'OK' if ok else 'FALHOU'} -> {msapp} "
          f"({os.path.getsize(msapp) if os.path.exists(msapp) else 0} bytes)")
    return ok


def main():
    ok1 = build_app(
        "conferencia-recebimento",
        "Conferencia de Recebimento — ASN",
        "App de conferencia de recebimento por ASN: consulta de itens previstos, contagem e resumo de divergencias. Dados simulados para demonstracao.",
        "Box", APP1_SCREENS, APP1_ONSTART,
        ["colASN", "colItensASN", "colDivergencias"],
        [("Inicio", app1_inicio()), ("Consultar ASN", app1_consultar()),
         ("Contagem", app1_contagem()),
         ("Resumo Divergencias", app1_resumo())],
    )
    ok2 = build_app(
        "apontamento-produtividade",
        "Apontamento de Produtividade — Expedicao",
        "App de apontamento de produtividade da expedicao: registro por operador, turno e processo, resumo do dia e triagem de gargalos. Dados simulados para demonstracao.",
        "ChartColumn", APP2_SCREENS, APP2_ONSTART,
        ["colOperadores", "colProcessos", "colTurnos", "colApontamentos"],
        [("Inicio", app2_inicio()), ("Apontar", app2_apontar()),
         ("Resumo Diario", app2_resumo()), ("Gargalos", app2_gargalos())],
    )
    print("RESULTADO:", "app1", ok1, "app2", ok2)


if __name__ == "__main__":
    main()
