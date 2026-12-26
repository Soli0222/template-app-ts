# __APP_NAME__

`__REPOSITORY__` の TypeScript HTTP アプリ。`GET /healthz` と JSON の `GET /` を提供する。Node.js の型除去機能で直接実行し、実行時の npm 依存は持たない。

リポジトリ名は英数字とハイフンで63文字以内にする（先頭・末尾は英数字）。chart名との衝突を防ぐため、ドットやアンダースコアからの自動変換は行わない。

## 作成後

1. `Initialize repository` が成功し、package名・image名・chart名と初期化 workflow の削除を確認する。起動しなければ Actions から手動実行する。
2. `gh repo edit __REPOSITORY__ --add-topic repo-baseline` で集中管理に参加する。テンプレートそのものには topic を付けない。
3. `npm ci --ignore-scripts && npm run typecheck && npm test` と CI の成功を確認する。`npm start` で起動し、`PORT`（既定8080）を指定できる。

Conventional Commits から repo-baseline が release PR を日次作成し、CI 成功後に週次マージする。App 鍵の登録は不要。Release → amd64/arm64 image → Helm chart は同じ run の GITHUB_TOKEN で公開する。失敗時は `Retry Release Publish` を使う。

image は `ghcr.io/__IMAGE_NAME__`、chart は `oci://ghcr.io/__OCI_OWNER__/charts/__APP_NAME__`。GHCR の初回公開後は image と chart の package visibility / repository access を確認する。公開リポジトリでも GHCR package は自動で public になるとは限らない。

```sh
helm lint --strict charts/__APP_NAME__
helm template test charts/__APP_NAME__
```
