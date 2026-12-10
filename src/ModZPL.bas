Attribute VB_Name = "ModZPL"
Option Explicit

' ============================================================
' ModZPL - Geracao de etiquetas em ZPL (Zebra Programming Language)
' Gera o codigo ZPL como texto, pronto para envio a uma
' impressora Zebra ou para gravacao em arquivo .zpl
' Formato de etiqueta: 4 x 6 polegadas (101,6 x 152,4 mm)
' Todos os dados utilizados sao simulados / demonstrativos.
' ============================================================

' Largura da etiqueta em pontos (203 dpi): 4 polegadas = 812 pontos
Private Const LARGURA_ETIQUETA As Long = 812
' Altura da etiqueta em pontos (203 dpi): 6 polegadas = 1218 pontos
Private Const ALTURA_ETIQUETA As Long = 1218

' ------------------------------------------------------------
' Remove ou substitui caracteres especiais do ZPL.
' Os caracteres ^, ~ e \ tem funcao de controle no ZPL e
' nao podem aparecer no meio de um campo de dados.
' ------------------------------------------------------------
Public Function EscaparZPL(ByVal texto As String) As String
    Dim resultado As String
    resultado = texto
    resultado = Replace(resultado, "^", " ")
    resultado = Replace(resultado, "~", " ")
    resultado = Replace(resultado, "\", "/")
    resultado = Replace(resultado, vbCr, " ")
    resultado = Replace(resultado, vbLf, " ")
    EscaparZPL = Trim(resultado)
End Function

' ------------------------------------------------------------
' Monta o cabecalho de uma etiqueta ZPL.
' ------------------------------------------------------------
Private Function CabecalhoZPL() As String
    CabecalhoZPL = "^XA" & vbCrLf & _
                   "^PW" & CStr(LARGURA_ETIQUETA) & vbCrLf & _
                   "^LL" & CStr(ALTURA_ETIQUETA) & vbCrLf & _
                   "^LH0,0" & vbCrLf
End Function

' ------------------------------------------------------------
' Monta o rodape de uma etiqueta ZPL.
' ------------------------------------------------------------
Private Function RodapeZPL() As String
    RodapeZPL = "^XZ" & vbCrLf
End Function

' ------------------------------------------------------------
' Gera uma etiqueta de expedicao com OLPN.
' Parametros:
'   olpn         - Codigo OLPN (licence plate) do volume
'   pedido       - Numero do pedido
'   destinatario - Nome do destinatario
'   peso         - Peso do volume em kg (texto, ex.: "12,5")
'   volumes      - Volumes do pedido (texto, ex.: "1 de 3")
' Retorna o codigo ZPL completo da etiqueta.
' ------------------------------------------------------------
Public Function GerarEtiquetaExpedicao(ByVal olpn As String, _
                                       ByVal pedido As String, _
                                       ByVal destinatario As String, _
                                       ByVal peso As String, _
                                       ByVal volumes As String) As String
    Dim zpl As String

    zpl = CabecalhoZPL()
    zpl = zpl & "^CF0,60" & vbCrLf
    zpl = zpl & "^FO40,40^FDExpedicao^FS" & vbCrLf
    zpl = zpl & "^CF0,40" & vbCrLf
    zpl = zpl & "^FO40,120^FDPedido: " & EscaparZPL(pedido) & "^FS" & vbCrLf
    zpl = zpl & "^FO40,180^FD" & EscaparZPL(destinatario) & "^FS" & vbCrLf
    zpl = zpl & "^FO40,240^FDPeso: " & EscaparZPL(peso) & " kg^FS" & vbCrLf
    zpl = zpl & "^FO40,300^FDVolumes: " & EscaparZPL(volumes) & "^FS" & vbCrLf
    zpl = zpl & "^BY3,3,120" & vbCrLf
    zpl = zpl & "^FO40,420^BCN,120,Y,N,N^FD" & EscaparZPL(olpn) & "^FS" & vbCrLf
    zpl = zpl & "^CF0,40" & vbCrLf
    zpl = zpl & "^FO40,580^FDOLPN: " & EscaparZPL(olpn) & "^FS" & vbCrLf
    zpl = zpl & RodapeZPL()

    GerarEtiquetaExpedicao = zpl
End Function

' ------------------------------------------------------------
' Gera uma etiqueta de produto com SKU e descricao.
' Parametros:
'   sku         - Codigo SKU do produto
'   descricao   - Descricao do produto
'   quantidade  - Quantidade na embalagem
' Retorna o codigo ZPL completo da etiqueta.
' ------------------------------------------------------------
Public Function GerarEtiquetaProduto(ByVal sku As String, _
                                     ByVal descricao As String, _
                                     ByVal quantidade As String) As String
    Dim zpl As String

    zpl = CabecalhoZPL()
    zpl = zpl & "^CF0,60" & vbCrLf
    zpl = zpl & "^FO40,40^FDProduto^FS" & vbCrLf
    zpl = zpl & "^CF0,40" & vbCrLf
    zpl = zpl & "^FO40,120^FDSKU: " & EscaparZPL(sku) & "^FS" & vbCrLf
    zpl = zpl & "^FO40,180^FB720,3,0,L,0^FD" & EscaparZPL(descricao) & "^FS" & vbCrLf
    zpl = zpl & "^FO40,330^FDQuantidade: " & EscaparZPL(quantidade) & "^FS" & vbCrLf
    zpl = zpl & "^BY3,3,120" & vbCrLf
    zpl = zpl & "^FO40,420^BCN,120,Y,N,N^FD" & EscaparZPL(sku) & "^FS" & vbCrLf
    zpl = zpl & "^CF0,40" & vbCrLf
    zpl = zpl & "^FO40,580^FDSKU: " & EscaparZPL(sku) & "^FS" & vbCrLf
    zpl = zpl & RodapeZPL()

    GerarEtiquetaProduto = zpl
End Function

' ------------------------------------------------------------
' Gera uma etiqueta de palete com codigo SSCC.
' Parametros:
'   sscc       - Codigo SSCC do palete
'   quantidade - Quantidade total de unidades no palete
'   endereco   - Endereco de armazenagem (ex.: "A01-B02-C03")
' Retorna o codigo ZPL completo da etiqueta.
' ------------------------------------------------------------
Public Function GerarEtiquetaPalete(ByVal sscc As String, _
                                    ByVal quantidade As String, _
                                    ByVal endereco As String) As String
    Dim zpl As String

    zpl = CabecalhoZPL()
    zpl = zpl & "^CF0,60" & vbCrLf
    zpl = zpl & "^FO40,40^FDPalete^FS" & vbCrLf
    zpl = zpl & "^CF0,40" & vbCrLf
    zpl = zpl & "^FO40,120^FDQuantidade: " & EscaparZPL(quantidade) & " un^FS" & vbCrLf
    zpl = zpl & "^FO40,180^FDEndereco: " & EscaparZPL(endereco) & "^FS" & vbCrLf
    zpl = zpl & "^BY3,3,120" & vbCrLf
    zpl = zpl & "^FO40,300^BCN,120,Y,N,N^FD" & EscaparZPL(sscc) & "^FS" & vbCrLf
    zpl = zpl & "^CF0,40" & vbCrLf
    zpl = zpl & "^FO40,460^FDSSCC: " & EscaparZPL(sscc) & "^FS" & vbCrLf
    zpl = zpl & RodapeZPL()

    GerarEtiquetaPalete = zpl
End Function
