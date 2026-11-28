# DecisionOps

Self-hosted AI Decision Platform. CSVなどの構造化データと、標準テンプレート＋組織独自の判断基準を使い、判断支援結果（YES / NO / HOLD）、根拠、追加確認事項、改善提案を返します。

> **重要**: DecisionOpsは意思決定支援ツールです。AI出力を人間の最終判断の代替にしません。特にHR Packは評価文書・根拠の品質レビューを目的とし、採用、解雇、昇進、報酬、個人の能力順位付けを自動決定しません。

## 現在の実装範囲

- React + TypeScript + ViteのWeb UI
- Python + FastAPI API
- Docker Composeによるローカル起動
- PdM Prioritization / HR Evaluation Reviewの2つのDecision Pack
- CSVアップロード、プレビュー、最大500行の同期判定、結果表示、CSVエクスポート
- Mock Provider（外部通信なし）
- OpenRouter Provider（APIキー設定時）
- Jev Providerの差し替え用インターフェース（現状は未接続）
- Supabase/PostgreSQL向けの冪等SQLスキーマ
- 人間レビューAPI

### MVPの制約

この初期コードは**ローカルで体験できるモック優先の足場**です。DBへの永続化、Supabase Auth、workspace単位の認可、バックグラウンドジョブ、監査ログへの書き込み、暗号化ファイル保管はまだ接続していません。現在のrun履歴はAPIプロセス内メモリに保持され、API再起動で消えます。実データ・本番の人事データを投入しないでください。

## アーキテクチャ

```text
Browser (React / TypeScript)
        |
        v
FastAPI (/api/v1)
        |
        +-- CSV preview / validation
        +-- Decision service
        |      +-- deterministic checks
        |      +-- Decision Pack definitions
        |      +-- Provider interface
        |              +-- Mock (default)
        |              +-- OpenRouter (optional)
        |              +-- Jev (placeholder)
        |
        +-- In-memory run store (MVP only)

Supabase / PostgreSQL schema: migration/001_initial_schema.sql
```

### 技術スタック

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript, Vite |
| Backend | Python 3.12, FastAPI, Pydantic |
| AI Gateway | OpenRouter API (optional) |
| Decision provider | Mock / OpenRouter / Jev adapter placeholder |
| Database target | Supabase PostgreSQL |
| Local runtime | Docker Compose |
| Hosting | Vercel (Static + Python Function) |

## Vercelへのデプロイ

リポジトリルートの `vercel.json` により、1つのVercelプロジェクトでフロントエンドとAPIの両方が動きます。

```text
Vercel
 ├─ Static (frontend/dist)          … npm --prefix frontend run build
 └─ Python Function (api/index.py)  … /api/* をFastAPI (backend/app) にrewrite
```

1. Vercelでこのリポジトリをインポートします。**Root Directoryはリポジトリルートのまま**にしてください（Framework Preset / Build設定は `vercel.json` が上書きします）。
2. 必要に応じてEnvironment Variablesを設定します（未設定なら `DECISIONOPS_PROVIDER=mock` で動作します）。
   - `DECISIONOPS_PROVIDER` = `mock` / `openrouter`
   - `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` など（OpenRouter利用時のみ）
3. デプロイ後、以下で確認できます。
   - Web: `https://<project>.vercel.app/`
   - Health: `https://<project>.vercel.app/api/v1/health`
   - API docs: `https://<project>.vercel.app/api/docs`

CLIから行う場合:

```bash
npx vercel
```

フロントエンドとAPIは同一オリジンなので `VITE_API_BASE_URL` やCORS設定は不要です（APIを別ホストに置く場合のみ `VITE_API_BASE_URL` を設定）。

### Vercel上での制約

- **run履歴はメモリ保持**のため、関数インスタンス間で共有されず、短時間で消えます。`GET /runs/{run_id}` と人間レビューAPIは同じインスタンスに当たった場合のみ動作します（現在のUIはこれらを使っていません）。永続化はSupabase接続フェーズで対応します。
- リクエスト/レスポンスの上限（4.5MB）に合わせ、CSVアップロードは**最大4MB**です。
- 関数の最大実行時間は `vercel.json` の `maxDuration`（60秒）です。OpenRouter利用時はレコードを並列（`PROVIDER_CONCURRENCY`、既定8）で評価しますが、行数が多いとタイムアウトする可能性があります。
- Python依存関係はルートの `requirements.txt`（実行時のみ）で管理します。`backend/requirements.txt` はローカル/Docker用です。

## ローカル起動

### Docker Compose（推奨）

```bash
cp .env.example .env
docker compose up --build
```

- Web: http://localhost:5173
- API: http://localhost:8000
- API docs: http://localhost:8000/api/docs

初期値は `DECISIONOPS_PROVIDER=mock` です。外部AIへの通信は行いません。`.env` は任意で、無い場合もMock設定で起動します。

ブラウザは同一オリジンの `/api` を呼び、Vite dev serverが `backend` コンテナ（`http://backend:8000`）へプロキシします（Vercelと同じ構成）。

テスト（`tests/test_vercel_entry.py` はコンテナ内では `api/` が無いためskipされます）:

```bash
docker compose exec backend pytest -q
```

### OpenRouterを使う場合

`.env` を編集します。

```dotenv
DECISIONOPS_PROVIDER=openrouter
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openai/gpt-4.1-mini
OPENROUTER_ZDR=true
OPENROUTER_DATA_COLLECTION=deny
```

その後、再起動します。

```bash
docker compose up --build
```

OpenRouter APIキーは**FastAPI側だけ**に設定します。ブラウザに公開しないでください。OpenRouterのZDR指定は外部送信をなくすものではありません。送信対象のデータ、利用モデル、実際の推論プロバイダーのデータ保持・処理地域・契約条件を確認してください。モデルやプロバイダーによってStructured Outputs対応状況は異なります。

公式ドキュメント:
- OpenRouter API: https://openrouter.ai/docs/api-reference/overview
- Provider routing: https://openrouter.ai/docs/features/provider-routing
- Structured Outputs: https://openrouter.ai/docs/features/structured-outputs
- Data policy / ZDR: https://openrouter.ai/docs/features/zdr
- Models catalog: https://openrouter.ai/models

### Jevについて

Jevは `backend/app/providers/jev.py` にProviderのプレースホルダーを用意しています。Jevの公式API/SDK、モデルID、認証方式、ライセンス、OpenRouter経由で利用できるかは接続前に確認してください。現時点では未接続であり、`DECISIONOPS_PROVIDER=jev` は501相当のエラーになります。Jevの利用を前提にしない状態でもMock / OpenRouterで開発できます。

Jevの情報確認先（実際に採用する前に公式情報・ライセンスを再確認）:
- https://github.com/feder-cr/jev
- https://github.com/jaredpalmer/kev

### Supabase / PostgreSQL

本リポジトリにはSupabase PostgreSQL向けの初期スキーマを用意しています。

- `migration/001_initial_schema.sql`: テーブル、FK、制約、インデックス、RLS有効化
- `seed/001_default_packs.sql`: workspace作成後に使う任意のPack seed例

Supabase SQL Editorで `migration/001_initial_schema.sql` を実行してください。SQLは `IF NOT EXISTS` / `CREATE OR REPLACE`相当の方針で再実行可能にしています。seedはworkspace IDが必要なため、プレースホルダーを置換して実行します。

**注意:** 現在のFastAPIコードはSupabaseに接続していません。SQLは次フェーズで永続化を実装するためのスキーマです。Supabase接続時にはSupabase Auth、workspace membership検証、RLS policyを必ず実装してください。初期SQLではRLSを有効にし、anon/authenticated向けの広いアクセスpolicyは意図的に作成していません。

Supabase docs: https://supabase.com/docs

## API

Base URL: `http://localhost:8000/api/v1`（Vercelでは `https://<project>.vercel.app/api/v1`）

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/packs` | Decision Pack一覧 |
| GET | `/packs/{pack_id}` | Pack詳細 |
| POST | `/datasets/preview` | CSVアップロード・プレビュー（multipart `file`） |
| POST | `/runs` | Decision実行 |
| GET | `/runs/{run_id}` | 実行結果取得 |
| POST | `/results/{run_id}/{result_index}/review` | 人間レビュー登録 |

`POST /runs` example:

```json
{
  "pack_id": "pdm-prioritization",
  "records": [
    {
      "initiative": "Checkout improvements",
      "customer_impact": 8,
      "business_impact": 9,
      "development_effort": 3,
      "strategic_fit": 8
    }
  ]
}
```

HR CSV example:

```csv
record_id,evaluation_comment,goal_achievement,evidence_specificity,reproducibility,team_contribution
E-001,"新規顧客を獲得し、受注プロセスを改善した",110,4,3,3
```

HR Packは `evaluation_comment` の具体性と評価根拠のレビュー用途です。数値項目は将来のcriteria mapping実装で明示的に定義してください。現在のモックはデモ用ヒューリスティックであり、評価妥当性を保証しません。

## Decision Pack

Pack定義は `backend/app/packs/definitions.py` にあります。現在はPython定義ですが、次の段階で `decision-packs/<pack-id>/manifest.yaml`、criteria、prompt、JSON Schemaへ外出しする想定です。

- `pdm-prioritization`: 顧客インパクト、事業インパクト、開発工数、戦略整合性
- `hr-evaluation-review`: 目標達成の根拠、成果の具体性、再現性、チーム貢献の根拠

## データ保護・セキュリティ上の注意

- Mock providerは外部通信しません。
- OpenRouter providerは入力レコードを外部APIに送信します。
- HRでは氏名、社員番号、連絡先など不要な直接識別子を送信しないデータ最小化を行ってください。ただし自由記述から個人を特定できる場合があります。
- 本番利用前に認証、認可、RLS、APIキー暗号化、秘密情報管理、監査ログ、バックアップ/削除ポリシー、CSVサイズ/行数上限、レート制限を実装してください。
- CSVは信頼できない入力として扱います。将来のLLM連携ではCSV内の文章を命令として扱わないようプロンプトインジェクション対策を維持してください。
- HRの出力は人間によるレビュー必須です。人事上の最終判断を自動化する用途には使用しないでください。

## 開発

Backend:

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

`vite dev` は `/api` を `http://localhost:8000` にプロキシします（変更する場合は `VITE_DEV_API_PROXY`）。

## ライセンス方針

現時点ではライセンス未確定です。公開前に採用ライセンスを確定し、`LICENSE` を追加してください。候補はApache-2.0（採用・再利用を促進）、AGPL-3.0（ネットワーク経由の改変提供にもソース公開義務が及び得る）、BSL 1.1（一定期間の利用条件を設定）です。商用版の提供、コントリビューターの著作権、第三者OSSのライセンス・NOTICEを法務確認してから公開します。

## ディレクトリ

```text
api/            Vercel Python Function entrypoint (FastAPIを公開)
frontend/       React + TypeScript UI
backend/        FastAPI application
migration/      Supabase PostgreSQL migrations (idempotent SQL)
seed/           Optional seed SQL
docs/           Product / technical docs
README.md       Setup and architecture
ROADMAP.md      Next actions and growth plan
```
