' Start the bot without a window, from the folder this file is in
Set shell = CreateObject("WScript.Shell")
shell.CurrentDirectory = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
shell.Run "cmd /c python main.py > bot.log 2>&1", 0, False
