Unicode true
!include MUI2.nsh
!include LogicLib.nsh
!include x64.nsh
!define NAME "Ready or Not 繁體中文模組"
!define PAK "pakchunk99-Mods_ZhHant_P.pak"
!define SUB "ReadyOrNot\Content\Paks"
!define UN "移除繁體中文模組.exe"
!define KEY "Software\Microsoft\Windows\CurrentVersion\Uninstall\ReadyOrNot_ZhHant"
!define BASESIZE "24915900469"
!define VER "1.6"
Name "${NAME}"
Caption "${NAME} ${VER} 安裝程式"
OutFile "ReadyOrNot繁體中文安裝程式.exe"
RequestExecutionLevel user
SetCompressor /SOLID lzma
SetCompressorDictSize 64
BrandingText "非官方玩家模組　版本 ${VER}"
InstallDir "C:\Program Files (x86)\Steam\steamapps\common\Ready Or Not"
VIProductVersion "${VER}.0.0"
VIAddVersionKey /LANG=1028 "ProductName" "${NAME}"
VIAddVersionKey /LANG=1028 "FileDescription" "${NAME} 安裝程式（非官方）"
VIAddVersionKey /LANG=1028 "FileVersion" "${VER}.0.0"
VIAddVersionKey /LANG=1028 "ProductVersion" "${VER}"
VIAddVersionKey /LANG=1028 "LegalCopyright" "非官方玩家模組"
!define MUI_WELCOMEPAGE_TITLE "安裝 ${NAME} ${VER}"
!define MUI_WELCOMEPAGE_TEXT "這會替 Steam 版 Ready or Not 新增「繁體中文」選項，介面和字幕都有，原本的語言全部保留。場景裡大部分的牌子、海報、證物和螢幕也改成中文。$\r$\n$\r$\n安裝前請先關閉遊戲。$\r$\n$\r$\n只會新增一個模組檔和一個移除程式，不修改遊戲原有檔案。滑鼠按鍵、角色和隨機警員的中文名稱，以及場景裡的中文，會套用到所有語言。"
!define MUI_DIRECTORYPAGE_TEXT_TOP "請確認遊戲資料夾。如果不對，按「瀏覽」選到裡面有 ReadyOrNot.exe 的「Ready Or Not」資料夾。$\r$\n$\r$\n（資料夾不正確時，「安裝」按鈕不能按。）"
!define MUI_FINISHPAGE_TEXT_LARGE
!define MUI_FINISHPAGE_TITLE "安裝完成（版本 ${VER}）"
!define MUI_FINISHPAGE_TEXT "接下來：$\r$\n$\r$\n1. 開啟遊戲，進入選項。$\r$\n2.「文字語言」選「繁體中文」。$\r$\n3.「字幕語言」也選「繁體中文」。$\r$\n$\r$\n要移除時：$\r$\n先在遊戲裡切回其他語言，再執行遊戲資料夾裡的$\r$\n「${UN}」。"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "TradChinese"

!macro TryDir D
  ${If} ${FileExists} "${D}\${SUB}\pakchunk0-Windows.pak"
    StrCpy $INSTDIR "${D}"
    Return
  ${EndIf}
!macroend

; 讀 libraryfolders.vdf，$R0 = Steam 資料夾
Function ScanSteam
  ${If} $R0 == ""
    Return
  ${EndIf}
  !insertmacro TryDir "$R0\steamapps\common\Ready Or Not"
  ClearErrors
  FileOpen $0 "$R0\steamapps\libraryfolders.vdf" r
  ${If} ${Errors}
    Return
  ${EndIf}
  ${Do}
    ClearErrors
    FileRead $0 $1
    ${If} ${Errors}
      ${ExitDo}
    ${EndIf}
    ${Do}
      StrCpy $2 $1 1
      ${If} $2 == "$\t"
      ${OrIf} $2 == " "
        StrCpy $1 $1 "" 1
      ${Else}
        ${ExitDo}
      ${EndIf}
    ${Loop}
    StrCpy $2 $1 6
    ${If} $2 == '"path"'
      StrCpy $1 $1 "" 6
      StrCpy $3 ""
      StrCpy $4 0      ; 0=還沒進引號
      ${Do}
        StrCpy $2 $1 1
        ${If} $2 == ""
          ${ExitDo}
        ${EndIf}
        StrCpy $1 $1 "" 1
        ${If} $2 == '"'
          ${If} $4 = 1
            ${ExitDo}
          ${EndIf}
          StrCpy $4 1
        ${ElseIf} $4 = 1
          StrCpy $3 "$3$2"
          StrCpy $5 $1 1
          ${If} $2 == "\"
          ${AndIf} $5 == "\"
            StrCpy $1 $1 "" 1
          ${EndIf}
        ${EndIf}
      ${Loop}
      ${If} ${FileExists} "$3\steamapps\common\Ready Or Not\${SUB}\pakchunk0-Windows.pak"
        FileClose $0
        StrCpy $INSTDIR "$3\steamapps\common\Ready Or Not"
        Return
      ${EndIf}
    ${EndIf}
  ${Loop}
  FileClose $0
FunctionEnd

Function .onInit
  !insertmacro TryDir "$INSTDIR"
  ${If} ${RunningX64}
    SetRegView 64
  ${EndIf}
  ReadRegStr $R1 HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Steam App 1144200" "InstallLocation"
  SetRegView 32
  ${If} $R1 != ""
    !insertmacro TryDir "$R1"
  ${EndIf}
  ReadRegStr $R0 HKCU "Software\Valve\Steam" "SteamPath"
  Call ScanSteam
  ${If} ${FileExists} "$INSTDIR\${SUB}\pakchunk0-Windows.pak"
    Return
  ${EndIf}
  ReadRegStr $R0 HKLM "Software\Valve\Steam" "InstallPath"
  Call ScanSteam
FunctionEnd

Function .onVerifyInstDir
  ${IfNot} ${FileExists} "$INSTDIR\${SUB}\pakchunk0-Windows.pak"
    Abort
  ${EndIf}
FunctionEnd

Section "模組"
  ${IfNot} ${FileExists} "$INSTDIR\${SUB}\pakchunk0-Windows.pak"
    MessageBox MB_ICONSTOP "這不是 Ready or Not 的遊戲資料夾：$\r$\n$INSTDIR" /SD IDOK
    SetErrorLevel 2
    Abort "找不到遊戲"
  ${EndIf}
  ; 遊戲版本比對（主封包大小）
  StrCpy $1 ""
  System::Call 'kernel32::CreateFileW(w "$INSTDIR\${SUB}\pakchunk0-Windows.pak", i 0x80, i 7, p 0, i 3, i 0, p 0) p .r0'
  ${If} $0 <> -1
    System::Call 'kernel32::GetFileSizeEx(p r0, *l .r1)'
    System::Call 'kernel32::CloseHandle(p r0)'
  ${EndIf}
  DetailPrint "遊戲主封包大小：$1"
  ${If} "$1" != "${BASESIZE}"
    MessageBox MB_YESNO|MB_ICONEXCLAMATION|MB_DEFBUTTON2 "你的遊戲版本和這個模組製作時的版本不同，可能會有新文字沒翻譯，或選項頁不正常。$\r$\n$\r$\n要繼續安裝嗎？（之後可以隨時移除）" /SD IDYES IDYES go
    SetErrorLevel 3
    Abort "已取消"
  ${EndIf}
go:
  SetOutPath "$INSTDIR\${SUB}"
  SetOverwrite try
  ClearErrors
  File "${PAK}"
  ${If} ${Errors}
    MessageBox MB_ICONSTOP "檔案寫不進去。請先關閉遊戲再試一次；還是不行的話，對安裝程式按右鍵，選「以系統管理員身分執行」。" /SD IDOK
    SetErrorLevel 4
    Abort "安裝失敗"
  ${EndIf}
  SetOutPath "$INSTDIR"
  WriteUninstaller "$INSTDIR\${UN}"
  WriteRegStr HKCU "${KEY}" "DisplayName" "${NAME}"
  WriteRegStr HKCU "${KEY}" "DisplayVersion" "${VER}"
  WriteRegStr HKCU "${KEY}" "InstallLocation" "$INSTDIR"
  WriteRegStr HKCU "${KEY}" "UninstallString" '"$INSTDIR\${UN}"'
  WriteRegDWORD HKCU "${KEY}" "NoModify" 1
  WriteRegDWORD HKCU "${KEY}" "NoRepair" 1
SectionEnd

Section "Uninstall"
  ClearErrors
  Delete "$INSTDIR\${SUB}\${PAK}"
  ${If} ${FileExists} "$INSTDIR\${SUB}\${PAK}"
    MessageBox MB_ICONSTOP "模組檔刪不掉。請先關閉遊戲再試一次。" /SD IDOK
    SetErrorLevel 4
    Abort "移除失敗"
  ${EndIf}
  Delete "$INSTDIR\${UN}"
  DeleteRegKey HKCU "${KEY}"
SectionEnd
