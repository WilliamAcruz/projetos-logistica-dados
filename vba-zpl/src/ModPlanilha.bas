Attribute VB_Name = "ModPlanilha"
Option Explicit

' ============================================================
' ModPlanilha - Geracao de etiquetas em lote a partir da planilha
' Le a planilha "Etiquetas" e gera um arquivo .zpl por linha,
' registrando o resultado na planilha "Log".
'
' Colunas da planilha "Etiquetas" (linha 1 = cabecalho):
'   A Tipo         - EXPEDICAO, PRODUTO ou PALETE
'   B OLPN         - Codigo OLPN ou SSCC (expedicao / palete)
'   C Pedido       - Numero do pedido
'   D Destinatario - Nome do destinatario
'   E SKU          - Codigo SKU do produto
'   F Descricao    - Descricao do produto
'   G Quantidade   - Quantidade
'   H Peso         - Peso em kg
'   I Volumes      - Volumes (ex.: "1 de 3")
'   J Endereco     - Endereco de armazenagem (ex.: "A01-B02-C03")
'
' A planilha "Log" recebe uma linha por etiqueta gerada, com
' data/hora, linha de origem, tipo, identificador e status.
' ============================================================

Private Const NOME_PLANILHA_DADOS As String = "Etiquetas"
Private Const NOME_PLANILHA_LOG As String = "Log"

' Colunas da planilha "Etiquetas"
Private Const COL_TIPO As Long = 1
Private Const COL_OLPN As Long = 2
Private Const COL_PEDIDO As Long = 3
Private Const COL_DESTINATARIO As Long = 4
Private Const COL_SKU As Long = 5
Private Const COL_DESCRICAO As Long = 6
Private Const COL_QUANTIDADE As Long = 7
Private Const COL_PESO As Long = 8
Private Const COL_VOLUMES As Long = 9
Private Const COL_ENDERECO As Long = 10

' ------------------------------------------------------------
' Ponto de entrada: gera as etiquetas de todas as linhas
' preenchidas da planilha "Etiquetas".
' Solicita a pasta de destino e grava um arquivo .zpl por linha.
' ------------------------------------------------------------
Public Sub GerarEtiquetasDaPlanilha()
    Dim planilha As Worksheet
    Dim planilhaLog As Worksheet
    Dim pastaDestino As String
    Dim ultimaLinha As Long
    Dim linhaAtual As Long
    Dim tipo As String
    Dim codigoZPL As String
    Dim nomeArquivo As String
    Dim identificador As String
    Dim totalGerado As Long
    Dim totalErros As Long

    On Error GoTo TratarErro

    Set planilha = ThisWorkbook.Worksheets(NOME_PLANILHA_DADOS)
    Set planilhaLog = ObterPlanilhaLog()

    pastaDestino = EscolherPastaDestino()
    If Len(pastaDestino) = 0 Then
        MsgBox "Nenhuma pasta selecionada. A geracao foi cancelada.", _
               vbInformation, "Etiquetas ZPL"
        Exit Sub
    End If

    ultimaLinha = planilha.Cells(planilha.Rows.Count, COL_TIPO).End(xlUp).Row

    If ultimaLinha < 2 Then
        MsgBox "A planilha " & NOME_PLANILHA_DADOS & " nao possui linhas de dados.", _
               vbExclamation, "Etiquetas ZPL"
        Exit Sub
    End If

    totalGerado = 0
    totalErros = 0

    For linhaAtual = 2 To ultimaLinha
        tipo = UCase(Trim(CStr(planilha.Cells(linhaAtual, COL_TIPO).Value)))
        codigoZPL = vbNullString
        identificador = vbNullString

        If Len(tipo) = 0 Then
            GoTo ProximaLinha
        End If

        Select Case tipo
            Case "EXPEDICAO"
                identificador = CStr(planilha.Cells(linhaAtual, COL_OLPN).Value)
                codigoZPL = ModZPL.GerarEtiquetaExpedicao( _
                    CStr(planilha.Cells(linhaAtual, COL_OLPN).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_PEDIDO).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_DESTINATARIO).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_PESO).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_VOLUMES).Value))
            Case "PRODUTO"
                identificador = CStr(planilha.Cells(linhaAtual, COL_SKU).Value)
                codigoZPL = ModZPL.GerarEtiquetaProduto( _
                    CStr(planilha.Cells(linhaAtual, COL_SKU).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_DESCRICAO).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_QUANTIDADE).Value))
            Case "PALETE"
                identificador = CStr(planilha.Cells(linhaAtual, COL_OLPN).Value)
                codigoZPL = ModZPL.GerarEtiquetaPalete( _
                    CStr(planilha.Cells(linhaAtual, COL_OLPN).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_QUANTIDADE).Value), _
                    CStr(planilha.Cells(linhaAtual, COL_ENDERECO).Value))
            Case Else
                RegistrarLog planilhaLog, linhaAtual, tipo, identificador, _
                    "Tipo invalido: " & tipo
                totalErros = totalErros + 1
                GoTo ProximaLinha
        End Select

        nomeArquivo = pastaDestino & "etiqueta-" & _
                      Format(linhaAtual - 1, "000") & "-" & _
                      LCase(tipo) & ".zpl"

        If ModImpressao.SalvarZPL(codigoZPL, nomeArquivo) Then
            RegistrarLog planilhaLog, linhaAtual, tipo, identificador, _
                "Gerada: " & nomeArquivo
            totalGerado = totalGerado + 1
        Else
            RegistrarLog planilhaLog, linhaAtual, tipo, identificador, _
                "Erro ao gravar o arquivo"
            totalErros = totalErros + 1
        End If

ProximaLinha:
    Next linhaAtual

    MsgBox "Geracao concluida." & vbCrLf & _
           "Etiquetas geradas: " & CStr(totalGerado) & vbCrLf & _
           "Erros: " & CStr(totalErros), vbInformation, "Etiquetas ZPL"
    Exit Sub

TratarErro:
    MsgBox "Erro na geracao das etiquetas: " & Err.Description, _
           vbCritical, "Etiquetas ZPL"
End Sub

' ------------------------------------------------------------
' Exibe a janela de selecao de pasta e retorna o caminho
' escolhido, com barra final. Retorna texto vazio se o
' usuario cancelar.
' ------------------------------------------------------------
Private Function EscolherPastaDestino() As String
    Dim dialogo As FileDialog

    Set dialogo = Application.FileDialog(msoFileDialogFolderPicker)
    dialogo.Title = "Escolha a pasta para gravar as etiquetas .zpl"

    If dialogo.Show = -1 Then
        EscolherPastaDestino = dialogo.SelectedItems(1) & Application.PathSeparator
    Else
        EscolherPastaDestino = vbNullString
    End If
End Function

' ------------------------------------------------------------
' Retorna a planilha "Log", criando-a com cabecalho quando
' ainda nao existir no arquivo.
' ------------------------------------------------------------
Private Function ObterPlanilhaLog() As Worksheet
    Dim planilhaLog As Worksheet
    Dim existe As Boolean
    Dim ws As Worksheet

    existe = False
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name = NOME_PLANILHA_LOG Then
            existe = True
            Exit For
        End If
    Next ws

    If existe Then
        Set planilhaLog = ThisWorkbook.Worksheets(NOME_PLANILHA_LOG)
    Else
        Set planilhaLog = ThisWorkbook.Worksheets.Add(After:=ThisWorkbook.Worksheets(ThisWorkbook.Worksheets.Count))
        planilhaLog.Name = NOME_PLANILHA_LOG
        planilhaLog.Cells(1, 1).Value = "Data/Hora"
        planilhaLog.Cells(1, 2).Value = "Linha"
        planilhaLog.Cells(1, 3).Value = "Tipo"
        planilhaLog.Cells(1, 4).Value = "Identificador"
        planilhaLog.Cells(1, 5).Value = "Status"
        planilhaLog.Rows(1).Font.Bold = True
    End If

    Set ObterPlanilhaLog = planilhaLog
End Function

' ------------------------------------------------------------
' Registra uma linha no log de geracao de etiquetas.
' ------------------------------------------------------------
Private Sub RegistrarLog(ByVal planilhaLog As Worksheet, _
                         ByVal linhaOrigem As Long, _
                         ByVal tipo As String, _
                         ByVal identificador As String, _
                         ByVal status As String)
    Dim proximaLinha As Long

    proximaLinha = planilhaLog.Cells(planilhaLog.Rows.Count, 1).End(xlUp).Row + 1
    planilhaLog.Cells(proximaLinha, 1).Value = Now
    planilhaLog.Cells(proximaLinha, 2).Value = linhaOrigem
    planilhaLog.Cells(proximaLinha, 3).Value = tipo
    planilhaLog.Cells(proximaLinha, 4).Value = identificador
    planilhaLog.Cells(proximaLinha, 5).Value = status
End Sub
