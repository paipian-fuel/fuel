# 拍片自駕油錢試算

輸入車款和地標，自動估算台灣自駕里程、油錢、國道 ETC 通行費，並產生報帳明細。

## 功能

- **地點：** 可以直接輸入地標，例如「世新大學」「高鐵台中站」。找不到時會提示改用完整地址。地點搜尋使用 Photon，找不到再改用 Nominatim（兩者都是 OpenStreetMap 資料）。
- **路線：** 用 OSRM 規劃自小客車路線，自動分出國道里程。
- **油價：** GitHub Actions 每天台灣時間 00:20 和 12:20 抓台灣中油開放資料，更新 `data/prices.json`。
- **常用車款：** 放在 `data/cars.json`，可以自己增加。網頁上「存成我的車」的資料只存在該瀏覽器。

## 架設（GitHub Pages）

1. 把這個資料夾的所有檔案放進一個 GitHub repo（包含 `.github` 資料夾）。
2. 到 repo 的 **Settings → Pages**，Source 選 **Deploy from a branch**，Branch 選 `main`、資料夾選 `/ (root)`，按 Save。
3. 到 **Settings → Actions → General**，Workflow permissions 選 **Read and write permissions**，按 Save。
4. 到 **Actions** 分頁，點「更新中油牌價」→ **Run workflow**，手動跑一次，確認油價能抓到。
5. 幾分鐘後，網址 `https://<帳號或組織>.github.io/<repo 名稱>/` 就能使用。

## 注意事項

- 里程與國道公里數是路線服務的估算值，報帳前建議用頁面上的 Google 地圖連結核對。
- Photon、Nominatim、OSRM 都是免費的公開服務，適合個人和小團隊使用。如果流量變大，需要換成自架或付費服務。
- 如果中油資料抓取失敗，網站會繼續使用上一次的油價，GitHub 也會寄失敗通知。這時可以在網頁「自訂油價」手動填入。
