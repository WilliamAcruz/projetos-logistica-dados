Attribute VB_Name = "ModImpressao"
Option Explicit

' ============================================================
' ModImpressao - Envio de ZPL bruto para impressora Zebra
' Utiliza a API Winspool do Windows para enviar o texto ZPL
' diretamente a impressora, sem passar pelo driver de texto.
' Requer: Windows + impressora Zebra instalada (ZPL).
' Nao requer referencias externas alem da API do Windows.
' ============================================================

#If VBA7 Then
    Private Declare PtrSafe Function OpenPrinter Lib "winspool.drv" Alias "OpenPrinterA" _
        (ByVal pPrinterName As String, phPrinter As LongPtr, ByVal pDefault As LongPtr) As Long
    Private Declare PtrSafe Function StartDocPrinter Lib "winspool.drv" Alias "StartDocPrinterA" _
        (ByVal hPrinter As LongPtr, ByVal Level As Long, pDocInfo As DOC_INFO_1) As Long
    Private Declare PtrSafe Function StartPagePrinter Lib "winspool.drv" _
        (ByVal hPrinter As LongPtr) As Long
    Private Declare PtrSafe Function WritePrinter Lib "winspool.drv" _
        (ByVal hPrinter As LongPtr, pBuf As Any, ByVal cbBuf As Long, pcWritten As Long) As Long
    Private Declare PtrSafe Function EndPagePrinter Lib "winspool.drv" _
        (ByVal hPrinter As LongPtr) As Long
    Private Declare PtrSafe Function EndDocPrinter Lib "winspool.drv" _
        (ByVal hPrinter As LongPtr) As Long
    Private Declare PtrSafe Function ClosePrinter Lib "winspool.drv" _
        (ByVal hPrinter As LongPtr) As Long
#Else
    Private Declare Function OpenPrinter Lib "winspool.drv" Alias "OpenPrinterA" _
        (ByVal pPrinterName As String, phPrinter As Long, ByVal pDefault As Long) As Long
    Private Declare Function StartDocPrinter Lib "winspool.drv" Alias "StartDocPrinterA" _
        (ByVal hPrinter As Long, ByVal Level As Long, pDocInfo As DOC_INFO_1) As Long
    Private Declare Function StartPagePrinter Lib "winspool.drv" _
        (ByVal hPrinter As Long) As Long
    Private Declare Function WritePrinter Lib "winspool.drv" _
        (ByVal hPrinter As Long, pBuf As Any, ByVal cbBuf As Long, pcWritten As Long) As Long
    Private Declare Function EndPagePrinter Lib "winspool.drv" _
        (ByVal hPrinter As Long) As Long
    Private Declare Function EndDocPrinter Lib "winspool.drv" _
        (ByVal hPrinter As Long) As Long
    Private Declare Function ClosePrinter Lib "winspool.drv" _
        (ByVal hPrinter As Long) As Long
#End If

Private Type DOC_INFO_1
    pDocName As String
    pOutputFile As String
    pDatatype As String
End Type

' ------------------------------------------------------------
' Envia o codigo ZPL diretamente para a impressora indicada.
' Parametros:
'   nomeImpressora - Nome da impressora Zebra no Windows
'                    (ex.: "ZDesigner ZT230-203dpi ZPL")
'   codigoZPL      - Texto ZPL gerado pelas funcoes do ModZPL
' Retorna True quando o envio foi concluido sem erro.
' ------------------------------------------------------------
Public Function ImprimirZPL(ByVal nomeImpressora As String, _
                            ByVal codigoZPL As String) As Boolean
#If VBA7 Then
    Dim hPrinter As LongPtr
#Else
    Dim hPrinter As Long
#End If
    Dim docInfo As DOC_INFO_1
    Dim idDocumento As Long
    Dim bytesEscritos As Long
    Dim dados() As Byte
    Dim sucesso As Boolean

    sucesso = False

    If Len(Trim(nomeImpressora)) = 0 Then
        MsgBox "Informe o nome da impressora Zebra.", vbExclamation, "Impressao ZPL"
        ImprimirZPL = False
        Exit Function
    End If

    If Len(codigoZPL) = 0 Then
        MsgBox "Nao ha codigo ZPL para imprimir.", vbExclamation, "Impressao ZPL"
        ImprimirZPL = False
        Exit Function
    End If

    ' Converte o texto ZPL para bytes ANSI, formato esperado pela impressora.
    dados = StrConv(codigoZPL, vbFromUnicode)

    If OpenPrinter(nomeImpressora, hPrinter, 0&) = 0 Then
        MsgBox "Nao foi possivel abrir a impressora: " & nomeImpressora, _
               vbCritical, "Impressao ZPL"
        ImprimirZPL = False
        Exit Function
    End If

    docInfo.pDocName = "Etiqueta ZPL"
    docInfo.pOutputFile = vbNullString
    docInfo.pDatatype = "RAW"

    idDocumento = StartDocPrinter(hPrinter, 1, docInfo)

    If idDocumento = 0 Then
        ClosePrinter hPrinter
        MsgBox "Nao foi possivel iniciar o documento na impressora.", _
               vbCritical, "Impressao ZPL"
        ImprimirZPL = False
        Exit Function
    End If

    If StartPagePrinter(hPrinter) <> 0 Then
        If WritePrinter(hPrinter, dados(0), UBound(dados) + 1, bytesEscritos) <> 0 Then
            If bytesEscritos = UBound(dados) + 1 Then
                sucesso = True
            End If
        End If
        EndPagePrinter hPrinter
    End If

    EndDocPrinter hPrinter
    ClosePrinter hPrinter

    If Not sucesso Then
        MsgBox "Falha ao enviar o codigo ZPL para a impressora.", _
               vbCritical, "Impressao ZPL"
    End If

    ImprimirZPL = sucesso
End Function

' ------------------------------------------------------------
' Grava o codigo ZPL em um arquivo de texto (.zpl).
' Parametros:
'   codigoZPL      - Texto ZPL gerado pelas funcoes do ModZPL
'   caminhoArquivo - Caminho completo do arquivo (ex.: "C:\Etiquetas\etiqueta-001.zpl")
' Retorna True quando o arquivo foi gravado sem erro.
' ------------------------------------------------------------
Public Function SalvarZPL(ByVal codigoZPL As String, _
                          ByVal caminhoArquivo As String) As Boolean
    Dim numeroArquivo As Integer

    On Error GoTo TratarErro

    numeroArquivo = FreeFile
    Open caminhoArquivo For Output As #numeroArquivo
    Print #numeroArquivo, codigoZPL;
    Close #numeroArquivo

    SalvarZPL = True
    Exit Function

TratarErro:
    MsgBox "Nao foi possivel gravar o arquivo: " & caminhoArquivo & _
           " (" & Err.Description & ")", vbCritical, "Impressao ZPL"
    SalvarZPL = False
End Function
