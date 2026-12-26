# Ready or Not（嚴陣以待）繁體中文模組

Ready or Not 的非官方繁體中文（台灣）模組。安裝後，遊戲的語言選單會多出「繁體中文」，原本的語言全部保留。

*Unofficial Traditional Chinese (Taiwan) localization for Ready or Not: UI, subtitles, and in-game signs. [English summary](#english) below.*

## 中文化內容

- **介面與任務文字**：約 12,000 條
- **字幕**：約 79,000 句
- **名稱**：角色、隨機警員和滑鼠按鍵
- **場景圖片**：487 張貼圖，包含總部、海報、告示、證物、信件和電腦螢幕

翻譯以遊戲內建的簡體中文為底，對照英文修正誤譯，並改成台灣用語。人名和地名在字幕、任務簡報和證物裡盡量一致。

## 安裝

1. 關閉遊戲。
2. 到 [Releases](../../releases) 下載 `ReadyOrNot繁體中文安裝程式.exe`。
3. 執行安裝程式，確認遊戲資料夾正確後按「安裝」。
4. 開啟遊戲，在選項把「文字語言」和「字幕語言」都設為「繁體中文」。

目前版本是 1.6，各版改了什麼請看 [更新紀錄](#更新紀錄)。只在 Steam 版測試過。安裝後約占 590 MB。

### Windows 跳出「不明的發行者」

安裝程式沒有數位簽章，所以 Windows 可能會跳出警告。請先確認檔案是從本專案的 Releases 下載，再用 PowerShell 比對 SHA256：

```powershell
Get-FileHash ".\ReadyOrNot繁體中文安裝程式.exe"
```

1.6 版應該是：

```
AE06FE0522BDD3B7B105497C8C19A43C46A0F485393207058FCD80FD751AF344
```

結果相符，再按「其他資訊」→「仍要執行」。

## 移除

1. 在遊戲裡切回其他語言，然後關閉遊戲。
2. 執行遊戲資料夾裡的 `移除繁體中文模組.exe`。

也可以直接刪除 `ReadyOrNot\Content\Paks\pakchunk99-Mods_ZhHant_P.pak`。

## 已知限制

- 場景圖片、角色名稱、隨機警員姓名和滑鼠按鍵的中文會套用到**所有語言**，切回英文也一樣。
- 商品包裝和品牌商標刻意保留英文。
- 部分字很小、潦草或被遮住的圖片還沒翻譯，有些已翻譯的圖片也留有英文小字。
- 遊戲改版後，新增的文字可能沒有翻譯，選項頁也可能不正常。遇到問題請先移除模組，等新版本。

## 回報問題

請開 [Issue](../../issues)，並附上：

1. 遊戲截圖
2. 出現的關卡或畫面
3. 建議的翻譯（有的話）

## 從原始碼打包安裝程式

在 Windows 用 PowerShell 操作，大約 10 分鐘。需要已安裝的 Steam 版遊戲，因為打包時要讀取遊戲檔案。

1. 安裝 Git、Python 和 NSIS，裝完後關掉 PowerShell 再重開：

   ```powershell
   winget install Git.Git
   winget install Python.Python.3.12
   winget install NSIS.NSIS
   ```

2. 下載原始碼並進入 `mod` 資料夾：

   ```powershell
   git clone https://github.com/BluesLion/ready-or-not-traditional-chinese.git
   cd ready-or-not-traditional-chinese\mod
   ```

3. 安裝需要的 Python 套件：

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. 設定中文編碼和遊戲主封包的位置，路徑請改成自己的：

   ```powershell
   $env:PYTHONUTF8 = "1"
   $env:RON_PAK0 = "D:\Steam\steamapps\common\Ready Or Not\ReadyOrNot\Content\Paks\pakchunk0-Windows.pak"
   ```

5. 產生模組檔，直接放進 `installer` 資料夾：

   ```powershell
   python build.py ..\installer\pakchunk99-Mods_ZhHant_P.pak
   ```

6. 打包成安裝程式，約 4 分鐘，畫面沒有動靜是正常的：

   ```powershell
   cd ..\installer
   & "C:\Program Files (x86)\NSIS\makensis.exe" installer.nsi
   ```

完成後，`installer` 資料夾裡會出現 `ReadyOrNot繁體中文安裝程式.exe`。

> 這個流程在 Linux 上從 clone 到打包完整測過，產生的安裝程式跟 1.6 版完全相同。Windows 的指令還沒實際跑過。

## 修改翻譯

想改翻譯或換場景圖片，請看 [修改說明](docs/BUILD.md)。

| 位置 | 內容 |
| --- | --- |
| `mod/` | 產生模組檔的程式和翻譯對照表 |
| `mod/textures/` | 中文貼圖，只存有改的部分，透明處沿用遊戲原圖 |
| `installer/` | 安裝程式原始碼 |
| `texture-tools/` | 場景圖片的譯文和重畫工具，僅供參考 |
| `docs/` | 修改說明 |

## 更新紀錄

版本號對應安裝程式，新版在最上面。

### 1.6 — 2026-12-26

**新增**
- 場景圖片中文化，共處理 487 張貼圖：
  - 總部的牌子、海報、公文、證物盒標籤、線索板和螢幕
  - 各關卡的海報、告示、菜單和路牌
  - 證物、信件、手機和電腦螢幕

**變更**
- 模組檔變大，安裝後約占 590 MB。
- 場景圖片的中文會套用到所有語言。

**已知問題**
- 部分字很小、潦草或被遮住的圖片仍是英文。
- 商品包裝和品牌商標刻意保留英文。

### 1.5 — 2026-12-25

**新增**
- 安裝程式的標題和完成頁會顯示版本。

**修正**
- 破門工具說明的狀聲詞改為「砰，砰」。
- 一句字幕的用詞改成台灣說法。

### 1.4 — 2026-12-25

**修正**
- 64 個按鍵名稱，解決中英並列和引號錯亂。
- 「霓虹Neon夜總會」這類中英重複的文字。
- 官方遺留在防彈衣和裝甲板說明裡的 `[ADD NARRATIVE PARAGRAPH]`。
- 中文句子混用半形標點和多餘空格。
- 字幕裡漏改的 TOC，統一為「指揮中心」。

### 1.3 — 2026-12-25

**新增**
- 角色和語音選單的中文名稱，例如 Judge 改為「判官」，跟字幕一致。
- 隨機警員的中文姓名。
- 遊戲寫死的互動提示，例如「拾取門禁卡」「打開貨櫃」。

**修正**
- 對話夾雜的外語改為純中文，例如「你贏了，amigo（朋友）！」改為「你贏了，朋友！」。
- 許多原本只寫「（痛苦大叫）」的字幕，改成符合英文原句的內容。

**注意**
- 角色和隨機警員的中文名稱會套用到所有語言。
- 指揮官模式的舊存檔，現有隊員可能仍顯示英文名字。

### 1.2 — 2026-12-25

**新增**
- 滑鼠滾輪向上、滑鼠滾輪向下的中文名稱。

### 1.1 — 2026-12-25

**新增**
- 滑鼠左鍵、右鍵、中鍵和兩個側鍵的中文名稱，會套用到所有語言。

### 1.0 — 2026-12-25

**新增**
- 遊戲語言選單加入「繁體中文」，原本的語言全部保留。
- 介面、任務簡報和字幕的繁體中文，以內建簡體中文為底，對照英文修正誤譯並改成台灣用語。
- 安裝程式和移除程式。

## 聲明

- 這是玩家自製的非官方模組，與 VOID Interactive 無關，也未經其認可。
- 遊戲及其文字、圖片和商標的權利屬於各權利人。本專案不提供遊戲本體，使用前請先擁有正版遊戲。
- 使用風險自負。

## English

Unofficial Traditional Chinese (Taiwan) localization for the Steam version of Ready or Not. It adds a new language option and keeps all existing languages.

1. Close the game.
2. Download the installer from [Releases](../../releases) and run it.
3. In the game options, set both text and subtitle language to `繁體中文 (Traditional Chinese)`.

Translated signs, character names and mouse button names apply to every language while the mod is installed. To uninstall, switch to another language, close the game, and run `移除繁體中文模組.exe` in the game folder.

Not affiliated with or endorsed by VOID Interactive.
