# 修改說明

這裡說明怎麼改翻譯、換場景圖片。只想安裝，請看 [README](../README.md#安裝)。

## 開始之前

1. 照 README 的[打包步驟](../README.md#從原始碼打包安裝程式)做完第 1 到第 5 步，確認能產生模組檔。
2. 改完翻譯或圖片後，從第 4 步重做，就會產生新的模組檔和安裝程式。

只想自己測試，不必打包：關閉遊戲，把 `pakchunk99-Mods_ZhHant_P.pak` 複製到遊戲的 `ReadyOrNot\Content\Paks`，覆蓋舊檔。

第一次處理圖片會比較久。結果會存在 `mod/tcache`，之後只重做有改過的圖片。

## 改翻譯

下面的檔案都在 `mod` 資料夾，每行一筆，用 `|` 分隔。存檔請用 UTF-8 編碼。改完要重新產生模組檔。

| 想改什麼 | 檔案 | 格式 |
| --- | --- | --- |
| 整句介面文字 | `uifix.txt` | `英文原文\|中文` |
| 介面裡的某個詞 | `uirep.txt` | `英文關鍵字\|原本中文\|新中文`，英文可留空 |
| 隊友和指揮中心字幕 | `fix1.txt`、`fix2.txt` | `英文原句\|中文` |
| 嫌犯和平民字幕 | `fix3.txt` | `英文原句\|中文` |
| 人名、地名 | `names.txt` | `英文\|舊譯名1,舊譯名2\|新譯名` |
| 所有文字裡的某個詞 | `rep.txt` | `原本中文\|新中文` |
| 按鍵名稱 | `keyzh.txt` | `按鍵代號\|中文` |
| 角色和語音選單 | `cc.txt` | `英文\|中文` |
| 隨機警員姓名 | `nm2.txt` | `英文\|中文` |

例如要把某個地名統一，就在 `names.txt` 加一行：

```
Fremont|弗里蒙特,費利蒙|佛里蒙特
```

注意：

- `uifix.txt` 的英文要跟遊戲原文完全相同，大小寫和標點都算。
- `fix1.txt` 到 `fix3.txt` 不分大小寫，也不管標點。
- `names.txt` 和 `uirep.txt` 的英文是正規表示式，`.`、`(`、`?` 這類符號要在前面加 `\`。
- `cc.txt` 和 `nm2.txt` 的每個英文名字都要保留，少一行會無法產生模組檔。

## 改場景圖片

中文圖片在 `mod/textures`，檔名就是遊戲貼圖的名稱。圖片只存有改的部分，透明處會沿用遊戲原圖。

1. 取出遊戲原圖來對照，把 `T_FISA_Binder_BC` 換成要改的貼圖名稱：

   ```powershell
   python -c "import tex; tex.top(tex.rd(tex.find('/T_FISA_Binder_BC')[0]))[3].convert('RGB').save('original.png')"
   ```

2. 用繪圖軟體修改，尺寸必須跟原圖相同。
3. 存成 PNG，檔名用貼圖名稱，放進 `mod/textures`。整張圖或只有修改部分都可以。
4. 重新產生模組檔。

注意：

- 只支援 DXT1、DXT5 和 BC5 格式的貼圖。
- 遊戲裡有多張同名貼圖時，檔名要加上路徑中的資料夾名稱，例如 `T_FirstAid_D@StorageHouse.png`。
- 有些貼圖的文字形狀存在透明度裡，要另外在 `mod/textures/alpha` 放一張同名的灰階圖。
- 遊戲原圖的版權屬於遊戲公司，請不要把 `original.png` 上傳到這裡。

## 檢查新舊模組檔

1. 把舊的模組檔複製到 `mod` 資料夾，改名為 `old.pak`。
2. 把新的 `pakchunk99-Mods_ZhHant_P.pak` 也複製到 `mod` 資料夾。
3. 執行：

   ```powershell
   python chk.py old.pak
   ```

它會列出新增、變動和缺少的檔案，並檢查圖片有沒有異常。「大小不符」後面應該是空的 `[]`。

## 發布新版本

1. 把 `installer/installer.nsi` 裡的 `VER` 改成新版本號。
2. 重新打包安裝程式。
3. 更新 README 的版本號、SHA256 和更新紀錄。
4. 在 GitHub 建立新的 Release，上傳安裝程式。

## 遊戲改版後

1. 重新產生模組檔。遊戲如果改了檔案結構，程式會停下來並顯示錯誤，這時不要使用產生的檔案。
2. 進遊戲檢查語言選單、字幕和幾張場景圖片。
3. 把 `installer.nsi` 裡的 `BASESIZE` 改成新的 `pakchunk0-Windows.pak` 檔案大小，單位是位元組。

## 圖片重畫工具

`texture-tools` 是當初辨識英文、批次重畫圖片用的程式，留作參考，不能直接執行。它需要自行取出的遊戲原圖、文字辨識結果，以及 Noto Sans CJK 和 [清松手寫體](https://github.com/jasonhandwriting/JasonHandwriting) 字型。

| 位置 | 內容 |
| --- | --- |
| `translations/` | 圖片文字的譯文，`a` 是總部，`b` 是證物、文件和螢幕，`c` 是海報和告示 |
| `auto.py` | 依譯文重畫圖片 |
| `roc.py` | 辨識圖片裡的英文 |
| `ud.py` | 找出上下顛倒的文字 |
| `nrm.py`、`nrm4.py` | 清除凹凸和材質貼圖上的英文痕跡 |
| `hand-drawn/` | 需要個別處理的海報和牌子 |
