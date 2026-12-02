# 頒獎典禮大螢幕｜HyperFrames 版

玉山 AI 競技場「2026 Agent 基金經理人 · ETF Demo Day 頒獎典禮」大螢幕畫面，用 [HyperFrames](https://github.com/heygen-com/hyperframes)（HeyGen 開源的 HTML → 影片框架，v0.9.70）製作。

- 預覽影片：`preview/ceremony-hyperframes.mp4`（完整典禮）；`preview/` 裡也有各段落的短版
- ⚠️ 隊名、成員、金額目前都是 mock 資料

## 修改隊名、成員、金額
**現場最簡單：資料設定頁。** 在播放器按 `S`（或開 `http://localhost:8080/settings.html`），可以：
- 直接在表格改最終排名第 1～12 名（隊名、組別、成員）、募資金額第 1～12 名、人氣王、募資王、獎金、結尾文字
- 從 Excel 複製整塊表格貼上；或「下載 Excel 範本（CSV）」填好後「匯入 CSV 範本」
- 按「儲存並套用」，回到播放器就會換成新資料（開著的播放器分頁會自動重新載入）

設定頁的資料存在這台電腦、這個瀏覽器裡，不會上傳，也不用連網。換電腦或換瀏覽器時，用「匯出備份／匯入備份」，或「下載 data.js」覆蓋專案裡的同名檔案。

**預設資料在 `data.js`。** 設定頁沒有儲存過資料時就用這裡的內容；`npm run render` 輸出影片時也是用這裡的內容。
- 組別只有「學生組」「社會組」（不顯示學校或服務單位）。
- 募資金額單位是元，畫面只顯示「xx.xx 億」版本；進度條以第 1 名為滿格。
- 隊名字級會依字數自動縮放。名字裡如果有罕見字，雲端版的精簡字體可能沒有，Mac 上 `npm install` 下載的完整思源黑體會補上。
- ⚠️ 目前全部是 mock（假）資料。

## 現場播放（工作人員逐段操作）
需要 Node.js（18 以上）。第一次先 `npm install`（會把播放需要的程式和字體放進 `assets/`，需要網路），之後現場播放不需要網路：
```bash
npm install         # 只有第一次
npm run live        # 或 node scripts/serve.mjs
```
瀏覽器會打開 `http://localhost:8080/live.html`，按 `F` 全螢幕後投影。

### Windows 一鍵版（不需要 Node.js 或 npm）
到 GitHub 專案的 **Releases** 下載 `EsunAwardsHyperFrames.exe`，放在任意資料夾後雙擊。程式會把內含的頁面與素材解壓到 `%LOCALAPPDATA%\EsunAwardsHyperFrames\runtime`，啟動本機播放器並打開預設瀏覽器；關閉黑色啟動視窗即可結束。第一次啟動可能需要幾秒鐘。若 8080 埠已被其他程式占用，獨立版會自動挑選可用埠。

首次執行時，Windows SmartScreen 可能因為檔案尚未建立信譽而顯示提示；此版本沒有程式碼簽章。公司電腦若套用執行政策，請由 IT 管理員核准此執行檔。可在 GitHub Releases 頁查看該版本的 SHA-256 校驗碼。

維護者可在 Windows x64、Node.js 25.5 以上環境執行 `npm run build:windows` 建置；GitHub Actions 會在推送 `v*` 版本標籤時建置並發布執行檔。

| 按鍵 | 動作 |
|---|---|
| 空白鍵 / → / PageDown / Enter（簡報筆「下一頁」） | 播下一段 |
| ← / PageUp | 回上一段的停留畫面 |
| R | 重播目前這段 |
| 1～9 | 直接跳到第 1～9 段 |
| F | 全螢幕 |
| B | 黑畫面（再按一次恢復） |
| S | 開「資料設定」頁 |
| H | 顯示／隱藏左下角操作提示 |

每段播完進場動畫後停在「停留畫面」無縫循環（光芒、彩帶、配樂持續），等按鍵才進下一段。瀏覽器規定要先有按鍵才能出聲，第一次按空白鍵後就有聲音。

| # | 段落 | 影片時間（秒） | 內容 |
|---|---|---|---|
| 1 | 開場 | 0–7 | 玉山金控 logo、2026 Agent 基金經理人、ETF Demo Day 頒獎典禮 |
| 2 | 人氣王獎（懸念） | 7–13.5 | 聚光燈、獎名逐字重擊、心跳中的「？？？」卡片 |
| 3 | 揭曉人氣王 | 13.5–28 | 閃光後直接出現隊名、新台幣 3,600 元禮券、禮炮彩帶、愛心、掌聲 |
| 4 | 募資金額跑分（億元） | 28–42.5 | 第 1～12 名（不顯示隊名）從 0 跳動累積，單位 xx.xx 億 |
| 5 | 募資王獎（懸念） | 42.5–49 | 第 1 名金額放大置中，「？？？」卡片，不顯示隊名 |
| 6 | 揭曉募資王 | 49–63.5 | 隊名、新台幣 5,000 元禮券、禮炮彩帶、金幣、掌聲 |
| 7 | 最終排名揭曉 | 63.5–70.5 | 金色光線劃開，「最終排名揭曉」主視覺 |
| 8–9 | 優勝（第五、六名） | 70.5–87.5 | 懸念（每隊新台幣 15,000 元）→ 揭曉兩隊隊名＋成員 |
| 10–11 | 第四名 | 87.5–104.5 | 懸念（新台幣 20,000 元）→ 揭曉隊名＋成員 |
| 12–13 | 第三名 | 104.5–121.5 | 銅色主題，新台幣 30,000 元 |
| 14–15 | 第二名 | 121.5–138.5 | 銀色主題，新台幣 50,000 元 |
| 16–17 | 第一名 | 138.5–158.5 | 金色主題，新台幣 120,000 元；揭曉前 3、2、1 倒數，最多彩帶與金色光塵 |
| 18 | 最終完整排名 | 158.5–169.5 | 第 1～12 名隊名，前三名金銀銅色；第五、六名不加標籤 |
| 19 | 結尾 | 169.5–180.5 | 恭喜所有得獎隊伍；感謝詞可在資料設定中留白移除 |

## 結構
- `data.js`：預設的隊名、成員、金額、獎金；`settings.html`：資料設定頁
- `index.html`、`live.html` 的段落表、`compositions/fundraise-yi.html`：由 `scripts/build.py` 產生。改段落時間或配樂時改 `build.py` 後執行 `npm run build`（需要 Python 3）
- `compositions/`：`bg.html` 背景、`opening.html`、`title.html`、`reveal.html`（人氣王）、`fundraise.html`（募資跑分＋募資王懸念）、`fundking-reveal.html`、`final-intro.html`、`awards.html`（優勝～第一名）、`final-list.html`、`ending.html`
- `live.html`：現場播放器（`@hyperframes/player` 元件＋按鍵控制）
- `assets/fonts/`：思源黑體（Noto Sans TC，SIL OFL 授權）
- `assets/vendor/`：GSAP、HyperFrames runtime／player 的本機副本（`npm install` 時自動放入，離線可用）
- 其他指令：`npm run studio` 開 HyperFrames Studio；`npm run render` 輸出 MP4；`npm run check` 檢查

## 聲音來源
- 全場背景統一使用 `Corporate Orchestral`（Pixabay，fatbunny_；`fatbunny-corporate-orchestral-487108.mp3`），依 Pixabay Content License 使用，由 `scripts/prepare-corporate-audio.py` 製成 HyperFrames 用的 30 秒循環。現場播放器讓音樂獨立於畫面停留循環播放；曲目頁：[Corporate Orchestral](https://pixabay.com/music/orchestral-corporate-orchestral-487108/)
- 揭曉銅管和弦 `fanfare-hit`、第一名倒數 `countdown-roll`：`scripts/gen-grand-audio.py`；掌聲：`scripts/gen-applause.py`；募資跑分計數音效：`scripts/gen-count-audio.py`；`chime / whoosh / hit-*`：沿用 Remotion 版合成音效

要換成自己的音樂：同檔名覆蓋即可。若替換 Corporate Orchestral 音源，請把 MP3 放在專案根目錄並執行 `python3 scripts/prepare-corporate-audio.py`。

## 製作規則（之後改動時注意）
- 停留段的循環動畫仍以 4 秒為週期；背景音樂使用 30 秒循環，現場播放時不隨畫面跳回。
- 段落時間改在 `scripts/build.py`，`awards.html` 的 STAGES 要一致。
