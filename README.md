# __APP_NAME__

`__REPOSITORY__` の TypeScript HTTP アプリ。`GET /healthz` と JSON の `GET /` を提供する。Node.js の型除去機能で直接実行し、実行時の npm 依存は持たない。

リポジトリ名は英数字とハイフンで63文字以内にする（先頭・末尾は英数字）。chart名との衝突を防ぐため、ドットやアンダースコアからの自動変換は行わない。

## 作成後

1. `Initialize repository` が成功し、package名・image名・chart名と初期化 workflow の削除を確認する。起動しなければ Actions から手動実行する。
2. `gh repo edit __REPOSITORY__ --add-topic repo-baseline` で集中管理に参加する。テンプレートそのものには topic を付けない。
3. [ローカル QA](#ローカル-qa) と CI の成功を確認し、Conventional Commits で開発する。

repo-baseline が release PR を日次作成し、CI 成功後に週次マージする。App 鍵の登録は不要。Release → amd64/arm64 image → Helm chart は同じ run の GITHUB_TOKEN で公開する。失敗時は `Retry Release Publish` を使う。

image は `ghcr.io/__IMAGE_NAME__`、chart は `oci://ghcr.io/__OCI_OWNER__/charts/__APP_NAME__`。GHCR の初回公開後は image と chart の package visibility / repository access を確認する。公開リポジトリでも GHCR package は自動で public になるとは限らない。

## ローカル QA

リポジトリのルートで Node.js 24 以上と npm を使って実行する。依存の取得にネットワーク接続は必要だが、外部認証、実データ、環境変数は不要。

```sh
npm ci --ignore-scripts && npm test
```

テストは `127.0.0.1` の空きポートを使い、`GET /healthz` が `200` と `ok`、`GET /` が `200` とサービス名を含む JSON、不明なパスが `404` を返すことを確認する。サーバーはテスト終了時に停止する。`npm start` は全インターフェースで待ち受けるため、ローカル QA では不要。通常起動では `PORT`（既定 8080）を指定できる。

TypeScript とルートの JSON の整形、未使用コード・依存、型を確認する。

```sh
npm run format:check
npm run knip
npm run typecheck
```

テンプレートまたは初期化前のリポジトリでは、Python 3 と Git で initializer も検証する。

```sh
python3 .github/template/test_init.py
```

テストは一時ディレクトリだけで展開し、成功時に `OK` を表示する。生成先では初期化後にこのテストファイルは削除される。

[Lefthook](https://lefthook.dev/installation/) を使う場合は、インストール後に `lefthook install` を一度実行する。コミット前の整形と未使用コード・依存のチェックは `lefthook run pre-commit` でも実行できる。

初期化後のリポジトリでは、Helm と Docker でパッケージも検証できる。

```sh
helm lint --strict charts/__APP_NAME__
helm template test charts/__APP_NAME__
docker build --tag template-check .
```
