# Hokkaido Ferry Forecast System - Claude Code ドキュメント

**プロジェクト**: 北海道フェリー運航予報システム
**対象路線**: 稚内⇔利尻島・礼文島
**最終更新**: 2026-12-22

---

## 🎯 プロジェクト概要

### 目的
利尻島・礼文島の飲食店・小売店など、フェリー輸送に依存する事業者向けに、**7日間の欠航リスク予報**を提供し、仕入れ計画の最適化とネットプロフィット向上を支援する。

### 主な機能
- 気象庁(JMA) + Open-Meteo APIによる7日間天気予報
- 風速・波高・視程に基づく欠航リスク計算（HIGH/MEDIUM/LOW/MINIMAL）
- PWA対応スマートフォンアプリ
- 自動データ収集（1日5回）
- 予測精度追跡システム

### ユーザー
- 利尻島・礼文島の飲食店経営者
- 小売店・商店主
- フェリー輸送に依存する全業種

---

## 📁 プロジェクト構造

### アクティブファイル（本番稼働中）

```
hokkaido_ferry_forecast/
│
├── 🌐 Web Dashboard (Production)
│   ├── forecast_dashboard.py          # Flask Webアプリ（Railway起動中）
│   ├── templates/
│   │   └── forecast_dashboard.html    # メインテンプレート
│   └── static/
│       ├── service-worker.js          # PWA Service Worker
│       ├── manifest.json               # PWA Manifest
│       └── icon-*.png                  # PWAアイコン
│
├── 🤖 Data Collectors (Cron Jobs)
│   ├── weather_forecast_collector.py  # 気象予報収集（1日4回）
│   ├── improved_ferry_collector.py    # 実運航データ収集（1日1回）
│   ├── accuracy_tracker.py            # 精度追跡（1日1回）
│   └── notification_service.py        # 通知送信（1日1回）
│
├── 🔮 Future Features
│   ├── push_notification_service.py   # プッシュ通知（開発予定）
│   └── generate_pwa_icons.py          # PWAアイコン生成ツール
│
├── 💾 Databases (Active: 3個のみ)
│   ├── ferry_weather_forecast.db      # 気象予報 + リスク予測（3.5MB）
│   ├── heartland_ferry_real_data.db   # 実運航データ（1.0MB）
│   └── notifications.db                # 通知システム（将来用）
│
├── 📄 Configuration
│   ├── railway.json                    # Railway設定（Public用 - APIキーなし）
│   ├── railway_local.json             # ローカル設定（gitignore - APIキー含む）
│   ├── requirements.txt                # Python依存関係
│   └── .gitignore                      # Git除外設定
│
├── 📚 Documentation
│   ├── README.md                       # プロジェクト概要
│   ├── CLAUDE.md                       # このファイル
│   ├── API_KEY_MANAGEMENT.md          # APIキー管理方法
│   ├── DATABASE_CLEANUP_SUMMARY.md    # DB整理履歴
│   └── PWA_SMARTPHONE_APP_GUIDE.md    # PWAインストールガイド
│
└── 🗂️ Archives (参考用)
    ├── archive_python_scripts/         # レガシースクリプト（67個）
    └── database_backups/               # 旧DBファイル（8個）
```

---

## 🏗️ システムアーキテクチャ

### 3層構造

```
┌─────────────────────────────────────────────────────────────┐
│                     🌐 Presentation Layer                   │
│  forecast_dashboard.py (Flask) + PWA (Service Worker)       │
│  URL: https://web-production-a628.up.railway.app/           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    🧠 Business Logic Layer                   │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │ Risk Calculation │  │ Accuracy Tracking│                 │
│  │  (欠航リスク判定) │  │  (予測精度検証)  │                 │
│  └──────────────────┘  └──────────────────┘                 │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                     💾 Data Layer                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ ferry_weather_forecast.db                            │   │
│  │  ├── weather_forecast (577 records)                 │   │
│  │  ├── cancellation_forecast (19,614 records)         │   │
│  │  └── forecast_collection_log (24 records)           │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │ heartland_ferry_real_data.db                         │   │
│  │  ├── ferry_status (730 records)                     │   │
│  │  ├── ferry_status_enhanced (16 records)             │   │
│  │  ├── daily_summary (71 records)                     │   │
│  │  └── historical_operations (12 records - 移行済み)  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              ↑
┌─────────────────────────────────────────────────────────────┐
│                   📡 External Data Sources                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │ JMA API      │  │ Open-Meteo   │  │ Heartland Ferry │   │
│  │ (気象庁)     │  │ (気象データ) │  │ (運航状況)       │   │
│  └──────────────┘  └──────────────┘  └──────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### データフロー

```
1. データ収集（Railway Cron）
   ┌─ 05:00 JST → weather_forecast_collector.py → JMA/Open-Meteo API
   ├─ 11:00 JST → weather_forecast_collector.py
   ├─ 17:00 JST → weather_forecast_collector.py
   ├─ 23:00 JST → weather_forecast_collector.py
   ├─ 06:00 JST → improved_ferry_collector.py → Heartland Ferry Website
   ├─ 07:00 JST → accuracy_tracker.py → 精度検証
   └─ 06:30 JST → notification_service.py → ユーザー通知

2. リスク計算（自動）
   気象データ → 風速・波高・視程分析 → リスクスコア算出 → 4段階評価

3. ユーザーアクセス
   PWA/Web → forecast_dashboard.py → SQLite DB → JSON API → 画面表示
```

---

## 🚀 Railway デプロイメント（本番環境）

### 基本情報
- **URL**: https://web-production-a628.up.railway.app/
- **プロジェクトID**: `c93898e1-5fe6-4fd7-b81d-33cb31b8addf`
- **GitHub**: https://github.com/famosoyuhei/hokkaido_ferry_forecast (Public)
- **起動コマンド**: `gunicorn --bind 0.0.0.0:$PORT forecast_dashboard:app`

### 環境変数（Railway Variables）

| 変数名 | 値 | 説明 |
|--------|-----|------|
| `PORT` | 自動設定 | Railway自動割り当て |
| `RAILWAY_VOLUME_MOUNT_PATH` | `/data` | Volume マウントパス |
| `FLIGHTAWARE_API_KEY` | (設定推奨) | 将来の利尻空港アプリ用 |

### Volumeストレージ（永続化）

**重要**: Volumeがないとデータが消えます

- **Mount Path**: `/data`
- **用途**: SQLiteデータベースの永続化
- **サイズ**: 1GB（推奨）

**設定確認**:
```python
# forecast_dashboard.py:26
data_dir = os.environ.get('RAILWAY_VOLUME_MOUNT_PATH', '.')
# → Productionでは '/data', Localでは '.'
```

### Cronジョブ（railway.jsonで定義）

| ジョブ名 | スクリプト | スケジュール (UTC) | JST | 目的 |
|----------|-----------|-------------------|-----|------|
| forecast_collection_morning | weather_forecast_collector.py | 0 20 * * * | 05:00 | 朝の予報取得 |
| forecast_collection_midday | weather_forecast_collector.py | 0 2 * * * | 11:00 | 昼の予報取得 |
| forecast_collection_evening | weather_forecast_collector.py | 0 8 * * * | 17:00 | 夕方の予報取得 |
| forecast_collection_night | weather_forecast_collector.py | 0 14 * * * | 23:00 | 夜の予報取得 |
| ferry_collection | improved_ferry_collector.py | 0 21 * * * | 06:00 | 実運航データ収集 |
| accuracy_tracking | accuracy_tracker.py | 0 22 * * * | 07:00 | 精度検証 |
| notification_morning | notification_service.py | 30 21 * * * | 06:30 | 朝の通知送信 |

**注意**: RailwayのCron機能が見つからない場合は、Railway CLIで設定が必要

---

## 💾 データベース詳細

### 1. ferry_weather_forecast.db（メインDB）

**サイズ**: 3.5 MB
**更新頻度**: 1日4回（気象予報）
**役割**: 予報データとリスク計算

#### テーブル構造

**weather_forecast** (577 records)
```sql
- forecast_date: 予報日
- forecast_hour: 予報時刻
- location: 地点（稚内/利尻/礼文）
- wind_speed_min/max: 風速範囲
- wave_height_min/max: 波高範囲
- visibility: 視程（km）
- temperature: 気温
- data_source: データソース（JMA/Open-Meteo）
```

**cancellation_forecast** (19,614 records)
```sql
- forecast_for_date: 予報対象日
- route: 航路（6ルート）
- risk_level: HIGH/MEDIUM/LOW/MINIMAL
- risk_score: リスクスコア（0-100）
- wind_forecast: 予測風速
- wave_forecast: 予測波高
- visibility_forecast: 予測視程
- recommended_action: 推奨アクション
```

**forecast_collection_log** (24 records)
```sql
- timestamp: 収集日時
- data_source: データソース
- status: SUCCESS/FAILED
- records_added: 追加レコード数
```

### 2. heartland_ferry_real_data.db（実運航DB）

**サイズ**: 1.0 MB
**更新頻度**: 1日1回（06:00 JST）
**役割**: 実際の運航状況記録

#### テーブル構造

**ferry_status** (730 records)
```sql
- scrape_date: スクレイピング日
- route: 航路
- vessel_name: 船舶名
- departure_time: 出航時刻
- operational_status: 運航状況
- is_cancelled: 欠航フラグ
```

**historical_operations** (12 records - 移行済み)
```sql
# ferry_actual_operations.dbから統合されたデータ
- operation_date: 運航日
- status: OPERATED/CANCELLED
- actual_wind_speed: 実測風速
- actual_wave_height: 実測波高
```

### 3. notifications.db（将来用）

**サイズ**: 28 KB
**役割**: プッシュ通知システム（開発予定）

---

## 🔧 ローカル開発環境

### セットアップ

```bash
# 1. リポジトリをクローン
git clone https://github.com/famosoyuhei/hokkaido_ferry_forecast.git
cd hokkaido_ferry_forecast

# 2. 仮想環境作成
python -m venv venv
venv\Scripts\activate  # Windows
source venv/bin/activate  # Mac/Linux

# 3. 依存関係インストール
pip install -r requirements.txt

# 4. 環境変数設定（オプション）
copy .env.example .env
# .envを編集してAPIキーを設定

# 5. Webアプリ起動
python forecast_dashboard.py
# → http://localhost:5000
```

### データ収集の実行

```bash
# 気象予報データ収集
python weather_forecast_collector.py

# 実運航データ収集
python improved_ferry_collector.py

# 精度追跡
python accuracy_tracker.py
```

### ローカルとRailwayの違い

| 項目 | ローカル | Railway (Production) |
|------|----------|----------------------|
| データベース保存先 | `.` (カレントディレクトリ) | `/data` (Volume) |
| 環境変数 | `.env` または `railway_local.json` | Railway Variables |
| 自動データ収集 | 手動実行 | Cronジョブ自動実行 |
| Webサーバー | Flask開発サーバー | gunicorn |

---

## 🔐 セキュリティとAPIキー管理

### ⚠️ 重要な注意事項

**このリポジトリはPUBLICです**
- ✅ コードは公開OK
- ❌ APIキー・パスワードは絶対にコミット禁止

### APIキーの保管場所

#### ❌ 絶対にコミットしないファイル
```
railway.json  ← APIキーを含めない（Public用）
.env
railway_local.json
*_secret.json
```

#### ✅ 安全な保管場所

**Production（Railway）**:
- Railway管理画面 → Variables タブで設定
- 例: `FLIGHTAWARE_API_KEY = QEgHk9G...`

**Local開発**:
- `railway_local.json`（gitignoreに追加済み）
- または `.env`ファイル

### FlightAware API

**現在の状態**:
- APIキーは有効（保持中）
- 使用していない（フライト機能は保留）
- 将来の利尻空港アプリ用に保護

**取得方法**:
https://flightaware.com/commercial/aeroapi/
- 無料プラン: 月1000リクエスト

詳細は [API_KEY_MANAGEMENT.md](API_KEY_MANAGEMENT.md) 参照

---

## 🎨 PWA（Progressive Web App）機能

### インストール方法

**Android（Chrome）**:
1. https://web-production-a628.up.railway.app/ を開く
2. 「ホーム画面に追加」ボタンをタップ
3. アイコンがホーム画面に追加される

**iPhone（Safari）**:
1. Safari でURLを開く
2. 共有ボタン → 「ホーム画面に追加」
3. アイコンが追加される

### オフライン機能
- Service Workerがデータをキャッシュ
- オフラインでも最後に取得したデータを表示
- 30分ごとに自動更新

詳細は [PWA_SMARTPHONE_APP_GUIDE.md](PWA_SMARTPHONE_APP_GUIDE.md) 参照

---

## 🧪 テストとデバッグ

### APIエンドポイント

```bash
# 統計情報
curl https://web-production-a628.up.railway.app/api/stats

# 7日間予報
curl https://web-production-a628.up.railway.app/api/forecast

# 本日詳細
curl https://web-production-a628.up.railway.app/api/today

# 航路別予報
curl https://web-production-a628.up.railway.app/api/routes
```

### データベース確認

```bash
# ローカルでSQLiteを確認
sqlite3 ferry_weather_forecast.db
> SELECT COUNT(*) FROM weather_forecast;
> SELECT * FROM cancellation_forecast WHERE risk_level='HIGH' LIMIT 5;
> .quit
```

### ログ確認

**Railway**:
- 管理画面 → Deployments → 最新デプロイ → View Logs

**ローカル**:
- コンソール出力を確認

---

## 🛠️ よくあるトラブルシューティング

### 問題1: Railway で Cronジョブが動かない

**症状**: データが更新されない

**原因**: Railwayの管理画面にCron設定がない

**解決策**: Railway CLIで手動実行
```bash
# Railway CLIインストール（Windows PowerShell）
iwr https://railway.app/install.ps1 | iex

# ログイン
railway login

# プロジェクトをリンク
railway link  # プロジェクトID: c93898e1-5fe6-4fd7-b81d-33cb31b8addf

# 手動でデータ収集実行
railway run python weather_forecast_collector.py
railway run python improved_ferry_collector.py
```

### 問題2: データベースが空

**症状**: ダッシュボードに「データがありません」表示

**原因**:
- Volumeが設定されていない → 再デプロイでDBが消えた
- 初回データ収集が実行されていない

**解決策**:
1. Railway で Volume を追加（Mount Path: `/data`）
2. 環境変数 `RAILWAY_VOLUME_MOUNT_PATH=/data` を設定
3. 再デプロイ
4. 手動でデータ収集実行（上記のRailway CLI使用）

### 問題3: APIキーエラー

**症状**: `Missing FLIGHTAWARE_API_KEY`

**原因**: 環境変数が設定されていない

**解決策**:
- ローカル: `railway_local.json` にキーを追加
- Railway: Variables タブでキーを設定

詳細は [SECURITY_URGENT_ACTION.md](SECURITY_URGENT_ACTION.md) 参照（もし漏洩した場合）

---

### 🔥 重大な問題: データベースが更新されない（2026-01-01解決済み）

**症状**:
- `/admin/collect-data`で成功するが、`/api/stats`が古いまま
- Volumeにデータを保存しても再デプロイで消える

**根本原因**:
GitHubに`ferry_weather_forecast.db`がコミットされていた。

**問題の詳細**:
1. `.gitignore`に`*.db`があっても、**既にコミット済みのファイルは除外されない**
2. デプロイ時の処理順序：
   ```
   ① GitHubから全ファイルをクローン（古いDBを含む）
   ② カレントディレクトリに展開
   ③ Volumeを/dataにマウント
   ④ アプリ起動時、/dataに古いDBがコピーされる or 上書きされる
   ```
3. 結果：Volumeの新しいデータが古いDBで上書きされる

**解決方法**:
```bash
# GitHubからDBファイルを削除（追跡のみ削除、ローカルファイルは残る）
git rm --cached ferry_weather_forecast.db

# コミット＆プッシュ
git commit -m "Remove database file from Git (use Railway Volume instead)"
git push
```

**確認方法**:
```bash
# Gitで管理されているDBファイルを確認
git ls-files | grep -i "\.db$"

# 何も表示されなければOK
```

**予防策**:
- 新しいDBファイルを作成する際は、`.gitignore`に含まれているか確認
- `git status`でステージングされていないか確認
- Volumeを使う場合は、DBファイルをGitに含めない

---

### 問題4: Railway環境変数が設定できない（Git Bash問題）

**症状**:
`RAILWAY_VOLUME_MOUNT_PATH=/data`と設定したのに`C:/Program Files/Git/data`になる

**原因**:
Git Bashが自動的にパスを変換してしまう

**解決策**:
```bash
# ダブルスラッシュを使う
railway variables --set "RAILWAY_VOLUME_MOUNT_PATH=//data" -s hokkaido-ferry-forecast

# または Railway管理画面で直接設定
```

---

### 問題5: workerサービスが勝手に再起動

**症状**:
削除したはずのworkerサービスが何度も起動する

**原因**:
`railway.json`の`cron`セクションが残っていると、Railwayが自動的にworkerサービスを作成する可能性がある

**解決策**:
1. Railway管理画面で完全削除
2. 確認画面で「apply destructive changes」と入力
3. `railway.json`の`cron`セクションを削除するか、別の方法でCronを設定

---

### 問題6: `/data`ディレクトリにアクセスできない

**症状**:
`sqlite3.OperationalError: unable to open database file`

**原因**:
- Volumeがマウントされていない
- `/data`ディレクトリの権限がない

**解決策**:
1. デバッグエンドポイントで確認：
   ```
   https://web-production-a628.up.railway.app/admin/env
   ```
   確認項目：
   - `data_dir_exists`: true
   - `data_dir_writable`: true
   - `data_dir_contents`: ["ferry_weather_forecast.db", ...]

2. Volumeが存在しない場合：
   - Railway → Create → Volume
   - Volume名: `ferry-data`
   - Mount to service: `hokkaido-ferry-forecast`
   - Mount path: `/data`

3. 環境変数の確認：
   ```bash
   railway variables -s hokkaido-ferry-forecast
   ```
   `RAILWAY_VOLUME_MOUNT_PATH=/data`が設定されているか確認

---

### 問題7: 時刻が9時間ズレる（日本時間問題）⚠️

**症状**:
- ダッシュボードの「最終更新」時刻が9時間古い
- 「次の便」が正しく判定されない（夜なのに「本日」と表示）
- データ収集タイミングがずれる

**原因**:
Railwayサーバーは**UTC（協定世界時）**で動作しており、`datetime.now()`がUTC時刻を返す。日本時間(JST)はUTC+9時間。

**解決策**:

1. **必ず`pytz`でJST明示**：
   ```python
   # ❌ 間違い（Railwayでは UTC）
   from datetime import datetime
   current_time = datetime.now()

   # ✅ 正解（JST）
   from datetime import datetime
   import pytz
   jst = pytz.timezone('Asia/Tokyo')
   current_time = datetime.now(jst)
   ```

2. **requirements.txtに追加**：
   ```
   pytz>=2023.3
   ```

3. **影響を受けるファイル**：
   - ✅ `forecast_dashboard.py` - 修正済み
   - ⚠️ `weather_forecast_collector.py` - 要確認
   - ⚠️ `improved_ferry_collector.py` - 要確認
   - ⚠️ `accuracy_tracker.py` - 要確認
   - ⚠️ `notification_service.py` - 要確認

4. **確認方法**：
   ```bash
   # Railwayで実行
   railway run python -c "from datetime import datetime; import pytz; print(datetime.now(pytz.timezone('Asia/Tokyo')))"
   ```

**重要**: データ収集スクリプトで`datetime.now()`を使っている場合、同様の修正が必要。特にcron実行時刻の判定やログタイムスタンプに影響する。

---

## 📊 リスク計算ロジック

### 技術的背景（気象庁・フェリー運航基準）

**気象庁(JMA)の予報要件**:
1. **数値予報モデル**:
   - メソスケールモデル (MSM): 5km解像度、39時間先まで
   - 沿岸波浪モデル (MOVE-JPN): 波高・周期・波向予測
   - 海流・潮位予測: 海洋短期予測システム

2. **必要な予報データ**:
   - 風速・風向（特に横風成分）
   - 波高・波周期・波向
   - 視程（霧・降雪時）
   - 海氷情報（冬季限定）
   - 潮汐・海流

3. **ハートランドフェリー運航基準**（推定）:
   - 風速: 25 m/s以上で要注意
   - 波高: 4.0 m以上で欠航リスク
   - 視程: 1 km未満で要注意
   - 横風成分: 航路に対する直角方向の風が特に危険

**現在の実装との差分**:
- ✅ 実装済み: 風速・波高・視程
- ❌ 未実装: 横風成分計算、波向・波周期、海流データ
- ❌ 未実装: 沿岸波浪モデル（MOVE-JPN）との統合
- ❌ 未実装: 実測気象データとの比較（予測精度向上）

**将来の改善案**（Phase 3以降）:
1. 気象庁沿岸波浪モデルAPI統合
2. 横風成分計算（航路方位との角度考慮）
3. 機械学習による欠航確率モデル
4. 実測気象データ収集（稚内気象台API）

### アルゴリズム

```python
# weather_forecast_collector.py:448-505

def calculate_cancellation_risk(wind_speed, wave_height, visibility):
    risk_score = 0

    # 風速リスク
    if wind_speed >= 35:  risk_score += 70  # 極めて危険
    elif wind_speed >= 30:  risk_score += 60  # 非常に危険
    elif wind_speed >= 25:  risk_score += 50  # 非常に強風
    elif wind_speed >= 20:  risk_score += 35  # 強風
    elif wind_speed >= 15:  risk_score += 20  # やや強風
    elif wind_speed >= 10:  risk_score += 10  # 穏やか

    # 波高リスク
    if wave_height >= 4.0:  risk_score += 40  # 非常に高波
    elif wave_height >= 3.0:  risk_score += 30  # 高波
    elif wave_height >= 2.0:  risk_score += 15  # やや高波

    # 視程リスク
    if visibility < 1.0:  risk_score += 20  # 視界不良
    elif visibility < 3.0:  risk_score += 10  # やや視界不良

    # リスクレベル判定
    if risk_score >= 70:  return "HIGH"
    elif risk_score >= 40:  return "MEDIUM"
    elif risk_score >= 20:  return "LOW"
    else:  return "MINIMAL"
```

### リスクレベル定義

| レベル | スコア | 説明 | 推奨アクション |
|--------|--------|------|----------------|
| **HIGH** | 70+ | 欠航の可能性が高い | 代替日を検討 |
| **MEDIUM** | 40-69 | 欠航のリスクあり | 天気予報を注視 |
| **LOW** | 20-39 | 低リスク | 通常通り運航予想 |
| **MINIMAL** | 0-19 | 良好な条件 | 安定運航予想 |

---

## 🔮 将来の機能拡張

### 1. プッシュ通知システム（優先度: 高）

**ファイル**: `push_notification_service.py` (未完成)
**目的**: 高リスク日の自動通知
**実装予定**:
- Web Push API
- 通知設定（航路選択、リスクレベル閾値）
- 朝6:00の自動通知

### 2. 利尻空港フライト予測（優先度: 中）

**関連ファイル**: アーカイブ済み（`archive_python_scripts/`）
**検討事項**:
- 姉妹アプリとして別開発 or 統合
- FlightAware API使用（APIキー保持中）

### 3. PostgreSQL移行（優先度: 低）

**現在**: SQLite
**理由**: Railway無料枠でも十分
**移行時期**: データ量増加時（目安: 100MB超）

---

## 📚 参考資料

### 公式ドキュメント
- [Flask](https://flask.palletsprojects.com/)
- [Railway](https://docs.railway.app/)
- [PWA Guide](https://web.dev/progressive-web-apps/)

### API
- [JMA API](https://www.jma.go.jp/bosai/forecast/)
- [Open-Meteo](https://open-meteo.com/)
- [FlightAware AeroAPI](https://flightaware.com/commercial/aeroapi/)

### プロジェクト内ドキュメント
- [README.md](README.md) - プロジェクト概要
- [API_KEY_MANAGEMENT.md](API_KEY_MANAGEMENT.md) - セキュリティガイド
- [DATABASE_CLEANUP_SUMMARY.md](DATABASE_CLEANUP_SUMMARY.md) - DB整理履歴
- [PWA_SMARTPHONE_APP_GUIDE.md](PWA_SMARTPHONE_APP_GUIDE.md) - PWAインストール

---

## 🤝 開発ガイドライン

### コミット前のチェックリスト

```bash
# 1. APIキーが含まれていないか確認
git diff railway.json

# 2. 不要なファイルが含まれていないか確認
git status
git ls-files | grep "\.db$"   # DBファイルが0件であること

# 3. 変更した Python ファイルを構文チェック（必須）
python -m py_compile <変更したファイル>.py

# 4. 変更した GitHub Actions YAML を検証（必須）
python -c "import yaml; data=yaml.safe_load(open('.github/workflows/<変更したファイル>.yml', encoding='utf-8')); print('jobs:', list(data.get('jobs', {}).keys())); print('on:', data.get(True))"

# 5. コミット
git add <具体的なファイル名>   # git add . は使わない（意図しないファイルを含めない）
git commit -m "説明的なコミットメッセージ"
git push

# 6. Railway の動作確認（push 後5分以上待つ）
curl https://web-production-a628.up.railway.app/api/stats
```

### コーディング規約

- Python: PEP 8準拠
- 文字エンコーディング: UTF-8
- コメント: 日本語OK（ユーザー向けプロジェクト）
- Docstring: 英語推奨（機能説明）

### ⚠️ やってはいけないパターン（2026-05-30 追加）

以下は実際に問題を引き起こしたパターン。同じ失敗を繰り返さないこと。

#### 1. GitHub Actions `run:` ブロックにマルチライン Python を埋め込む

```yaml
# ❌ 壊れる: 列0から始まる行が YAML リテラルブロックを終了させる
run: |
  echo "$body" | python3 -c "
import sys, json         ← 列0 → YAMLパースエラー
d = json.load(sys.stdin)
"

# ✅ 正解: 1行に圧縮する
run: |
  echo "$body" | python3 -c "import sys,json; d=json.load(sys.stdin); print(d.get('key'))"
```

#### 2. GitHub Actions YAML で `needs: []`（空配列）を書く

```yaml
# ❌ 壊れる: GitHub Actions スキーマがリジェクトする
needs: []

# ✅ 正解: 依存がなければ needs フィールド自体を省略する
```

#### 3. Flask の admin エンドポイント内から自分自身に HTTP リクエスト

```python
# ❌ デッドロック: gunicorn 1ワーカーが外→内のリクエストで詰まる
@app.route('/admin/run-check')
def run_check():
    r = requests.get('https://web-production-a628.up.railway.app/api/stats')  # タイムアウト

# ✅ 正解: DB を直接クエリする
@app.route('/admin/run-check')
def run_check():
    conn = sqlite3.connect(db_path)
    row = conn.execute('SELECT COUNT(*) FROM cancellation_forecast').fetchone()
```

#### 4. subprocess で `python` コマンドを使う

```python
# ❌ Railway 環境で正しい Python が使われない場合がある
subprocess.run(['python', 'script.py'])

# ✅ 正解: sys.executable と絶対パスを使う
import sys, os
subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), 'script.py')])
```

#### 5. push 直後に Railway エンドポイントをテストする

```
push → すぐ curl → 古いコードが動いている → "バグが直っていない" と誤判断

✅ 正解: push 後5分待ってから確認する
Railway のビルドログで "Deploy successful" を確認してから実行する
```

#### 6. 航路リストをハードコードする（2026-05-31 追加）

```python
# ❌ 禁止: スクリプト内で航路リストを直書き
ferry_routes = ['wakkanai_oshidomari', 'wakkanai_kafuka', ...]
# 問題点:
# - 夏季限定の沓形-香深便が入らない（または誤って通年入る）
# - 存在しないキー（wakkanai_kutsugata 等）が紛れ込む
# - 年が変わっても誰も気づかず古いリストが使われ続ける

# ✅ 正解: 日付を渡して時刻表から動的取得
from jst_utils import get_active_routes_on
routes = get_active_routes_on(forecast_date)  # その日の運航便だけ返す
```

#### 7. 時刻表ファイルのパスに年をハードコードする（2026-05-31 追加）

```python
# ❌ 禁止: 年を直書き（2027年になると壊れる）
path = ref_dir / 'heartland_2026_timetable.json'
timetable = self._load_2026_timetable()

# ✅ 正解: year 変数＋ glob フォールバック
year = int(service_date[:4])
path = ref_dir / f'heartland_{year}_timetable.json'
if not path.exists():
    candidates = sorted(ref_dir.glob('heartland_????_timetable.json'), reverse=True)
    path = candidates[0]  # 最新年にフォールバック
# または jst_utils の get_timetable_sailings / get_active_routes_on をインポートして使う
```

#### 8. 存在しない航路キーを書く（2026-05-31 追加）

```python
# ❌ 絶対禁止: 稚内-沓形の直行便は存在しない
'wakkanai_kutsugata'
'kutsugata_wakkanai'

# ✅ 正しい沓形関連キー（夏季 6/1〜9/30 のみ）
'kutsugata_kafuka'   # 沓形→香深
'kafuka_kutsugata'   # 香深→沓形
```

**コミット前の禁止パターン検出コマンド（全部0件でOK）**:
```bash
grep -rn "wakkanai_kutsugata\|kutsugata_wakkanai" *.py
grep -rn "heartland_20[0-9][0-9]_timetable"       *.py
grep -rn "_load_2026_timetable\|_TIMETABLE_2026"   *.py
grep -rn "ferry_routes\s*=\s*\["                   *.py
```

#### 9. 飛行機予報で滑走路方位を間違える（2026-06-05 追加）

```python
# ❌ 絶対禁止: 利尻空港は南北滑走路ではない
RUNWAY_HEADING = 10   # 01/19（南北）← 間違い
RUNWAY_HEADING = 190  # 同上 ← 間違い

# ✅ 正解: 利尻空港 RWY07/25 = 東西方向
RUNWAY_HEADING_DEG = 70   # RWY07 = 070°

# 北風・南風が最悪横風（東西風はほぼ正面風）
# crosswind = wind_speed × sin(|70 - wind_dir| 0〜180に正規化)
```

#### 10. HAC通年便とANA夏季便を混同する（2026-06-05 追加）

```python
# ❌ 禁止: 全期間で同じ便を想定する
flights = ['HAC丘珠便', 'ANA新千歳便']  # ANA は夏季のみ！

# ✅ 正解: 日付で動的に就航便を取得
from flight_timetable_utils import get_active_flights_on
flights = get_active_flights_on(date_str)
# HAC は通年、ANA は 6/1〜9/30 のみ返す
```

**コミット前の飛行機予報禁止パターン検出（全部0件でOK）**:
```bash
grep -rn "RWY01\|RWY19\|runway.*=.*10\b\|runway.*=.*190\b" *.py
grep -rn "flight_routes\s*=\s*\["                           *.py
grep -rn "rishiri_flight_20[0-9][0-9]_timetable"            *.py
```

---

## 📞 サポート

### 問題が発生したら

1. **ログを確認**
   - Railway: Deployments → Logs
   - ローカル: コンソール出力

2. **APIエンドポイントをテスト**
   ```bash
   curl https://web-production-a628.up.railway.app/api/stats
   ```

3. **データベースを確認**
   ```bash
   railway run python -c "import sqlite3; print(sqlite3.connect('/data/ferry_weather_forecast.db').execute('SELECT COUNT(*) FROM weather_forecast').fetchone())"
   ```

4. **GitHub Issuesを検索**
   https://github.com/famosoyuhei/hokkaido_ferry_forecast/issues

---

## ✅ 最近の変更

### 2026-12-28: 穏やかな風でも波高2.5m以上でMEDIUMに達するよう冬季閾値を調整

#### **背景**
週次精度モニタリングで2026-12-20に8件のFalse Negative（見逃し）を検出。全便が
風速2.2〜12.6m/s（穏やか）・波高2.1〜3.7m（高め）の条件でCANCELLEDだったが、
予測はMINIMAL（スコア0）だった。実測値で再計算してもスコア24点（LOW止まり）で、
MEDIUM閾値（35点）に届かないことが判明し、単発の予報誤差ではなく閾値自体の
ギャップの可能性が浮上した。

#### **調査**
一時的な診断ワークフローで `/admin/export-accuracy-data` を2026-04-05以降の
信頼できる全期間で取得し、風速8m/s未満の便を波高帯で区切って欠航率を集計：

| 波高帯 | 件数 | 欠航 | 欠航率 |
|---|---|---|---|
| <1.5m | 2344 | 35 | 1.5% |
| 1.5-2.0m | 170 | 11 | 6.5% |
| 2.0-2.5m | 57 | 8 | 14.0% |
| **2.5-3.0m** | 22 | 10 | **45.5%** |
| **3.0m以上** | 6 | 5 | **83.3%** |

波高2.5m付近で欠航率が急上昇しており、該当日は4月から12月まで22日に分布し、
12/20限定の特殊事情ではなく通年の構造的パターンと確認した。旧ロジックは
2.0〜3.0mを単一区分（冬季+20点・非冬季+15点）として扱っており、この急上昇を
捉えられていなかった。

#### **対応**
`weather_forecast_collector.py` の `calculate_cancellation_risk()` と
`unified_accuracy_tracker.py` の `_calc_risk()` の両方に `wave >= 2.5` の
区分を追加（AGENTS.mdの「常に同期する」ルールに従う）：

- 冬季: `wave >= 2.5` で+30点（×1.2倍後=36点、MEDIUM閾値35を超える）
- 非冬季: `wave >= 2.5` で+25点（LOW相当。季節別の内訳データが無いため、
  MEDIUM到達まで引き上げるのは保守的に見送った）

既存の `wave >= 2.0` ・ `wave >= 3.0` の閾値は変更していない。風速の閾値も
変更していない。

#### **修正ファイル**
- [weather_forecast_collector.py](weather_forecast_collector.py) — `calculate_cancellation_risk()`
- [unified_accuracy_tracker.py](unified_accuracy_tracker.py) — `_calc_risk()`
- [AGENTS.md](AGENTS.md) — Ferry Risk Logic セクションに新しい波高区分を明記

#### **今後の確認事項**
- 来週以降の週次精度モニタリングで、冬季の8-12m/s帯の精度が維持されているか、
  また新たなFalse Negativeが減っているかを確認する。
- 非冬季（4〜10月）の波高2.5m以上での欠航率も、季節別データが蓄積され次第
  再検証し、MEDIUM到達が妥当か判断する。

---

### 2026-12-22: 経由便の経由港停泊時間を時刻表から算出（固定オフセットの廃止）

#### **背景**
`weather_forecast_collector.py` と `actual_weather_collector.py` の `_role_window(..., role='via')` は、
経由港（鴛泊経由・香深経由）の停泊時間帯を**航路ごとの固定分数**で決めていた
（例: `wakkanai_kafuka` は出航+100〜125分）。時刻表が変わると気象の割り当て時間帯がずれる。
実際、2027年の年末年始ダイヤ（PR #14 で追加）では、稚内06:55発の香深行き（鴛泊経由）について、固定値の 08:35〜09:00 が実際の停泊時間帯
08:35〜09:10（鴛泊09:10発）を取りこぼしていた。

#### **対応**
両コレクターに同一の `_via_stop_from_timetable()` を追加し、同日の時刻表から停泊時間帯を求めるようにした。
- **停泊開始** = 同じ出航時刻の `A_V` 区間便の到着時刻
- **停泊終了** = 経由便と同じ到着時刻の `V_B` 区間便の出航時刻
- どちらかの区間便が見つからない場合は従来の固定オフセットにフォールバック
- 時刻表は既存の `_load_timetable_for_year()`（年変数＋globフォールバック）経由で読み込み、年のハードコードなし

#### **変わった停泊時間帯**
| 便 | 旧（固定） | 新（時刻表） |
|----|-----------|-------------|
| 稚内→香深 06:55（鴛泊経由、2027年末年始） | 08:35〜09:00 | **08:35〜09:10** |
| 香深→稚内 16:25（鴛泊経由、2027年末年始） | 17:10〜17:35 | **17:05〜17:30** |

その他（2026年 10:10/13:25 鴛泊経由便、2027年 14:10/09:10 香深経由便）は変化なし。
2026〜2027年の全日を走査し、全経由便が時刻表から解決できる（フォールバック0件）ことを確認済み。

#### **注意点**
- 新しい経由便を時刻表 JSON に追加するときは、対応する区間便（`A_V` と `V_B`）も同じスケジュールに入っていること。
  入っていないと固定オフセットにフォールバックする。
- DBスキーマ・テーブル列の変更はなし。

#### **関連**
- PR #14: 2027年時刻表の追加
- PR #15: 香深経由便（`via_kafuka`）に香深の気象地点を付与
- PR #16: 本修正
- テスト: [test_via_port_assignment.py](test_via_port_assignment.py)

#### **修正ファイル**
- [weather_forecast_collector.py](weather_forecast_collector.py) — `_role_window()`, `_via_stop_from_timetable()`
- [actual_weather_collector.py](actual_weather_collector.py) — 同上
- [test_via_port_assignment.py](test_via_port_assignment.py) — 06:55便の 08:35〜09:10、フォールバックのケースを追加

---

### 2026-11-18: 冬季リスク判定の再有効化（11月の風速8-12m/s帯のFalse Negative対策）

#### **背景**
AI社員総動員のレビューで `/admin/analyze-threshold-accuracy`（直近14日間）を実行したところ、
風速8-12m/s帯の精度が58.3%（他帯は83-92%）と低く、2026-11-06/11-08/11-16の3日間で
風速7.0-10.2m/s・波高2.0-2.5mの条件下で欠航を見逃すFalse Negativeが18件発生していた
（False Positiveは2件のみ）ことが判明した。

#### **発見した事実**
- `weather_forecast_collector.py` の `calculate_cancellation_risk()` には、2026年2月に
  データ検証済みの冬季用閾値テーブル（風速8m/s起点、波高1.5m起点、×1.2倍率、
  HIGH/MEDIUM/LOW判定を60/35/15に引き下げ）が実装済みで**残っていた**。
- しかし `is_winter` の判定が「12月〜3月」のみで、11月は対象外だったため、
  11月の予報はすべて非冬季（風速10m/s起点）の閾値で計算されていた。
- `unified_accuracy_tracker.py` の `_calc_risk()` には冬季枝が存在せず、
  AGENTS.mdが要求する「両者は常に同期する」に違反していた
  （実際の予報には使われていない関数だが、将来再利用された場合に備えて同期した）。

#### **対応**
- `is_winter` の判定月を「12-3月」から「11-3月」に拡張（フェリー会社自身の
  冬ダイヤ切替日が11/1であることと整合）。
- `unified_accuracy_tracker.py._calc_risk()` に同一の冬季枝を追加し、同期した。
- 閾値の数値自体は新規に作らず、2026年2月に実データで検証済みの値をそのまま再利用した
  （2026年2月の教訓「誤ったデータで閾値調整しても意味がない」を踏まえ、今回は
  12項目のSpreadsheet Audit等でデータが健全であることを確認した上で適用）。
- 実測の既知FNケース（風速7.0-13.8m/s、波高2.0-3.0m）で再計算し、MINIMAL/LOW→LOW/MEDIUM/HIGHへの
  改善を確認。既知のFPケース（風速18.8m/s・波高3.1m、実際は運航）はMEDIUM→HIGHとより強く
  間違えるが、元々誤判定だった件数自体は増えない。

#### **今後の確認事項**
- 12月以降、`/admin/analyze-threshold-accuracy` を定期的に再実行し、風速8-12m/s帯の精度と
  False Positive件数の変化を追跡する。
- False Positiveが大きく増えた場合は、冬季の波高加点（特に1.5m起点の+10点）を見直す。

#### **修正ファイル**
- [weather_forecast_collector.py](weather_forecast_collector.py) — `calculate_cancellation_risk()`
- [unified_accuracy_tracker.py](unified_accuracy_tracker.py) — `_calc_risk()`
- [AGENTS.md](AGENTS.md) — Ferry Risk Logic セクションに冬季テーブルを明記

---

### 2026-02-18: 季節調整機能の実装（冬季リスク判定の改善）

#### **背景**
精度追跡の結果、直近10日間で精度が大きくバラついている（85.6% ↔ 1.1%）ことが判明。特に2026-02-16は精度1.1%という異常値を記録。

#### **原因分析**

**2026-02-16の異常精度（1.1%）の原因**:
- 全6ルートで「LOW」リスクと予測
- 実際は全6ルート「MOSTLY_CANCELLED」（ほぼ全便欠航）
- 風速12m/s程度でも冬季は欠航するが、システムは「LOW」と判定

**現在のリスク判定の問題点**:
1. 閾値が固定（風速15m/s未満 → MINIMAL）
2. 季節を考慮していない（冬も夏も同じ基準）
3. 利尻・礼文の冬季の厳しさを過小評価

#### **実装した改善策**

**1. 季節調整システム**
```python
# 冬季判定（12月-3月）
is_winter = month in [12, 1, 2, 3]

# 季節倍率（冬季は1.2倍）
seasonal_multiplier = 1.2 if is_winter else 1.0
```

**2. 冬季専用の低い閾値**

| 条件 | 冬季スコア | 夏季スコア | 変更内容 |
|------|-----------|-----------|----------|
| 風速12m/s | **25点** | 10点 | 新規追加（冬季のみ） |
| 風速8m/s | **15点** | 0点 | 新規追加（冬季のみ） |
| 波高1.5m | **10点** | 0点 | 新規追加（冬季のみ） |
| 波高2.0m | **20点** | 15点 | 冬季は+5点 |
| 波高3.0m | **35点** | 30点 | 冬季は+5点 |

**3. リスクレベル判定閾値の引き下げ**

| レベル | 修正前 | 修正後 | 変更 |
|--------|--------|--------|------|
| HIGH | ≥70 | **≥60** | -10点 |
| MEDIUM | ≥40 | **≥35** | -5点 |
| LOW | ≥20 | **≥15** | -5点 |

#### **期待される効果**

**修正前（2026-02-16のケース）**:
- 風速12m/s、波高1.8m
- スコア: 10点（風速のみ）
- 判定: **MINIMAL** ❌

**修正後（同条件、冬季）**:
- スコア: (25点[風速] + 10点[波高]) × 1.2 = **42点**
- 判定: **MEDIUM** ✅

#### **検証方法**

次回の気象データ収集（UTCで00/06/12/18時）から新ロジックが適用されます。以下で効果を検証：

```bash
# 1週間後（2026-02-25頃）に精度再評価
curl https://web-production-a628.up.railway.app/admin/analyze-accuracy

# 期待値：
# - 冬季の精度安定化（60-85%の範囲）
# - 1.1%のような異常値の解消
# - 総合精度75% → 85%への改善
```

#### **修正ファイル**
- [weather_forecast_collector.py](weather_forecast_collector.py) - `calculate_cancellation_risk()`に季節調整を実装
- [improved_risk_calculation.py](improved_risk_calculation.py) - テスト用スタンドアロン版（新規）
- [investigate_bad_day.py](investigate_bad_day.py) - 低精度日の調査ツール（新規）
- コミット: 5c0f320

#### **閾値精度分析結果（2026-02-18 実行）**

`analyze_threshold_accuracy.py`による過去14日間の分析:

**風速帯別精度**:
```
風速範囲    予測数    正解数    精度      欠航数    欠航率
8-12 m/s    6件      0件      0.0%     6件      100%
12-15 m/s   6件      0件      0.0%     6件      100%
15-20 m/s   12件     0件      0.0%     12件     100%
20-25 m/s   6件      0件      0.0%     6件      100%
25-30 m/s   18件     18件     100.0%   18件     100%
30+ m/s     24件     24件     100.0%   24件     100%
```

**重要な発見**:
- **風速8-25 m/s**: 精度0%（全て欠航したが、予測がLOW/MINIMALだった）
- **風速25+ m/s**: 精度100%（HIGH予測が的中）
- **臨界点**: 25 m/s付近に明確な境界線

**False Negative（予測不足）分析**:
- 30件の予測失敗すべてが False Negative
- False Positive（過剰予測）: **0件**
- 平均条件: **風速16.9 m/s、波高1.5 m**
- 旧ロジック判定: LOW/MINIMAL（20点以下）
- 実際の結果: 欠航

**データ駆動型の推奨**:
1. **冬季の風速閾値を15 m/sに引き下げ**
   - 現状: 20 m/s以上でMEDIUM
   - 推奨: **15 m/s以上でMEDIUM**
2. **季節乗数の適用** (1.2倍)
3. **False Positiveは0件** → 保守的すぎる心配なし

**新ロジックとの整合性確認**:
- 新ロジック: 冬季15 m/s = 35点 × 1.2 = **42点 = MEDIUM** ✅
- データ推奨: 15 m/s以上をMEDIUM ✅
- **完全に一致** - 実装が正しいことを証明

関連ファイル:
- [analyze_threshold_accuracy.py](analyze_threshold_accuracy.py) - 閾値分析ツール（新規）
- コミット: a27285e

---

### 2026-02-12: 精度追跡システムのバグ修正と検証完了

#### **背景**
精度追跡システムが動作していたが、異常な精度値（5000%超）と予測データの大量喪失（38%）が発覚。

#### **発見した3つの重大なバグ**

**1. パーセント表示の二重計算**
- **問題**: `analyze_accuracy.py`が`accuracy * 100`を実行
- **原因**: `unified_accuracy_tracker.py`で既に100倍してDBに保存済み
- **結果**: 精度79.4%が7940%と表示される異常値
- **修正**: `analyze_accuracy.py:75`で`* 100`を削除
- **コミット**: 3c764af

**2. DISTINCT による予測データ喪失（38%）**
- **問題**: 同じ日・同じ航路で複数の予測（forecast_hour別）があり、DISTINCTで1つに絞られる
  - 例：2026-02-11は12,834件の予測 → DISTINCT後7,932件（4,902件喪失）
- **原因**: `unified_accuracy_tracker.py:147-158`で`SELECT DISTINCT`を使用
- **修正**: 最新の予測（forecast_hour最大値）のみを取得するよう変更
  ```sql
  -- 修正前: DISTINCT
  SELECT DISTINCT forecast_for_date, route, risk_level...

  -- 修正後: 最新予測を取得
  SELECT cf.* FROM cancellation_forecast cf
  INNER JOIN (
      SELECT forecast_for_date, route, MAX(forecast_hour) as max_hour
      FROM cancellation_forecast
      WHERE forecast_for_date = ?
      GROUP BY forecast_for_date, route
  ) latest ON...
  ```
- **コミット**: 9102240

**3. データベーステーブル名の不一致**
- **問題**: `improved_ferry_collector.py`が`ferry_status_enhanced`に保存、`unified_accuracy_tracker.py`が`ferry_status`を参照
- **結果**: 実運航データが0件として扱われる
- **修正**: `unified_accuracy_tracker.py:180`で正しいテーブル名に変更
- **コミット**: 1f1696a

#### **検証ツール作成**

デバッグと検証のため3つのツールを作成：

1. **check_route_names.py**
   - 予測データと実運航データのルート名マッピングを確認
   - 結果：6ルート完全一致（kafuka-wakkanai, oshidomari-wakkanai等）

2. **check_prediction_count.py**
   - DISTINCT有無での予測件数差分を確認
   - 結果：DISTINCTで38%のデータ喪失を発見

3. **debug_accuracy_data.py**
   - 日別の予測数・実運航数を確認
   - 結果：テーブル名の不一致を発見

#### **修正後の精度結果**

| 日付 | 予測数 | 正解数 | 精度 | F1スコア |
|------|--------|--------|------|----------|
| 2026-02-07 | 11,058 | 10,068 | **91.0%** | 0.953 |
| 2026-02-08 | 11,022 | 8,520 | 77.3% | 0.872 |
| 2026-02-09 | 10,428 | 8,082 | 77.5% | 0.873 |
| 2026-02-10 | 2,844 | 1,578 | 55.5% | 0.714 |
| 2026-02-11 | 522 | 222 | 42.5% | 0.597 |

**総合精度: 79.4%**（35,874件中28,470件正解）

#### **現状の課題**

直近の精度低下（42.5%）の原因：
- システムは**LOW/MINIMAL**（低リスク）と予測
- 実際は**MOSTLY_CANCELLED**（ほぼ全便欠航）
- 冬季の厳しい天候（風速30m/s超）を過小評価

**次のアクション**:
- Phase 3: 機械学習による閾値最適化が必要
- 現在のリスク判定基準（風速15m/s→LOW、20m/s→MEDIUM）が甘すぎる
- 冬季は閾値を下げる（例：風速12m/s→MEDIUM、18m/s→HIGH）

#### **修正ファイル一覧**
- [analyze_accuracy.py](analyze_accuracy.py) - パーセント計算修正
- [unified_accuracy_tracker.py](unified_accuracy_tracker.py) - 最新予測取得、テーブル名修正
- [check_route_names.py](check_route_names.py) - ルート名検証ツール（新規）
- [check_prediction_count.py](check_prediction_count.py) - DISTINCT検証ツール（新規）
- [forecast_dashboard.py](forecast_dashboard.py) - デバッグエンドポイント追加

---

### 2026-01-20: GitHub Actions完全自動化（Railway Cron問題の最終解決）

#### **背景**
Railway Cronが何度試しても動作せず、データ収集の自動化が不安定だった。

#### **解決策**
GitHub Actionsで完全自動化を実現。Railway CLIを使って直接Railway上でスクリプト実行。

#### **実装内容**

**1. 精度追跡ワークフローの改善**
- ファイル: `.github/workflows/unified-accuracy-tracking.yml`
- 変更点:
  ```yaml
  # 自動スケジュールを再有効化
  schedule:
    - cron: '0 22 * * *'  # 毎日 07:00 JST

  # Railway CLI で直接実行（エンドポイント経由より確実）
  railway link hokkaido-ferry-forecast --environment production
  railway run python unified_accuracy_tracker.py
  ```

**2. セットアップ要件**
- GitHub Secrets に `RAILWAY_TOKEN` を設定（初回のみ）
- Railway Webダッシュボードでトークン作成
- 手動トリガーでテスト可能

**3. メリット**
- ✅ Railway Cronの問題を完全回避
- ✅ 確実な毎日自動実行（GitHub Actionsは信頼性が高い）
- ✅ 実行履歴とログが見える
- ✅ エラー時は自動メール通知
- ✅ アーティファクト保存（accuracy_report.txt）

**4. ドキュメント更新**
- `GITHUB_ACTIONS_SETUP.md` に詳細手順を追加
- Railway CLIトークン取得方法
- GitHub Secrets設定手順
- トラブルシューティング

**5. 関連ファイル**
- [.github/workflows/unified-accuracy-tracking.yml](.github/workflows/unified-accuracy-tracking.yml)
- [GITHUB_ACTIONS_SETUP.md](GITHUB_ACTIONS_SETUP.md)
- [unified_accuracy_tracker.py](unified_accuracy_tracker.py)

**次のステップ**:
1. RAILWAY_TOKEN を GitHub Secrets に設定
2. 手動トリガーでテスト実行
3. 1週間データ蓄積を監視
4. Phase 3（機械学習）に進む

---

### 2026-01-19 (夜): 統合精度追跡システム実装（Phase 1-2）

#### **新規システム: unified_accuracy_tracker.py**
包括的な精度追跡システムを実装。複数データベースを統合して精度計算を自動化。

**主な機能**:
1. **データベース統合**
   - `ferry_weather_forecast.db`: 予測データ
   - `heartland_ferry_real_data.db`: 実運航データ
   - 自動マッチングで精度計算

2. **高度な精度メトリクス**
   - 混同行列（TP, TN, FP, FN）
   - 適合率（Precision）: 欠航予測の的中率
   - 再現率（Recall）: 実際の欠航を予測できた割合
   - F1スコア: 精度の総合指標

3. **新規データベーステーブル**
   - `unified_operation_accuracy`: 予測 vs 実績の詳細記録
   - `unified_daily_summary`: 日別精度サマリー
   - `risk_level_accuracy`: リスクレベル別精度分析

**GitHub Actions統合**:
- ワークフロー: `.github/workflows/unified-accuracy-tracking.yml`
- 実行: 毎日07:00 JST（実運航データ収集の1時間後）
- 自動化: データベースダウンロード → 精度計算 → アップロード
- レポート: アーティファクト保存（30日間）

**戦略ドキュメント**:
- `ACCURACY_IMPROVEMENT_STRATEGY.md`作成
- 5フェーズの実装計画
- 複数気象データソース統合
- 機械学習による閾値最適化
- コスト分析と期待効果

**次のステップ**:
- データ蓄積の監視（1週間）
- Phase 3実装準備（機械学習導入）
- 実測気象データ収集の追加

---

### 2026-01-19 (昼): UI改善と日本時間対応（重要）

#### 1. **「次の便の予報」機能実装**
   - 問題：全便出航後も「本日の運航予報」を表示していた
   - 解決：`get_next_sailings()`メソッドを実装
     - 現在時刻以降の本日便があれば表示
     - 全便出航済みなら翌日の最初の便を表示
     - タイミングラベル表示（「本日 06:55発」「明日 06:55発」）
   - ファイル：`forecast_dashboard.py:186-278`, `templates/forecast_dashboard.html:464-510`

#### 2. **日本時間(JST)対応（最重要）** ⚠️
   - **問題**：Railwayサーバーは**UTC時刻**で動作
     - 表示時刻が9時間古い（例：UTC 10:57 → JST 19:57）
     - 「次の便」判定が9時間ズレる

   - **解決**：`pytz`ライブラリでJST明示
     ```python
     import pytz
     jst = pytz.timezone('Asia/Tokyo')
     current_datetime = datetime.now(jst)  # 必須！
     ```

   - **変更箇所**：
     - `forecast_dashboard.py:186-199` - `get_next_sailings()`
     - `forecast_dashboard.py:414-416` - `index()`表示時刻
     - `requirements.txt` - `pytz>=2023.3`追加

   - **重要な注意点**：
     - ❌ `datetime.now()` → RailwayではUTC時刻
     - ✅ `datetime.now(pytz.timezone('Asia/Tokyo'))` → JST時刻
     - データ収集スクリプトも同様に注意が必要

#### 3. **UIシンプル化**
   - トップページの7日間予報グリッドを削除（ユーザー要望）
   - 3ステップ便選択システムを維持
   - リスクガイドとデータ統計を保持

#### 4. **キャッシュ制御強化**
   - HTML meta tags + Flask response headers
   - ブラウザキャッシュによる古いデータ表示を防止

---

### 2026-01-01: Railway本番環境セットアップ完了

1. **Railwayへの統一**
   - RenderからRailwayに本番環境を移行
   - 理由：Volume、Cron Jobs、常時起動が無料で使える
   - Renderは永続ディスク($3/月) + Cron($7/月) = $10/月かかる

2. **Volume設定**
   - Mount Path: `/data`
   - 環境変数: `RAILWAY_VOLUME_MOUNT_PATH=/data`
   - データベースを永続化

3. **重要な修正：GitHubからDBファイルを削除**
   - 問題：`ferry_weather_forecast.db`がGit管理されていた
   - 影響：デプロイごとに古いDBで上書きされ、Volumeの新データが消える
   - 解決：`git rm --cached ferry_weather_forecast.db`で削除
   - 現在：Volumeのみでデータ管理

4. **セキュリティ強化**
   - FlightAware APIキーを`railway.json`から削除
   - `railway_local.json`に移動（gitignore追加）
   - `.env.example`と`API_KEY_MANAGEMENT.md`を作成

5. **コード整理**
   - 67個のレガシースクリプトをアーカイブ
   - 本番ファイルを7個に集約

6. **データベース統合**
   - 11個のDBを3個に統合
   - 8個のレガシーDBをバックアップ

7. **ドキュメント整備**
   - このCLAUDE.mdを作成
   - DATABASE_CLEANUP_SUMMARY.mdを作成

---

**最終更新日**: 2026-12-22
**メンテナー**: 利尻島フェリー予報プロジェクト
**ライセンス**: Private（商用利用）

---

### 2026-04-19: 精度追跡システムの抜本的修正と実測データ基盤の構築

#### **背景と根本的問題の発見**

精度追跡が「予報気象」vs「実際の運航」という比較をしていた。これは本質的に無意味。
- 予報風速 42.8 m/s（実際は 6.0 m/s）→ モデルが「HIGH」と判定 → フェリーは通常運航 → False Positive
- 気象予報の誤差がそのまま精度の誤差として計上される

**正しいアプローチ（Hindcast 精度）**:
実測気象データ → リスクモデル → 実際の運航結果と比較

#### **修正1: フェリースクレイパーのバグ修正（2026-04-05）**

**問題**: `if "欠航" in response.text` → ページタイトルに「欠航」が含まれるため常にTrueになり、全便欠航と誤記録

**修正**: CSS クラスで便ごとの状態を個別にパース
```python
# 修正後: <td class="kbn_td"><span> で便ごとに判定
for th in soup.find_all('th', attrs={'colspan': '2'}):
    direction = th.get_text(strip=True)  # "稚内→鴛泊" など
    for tr in table.find_all('tr'):
        status_span = kbn_td.find('span')
        status = status_span.get_text(strip=True)  # '運航' or '欠航'
        is_cancelled = 1 if status == '欠航' else 0
```

**影響**: このバグ修正以前のデータ（2026-04-05以前）は全て欠航フラグが誤り。精度計算には **2026-04-05以降のデータのみ使用すること**。

#### **修正2: 波高の実測値取得（Marine API）**

**問題**: `wave_height` が常にデフォルト値 `1.5m` に固定されていた（Open-Meteo Forecast APIは波高パラメータなし）

**修正**: `weather_forecast_collector.py` に Marine API を追加
```python
self.openmeteo_marine_url = "https://marine-api.open-meteo.com/v1/marine"
# 時間ごとに wave_height を取得、デフォルトを1.5→Noneに変更
```

**影響**: 波高が1.5m固定から実際の値（例: 0.76〜1.40m）に変わり、リスク計算が正確になった。

#### **修正3: リスクロジックの単純化（seasonal complexity を廃止）**

**問題**: 季節調整（冬季1.2倍）を導入したが、誤った欠航データ（バグによる全欠航）で閾値チューニングを繰り返し、かえって精度が悪化する「堂々巡り」に陥った

**対応**: 季節調整を撤廃し、シンプルなオリジナルロジックに戻す
```python
# 現在のリスクロジック（weather_forecast_collector.py）
if wind_speed >= 35:   risk_score += 70
elif wind_speed >= 30: risk_score += 60
elif wind_speed >= 25: risk_score += 50
elif wind_speed >= 20: risk_score += 35
elif wind_speed >= 15: risk_score += 20
elif wind_speed >= 10: risk_score += 10
# 波高は2.0m以上のみカウント（Marine API実測値）
if wave_height >= 4.0:   risk_score += 40
elif wave_height >= 3.0: risk_score += 30
elif wave_height >= 2.0: risk_score += 15
```

**教訓**: 誤ったデータで閾値調整しても意味がない。まず正しいデータを得てから調整する。

#### **修正4: 実測気象収集システムの構築**

**新規ファイル**: `actual_weather_collector.py`
- Open-Meteo Archive API（ERA5 再解析）から実測風速・視程を取得
- Marine Archive API から実測波高を取得
- `actual_weather` テーブル（`ferry_weather_forecast.db`）に保存
- 毎日 07:30 JST に前日分を自動収集（GitHub Actions）

**スキーマ**:
```sql
actual_weather (
    date TEXT, hour INTEGER,
    wind_speed REAL, wave_height REAL, visibility REAL,
    collected_at TEXT,
    UNIQUE(date, hour)
)
```

#### **修正5: Hindcast 精度追跡への移行**

`unified_accuracy_tracker.py` を改修：
1. `actual_weather` テーブルから実測気象を取得
2. 実測値でリスクスコアを計算（hindcast）
3. hindcast リスク vs 実際の運航結果を比較

```python
def _calc_risk(self, wind, wave, vis):
    """実測値でリスク計算（weather_forecast_collectorと同一ロジック）"""
    ...
    return risk, score  # 'HIGH'/'MEDIUM'/'LOW'/'MINIMAL', score
```

**効果（2026-04-19 実測）**: 実測風速 6.0 m/s、波高 0.85 m → MINIMAL → 全便運航 → **100% 正確**

#### **修正6: 歴史的実測データのバックフィル**

**新規ファイル**: `backfill_actual_weather.py`
- デフォルト: 2025-10-01（開発開始）〜 前日
- 30日チャンクで Archive/Marine API を呼び出し
- 実行方法: `python backfill_actual_weather.py [start_date] [end_date]`
- Railway エンドポイント: `/admin/run-backfill?start=2025-10-01`

**結果**: 2025-10-01〜2026-04-18 の **200日分・4,800件** の実測データを収集完了。

#### **修正7: ferry_status_enhanced の重複レコード防止**

**問題**: テーブルに UNIQUE 制約がなく、スクレイパーが1日複数回実行されると同じ便の記録が重複（例: 2026-04-08 は 20 件 = 10件 × 2回）

**修正** (`improved_ferry_collector.py`):
```python
# 既存重複を削除（最新IDを残す）
cursor.execute('''
    DELETE FROM ferry_status_enhanced
    WHERE id NOT IN (
        SELECT MAX(id) FROM ferry_status_enhanced
        GROUP BY scrape_date, route, departure_time
    )
''')
# 以降の重複防止
cursor.execute('''
    CREATE UNIQUE INDEX IF NOT EXISTS idx_ferry_status_unique
    ON ferry_status_enhanced (scrape_date, route, departure_time)
''')
# INSERT → INSERT OR REPLACE に変更
```

**効果**: 2026-04-08 の重複が 20件 → 10件 に解消。

#### **新規管理エンドポイント（forecast_dashboard.py）**

| エンドポイント | 用途 |
|--------------|------|
| `/admin/run-backfill?start=YYYY-MM-DD` | 実測気象の一括バックフィル |
| `/admin/run-bulk-accuracy?start=YYYY-MM-DD&end=YYYY-MM-DD` | 複数日の精度一括再計算 |
| `/admin/ferry-status-raw?date=YYYY-MM-DD` | ferry_status_enhanced の生データ参照 |

#### **GitHub Actions の改善**

全ワークフローにリトライロジックを追加（Railway の起動タイミング問題対策）:
```bash
MAX_RETRIES=3
RETRY_DELAY=30
for i in $(seq 1 $MAX_RETRIES); do
    response=$(curl ...)
    if [ "$http_code" = "200" ]; then exit 0; fi
    sleep $RETRY_DELAY
done
```

新規ワークフロー: `actual-weather-collection.yml`（毎日 07:30 JST）

#### **精度追跡の現状（2026-04-19 時点）**

信頼できるデータ期間: **2026-04-05以降**（スクレイパー修正後）

| 期間 | 精度 | 備考 |
|------|------|------|
| 直近7日（04/12〜18） | **100%** | FP=0, FN=0 |
| 04-07 | 66.7% | 午後便のみ欠航（風が午後に強まった） |
| 04-08 | 100% | 重複解消後（午前欠航/午後運航） |
| 04-09 | 66.7% | LOW条件での一部欠航 |
| 04-10〜11 | 0% | 全便欠航（気象外理由推定：季節ダイヤ切替？） |

**気象外欠航について**: 稚内〜利尻・礼文は4月上旬に冬→夏ダイヤ切り替えで数日運休することがある。これは気象モデルで予測不可能。データ蓄積で毎年のパターンとして把握できるようになる見込み。

#### **unified_accuracy_tracker.py の日付範囲対応**

`main()` が日付引数に対応:
```bash
python unified_accuracy_tracker.py                        # 昨日のみ（デフォルト）
python unified_accuracy_tracker.py 2026-04-05            # 指定日
python unified_accuracy_tracker.py 2026-04-05 2026-04-18 # 期間指定
```

---

## 🚀 クイックスタート（Claude Code向け）

Claude Codeでこのプロジェクトを扱う際は：

1. **本番環境URL**: https://web-production-a628.up.railway.app/
2. **主要ファイル**: 7個のPythonスクリプトのみ（他はアーカイブ済み）
3. **データベース**: 3個のみ（`ferry_weather_forecast.db`, `heartland_ferry_real_data.db`, `notifications.db`）
4. **セキュリティ**: `railway.json`にAPIキーを含めない（`railway_local.json`使用）
5. **テスト**: `/api/stats`でデータ確認可能
6. **AI社員ルール**: `docs/ai_employees/` 参照。自律実行（Codex向け）ルールは `AGENTS.md`。

**注意**: Railway Cronジョブが管理画面に表示されない場合は、Railway CLIでの手動実行が必要です。
