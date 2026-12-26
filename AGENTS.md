# AGENTS.md

## プロジェクト概要

Node.js の型除去機能で TypeScript を直接実行する、HTTP アプリの最小構成。実行時の npm 依存はなく、コンテナと Helm chart を公開する。

## 設計境界

- 利用手順は [README.md](README.md)、検証の定義は [CI](.github/workflows/ci.yaml) と [package.json](package.json) が正本。
- initializer がある場合、生成先のプレースホルダー置換と初期化ファイルの削除を担当する。元テンプレートでは何もしない。生成時も `.github/workflows/` は書き換えず、`init.yaml` のみ削除する。
- npm と `package-lock.json`、Node.js 標準の `node:test` を使う。Docker イメージに開発用の依存を入れない。公開済みの reusable workflow 参照を変更する場合は、呼び出し契約を確認する。

## 検証

- `npm ci --ignore-scripts` で検証用の依存を入れる。
- `npm run format:check`、`npm run knip`、`npm run typecheck`、`npm test` を実行する。整形の修正は `npm run format` で行う。
- initializer がある場合は `python3 .github/template/test_init.py` も実行する。生成先への置換、元テンプレートの非改変、残存 workflow のバイト一致を検証する。
- 初期化後の checkout で `helm lint --strict charts/*`、`helm template test charts/*`、`docker build --tag template-check .` を実行する。

## 外部認証なしのローカル QA

[README のローカル QA 手順](README.md#ローカル-qa)を使う。HTTP テストは loopback で完結し、GitHub トークンや実データは不要。
