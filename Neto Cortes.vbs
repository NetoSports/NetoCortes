' Neto Cortes: abre o estúdio como um programa, sem janela de PowerShell.
'   Duplo clique (ou o atalho da Área de Trabalho): liga o servidor escondido, se precisar, e abre a janela do estúdio.
'   Com o argumento "reiniciar": desliga o servidor que estiver rodando e liga de novo (use depois de atualizações).
'   Com o argumento "desligar": só desliga.
Option Explicit
Dim sh, fso, pasta, url, modo, i
Set sh = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
pasta = fso.GetParentFolderName(WScript.ScriptFullName)
url = "http://localhost:8765"
modo = ""
If WScript.Arguments.Count > 0 Then modo = LCase(WScript.Arguments(0))

Function NoAr()
  Dim x
  NoAr = False
  On Error Resume Next
  Set x = CreateObject("MSXML2.ServerXMLHTTP.6.0")
  x.setTimeouts 1000, 1000, 2000, 2000
  x.Open "GET", url & "/api/canais", False
  x.Send
  If Err.Number = 0 Then
    If x.Status = 200 Then NoAr = True
  End If
  On Error GoTo 0
End Function

Sub Desligar()
  Dim wmi, p
  On Error Resume Next  ' fechar o py.exe fecha o python junto: o segundo já não existe quando chega a vez dele
  Set wmi = GetObject("winmgmts:\\.\root\cimv2")
  For Each p In wmi.ExecQuery("SELECT * FROM Win32_Process WHERE (Name='python.exe' OR Name='py.exe' OR Name='pythonw.exe') AND CommandLine LIKE '%estudio.py%'")
    p.Terminate
    Err.Clear
  Next
  On Error GoTo 0
  WScript.Sleep 800
End Sub

If modo = "reiniciar" Or modo = "desligar" Then Desligar
If modo = "desligar" Then WScript.Quit

If Not NoAr() Then
  sh.CurrentDirectory = pasta
  ' janela 0 = escondida; os programas que o estúdio chama (ffmpeg, Claude) também ficam escondidos
  sh.Run """" & sh.ExpandEnvironmentStrings("%LOCALAPPDATA%") & "\Programs\Python\Launcher\py.exe"" estudio.py --sem-navegador", 0, False
  For i = 1 To 40
    WScript.Sleep 500
    If NoAr() Then Exit For
  Next
  If Not NoAr() Then
    MsgBox "O estúdio não ligou. Abra a pasta " & pasta & " e rode o 'Abrir Estudio.bat' pra ver o erro.", 48, "Neto Cortes"
    WScript.Quit
  End If
End If

' abre como aplicativo (janela própria, sem barra de endereço): Chrome se tiver, senão Edge
Dim chrome, edge
chrome = sh.ExpandEnvironmentStrings("%ProgramFiles%") & "\Google\Chrome\Application\chrome.exe"
edge = sh.ExpandEnvironmentStrings("%ProgramFiles(x86)%") & "\Microsoft\Edge\Application\msedge.exe"
If fso.FileExists(chrome) Then
  sh.Run """" & chrome & """ --app=" & url & " --window-size=1440,900", 1, False
ElseIf fso.FileExists(edge) Then
  sh.Run """" & edge & """ --app=" & url & " --window-size=1440,900", 1, False
Else
  sh.Run url, 1, False
End If
