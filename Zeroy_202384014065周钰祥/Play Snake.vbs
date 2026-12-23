' Nokia Snake - windowless GitHub-friendly launcher
' Calls tools\launch.ps1. On first run it unpacks runtime.zip.
Option Explicit

Dim fso, shell, base, launcher, command, result

Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

base = fso.GetParentFolderName(WScript.ScriptFullName)
launcher = fso.BuildPath(base, "tools\launch.ps1")

If Not fso.FileExists(launcher) Then
    MsgBox "tools\launch.ps1 was not found in this folder.", 16, "Nokia Snake"
    WScript.Quit 1
End If

command = "powershell.exe -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File """ & launcher & """"

On Error Resume Next
result = shell.Run(command, 0, True)
If Err.Number <> 0 Then
    MsgBox "Could not start the game." & vbCrLf & vbCrLf & _
           "Run Play Snake.bat to see the full error message." & vbCrLf & _
           "Error " & Err.Number & ": " & Err.Description, 16, "Nokia Snake"
    WScript.Quit 1
End If
On Error GoTo 0

If result <> 0 Then
    MsgBox "The game did not start." & vbCrLf & vbCrLf & _
           "Run Play Snake.bat to see the full error message.", 16, "Nokia Snake"
    WScript.Quit result
End If
