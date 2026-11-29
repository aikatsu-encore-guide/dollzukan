
# ドール図鑑（dollzukan.com）— 静的サイトファイル

承認済みモック（単一HTML）を実サイト用ファイルに変換したもの。デプロイはまだ行っていない。

## ファイル構成

| ファイル | 内容 |
|---|---|
| `index.html` | 本体ページ。モックのハッシュルーティングSPA（トップ／締切カレンダー／相場記録／見分けガイド／運営者情報）をそのまま保持。相場記録ビューの末尾に `catalogue.html` へのリンクを追加 |
| `catalogue.html` | ネオブライス発売一覧（生成ファイル。手で編集しない） |
| `build_catalogue.py` | `catalogue.html` の生成スクリプト |
| `favicon.svg` | ファビコン（プラム色の角丸四角。モックのインラインSVGと同一） |
| `img/doll-purple.webp` | ドールイラスト（瞳：パープル）。トップの初期表示もこれ |
| `img/doll-blue.webp` | ドールイラスト（瞳：ブルー） |
| `img/doll-green.webp` | ドールイラスト（瞳：グリーン） |
| `img/doll-brown.webp` | ドールイラスト（瞳：ブラウン） |
| `img/doll-closed.webp` | ドールイラスト（閉じ目。アイチェンジの瞬き用） |

画像はすべてモックに埋め込まれていた自作イラストの抽出で、公式画像は含まない。

## カタログの再生成

```sh
python3 build_catalogue.py
# CSVの場所を指定する場合:
python3 build_catalogue.py /path/to/catalogue-all.csv
```

- データ元（デフォルト）: `~/workspace/goals/blythe-doll-information-site/files/blythe-project/catalogue-all.csv`
- スタイルは `index.html` の `<style>` とSVGアイコン定義を読み取って再利用するので、先に `index.html` が同じフォルダに必要。
- 商品名は和名が確認済みのものだけ和名を表示し、未確認のものは英語名のみ（カタカナ化の推測はしない）。
- 価格はCSVの定価をそのまま表示（1円単位切り捨てはCSV側で適用済み）。税表記（税込／税抜）が記録されている行だけ併記する。
- 確認状態が「要確認」の行には「要確認」の印が付く。

## 備考

- フォントはモックと同じGoogle Fonts（Kaisei Decol／Hina Mincho／Zen Kaku Gothic New）を読み込む。
- フッターの言語切替（日本語 | EN 準備中）はモックのまま未実装の受け口。
