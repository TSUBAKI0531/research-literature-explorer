# Research Literature Explorer v1.0.0

[変更履歴](CHANGELOG.md) ｜ [操作ガイド](docs/guide.md) ｜ [ソースコード](https://github.com/TSUBAKI0531/research-literature-explorer)

月別の文献索引を検索し、読み返したい論文の全出典をCSVに保存するWindows用ローカルアプリです。1回に1か月分のJSONを読み込みます。文献サイトへの検索や日報ファイルへのアクセスは行いません。

![架空の2論文を表示した一覧](docs/images/list.png)

## 初回セットアップ

1. Windowsに [uv](https://docs.astral.sh/uv/) と Python 3.14 を用意します。配布ZIPを通常の書き込み可能なフォルダに展開します。
2. Start.cmd が見えるフォルダでPowerShellを開き、以下を実行します。依存ファイルが手元にない場合、初回セットアップではダウンロードが発生します。

~~~powershell
uv --version
uv sync --locked
.\Start.cmd
~~~

キャッシュが揃っている場合は `uv sync --offline --locked` でも準備できます。仮想環境は .venv に作成されます。2回目からは Start.cmd をダブルクリックしてください。

3. 端末に表示されるローカルURLを開き、左側から [example.json](example.json) を選択します。架空論文が2件表示されます。終了時は端末で Ctrl+C を押します。

[操作・トラブル対処](docs/guide.md) ｜ [入力と出力の仕様](docs/io.md) ｜ [依存ライセンス](THIRD_PARTY.md)

## 動作確認

~~~powershell
uv run --offline --no-sync python -B -m unittest test_acceptance cases54 test_pages test_review
~~~

実データと出力CSVはアプリのフォルダ外で管理してください。

## ライセンスと引用

本体と同梱のドキュメントには [MIT License](LICENSE) を適用します。依存パッケージの条件は [依存ライセンス一覧](THIRD_PARTY.md) を参照してください。

研究に利用した場合は、[引用情報](CITATION.cff) を参考に、使用した版を明記していただけると幸いです。引用は任意です。

> TSUBAKI0531. Research Literature Explorer (version 1.0.0) [Computer software]. https://github.com/TSUBAKI0531/research-literature-explorer
