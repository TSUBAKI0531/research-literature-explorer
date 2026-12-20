# 入出力定義

## 入力
UTF-8 JSON（BOM可）、最大20 MiB。ルートはオブジェクト。month は実在する YYYY-MM、papers は配列。空配列可。以下は全て必須。未知の項目は無視する。全階層で重複キーを拒否。書誌文字列とIDではタブ、改行、CR以外のC0、DEL、C1、U+202A～202E、U+2066～2069、サロゲートを拒否。
- title, journal, publication_date, source は空白のみ不可の文字列。発表日は原表記を保持。added は論文の補完フラグ（真偽値）。
- ids は文字列配列。pmid: と先頭ゼロなしの正の半角整数からなるIDがちょうど1個、月内一意。doi: は任意。指定時は空値・空白文字・縦棒を禁止。themes はテーマ文字列配列で、集合が出典テーマ集合と一致する。
- references は空でない配列。day は対象月内の実在日 YYYY-MM-DD。file は daily/{theme}/{month}/daily_{theme}_papers_{YYYYMMDD}.json に完全一致し、theme は [a-z0-9_]+、日付は day と一致。row は1始まりのレコード番号（整数、真偽値不可）。file と row の組は全体で一意。in_original はその出典の旧月報収録有無（真偽値）。
- ファイルは表示用文字列。パスの解決・アクセス禁止。不正入力は全体を拒否し、項目名・配列位置と理由だけを返す。入力変更は生バイトのSHA256で検知。解除・失敗でも前回状態を消去。

## 出力
literature_YYYY-MM.csv、UTF-8 BOM、カンマ区切り、CRLF、ヘッダーあり。標準csv.writerで全セルを二重引用符で囲み、内部引用符は二重化。選択PMID文字列、day、file、row（数値）の昇順。1出典1行。

month,pmid,doi,title,journal,publication_date,source,added,themes,theme,day,file,row,in_original

PMIDとDOIは接頭辞なし。DOIなしは空欄。複数DOIと全themesはそれぞれ重複除去・辞書順で | 連結。theme は当該fileのテーマ。真偽は true/false。文字列がタブ・CR・LFで始まる場合、または左空白を除いた先頭が = + - @ またはその全角形の場合、元セルの前に ' を付ける。画面は常にプレーンテキスト。

## 架空入力 AとB
{
  "month": "2026-10",
  "papers": [
    {
      "title": "Alpha, \"Demo\"\nPart 2",
      "journal": "Journal A",
      "publication_date": "2026-10-02",
      "ids": [
        "pmid:1001",
        "doi:10.0000/demo-a"
      ],
      "source": "Demo",
      "added": false,
      "themes": [
        "cart",
        "tcell_ai"
      ],
      "references": [
        {
          "day": "2026-10-02",
          "file": "daily/cart/2026-10/daily_cart_papers_20261002.json",
          "row": 1,
          "in_original": true
        },
        {
          "day": "2026-10-02",
          "file": "daily/tcell_ai/2026-10/daily_tcell_ai_papers_20261002.json",
          "row": 1,
          "in_original": true
        }
      ]
    },
    {
      "title": "Beta",
      "journal": "Journal B",
      "publication_date": "2026-10-01",
      "ids": [
        "pmid:1002",
        "doi:10.0000/demo-b"
      ],
      "source": "Demo",
      "added": true,
      "themes": [
        "cart"
      ],
      "references": [
        {
          "day": "2026-10-05",
          "file": "daily/cart/2026-10/daily_cart_papers_20261005.json",
          "row": 1,
          "in_original": false
        }
      ]
    }
  ]
}