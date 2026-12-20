# 依存ライセンス一覧

Windows / Python 3.14 用。直接依存は Streamlit、ほかは間接依存です。各リンクは該当版のパッケージ情報です。uv.lock と新規環境のメタデータを照合しました。

|パッケージ|版|ライセンス表記|確認元|
|---|---|---|---|
|[altair](https://pypi.org/project/altair/6.4.0/)|6.4.0|BSD-3-Clause|配布メタデータ|
|[anyio](https://pypi.org/project/anyio/4.16.0/)|4.16.0|MIT|配布メタデータ|
|[attrs](https://pypi.org/project/attrs/26.1.0/)|26.1.0|MIT|配布メタデータ|
|[certifi](https://pypi.org/project/certifi/2026.11.20/)|2026.11.20|MPL-2.0|配布メタデータ|
|[charset-normalizer](https://pypi.org/project/charset-normalizer/3.5.3/)|3.5.3|MIT|配布メタデータ|
|[click](https://pypi.org/project/click/8.5.1/)|8.5.1|BSD-3-Clause|配布メタデータ|
|[h11](https://pypi.org/project/h11/0.16.0/)|0.16.0|MIT|配布メタデータ|
|[idna](https://pypi.org/project/idna/3.22/)|3.22|BSD-3-Clause|配布メタデータ|
|[itsdangerous](https://pypi.org/project/itsdangerous/2.2.0/)|2.2.0|BSD-3-Clause|同梱の LICENSE.txt|
|[Jinja2](https://pypi.org/project/jinja2/3.1.6/)|3.1.6|BSD-3-Clause|同梱の LICENSE.txt|
|[jsonschema](https://pypi.org/project/jsonschema/4.26.0/)|4.26.0|MIT|配布メタデータ|
|[jsonschema-specifications](https://pypi.org/project/jsonschema-specifications/2025.9.1/)|2025.9.1|MIT|配布メタデータ|
|[MarkupSafe](https://pypi.org/project/markupsafe/3.0.4/)|3.0.4|BSD-3-Clause|配布メタデータ|
|[narwhals](https://pypi.org/project/narwhals/2.31.0/)|2.31.0|MIT|配布メタデータ|
|[numpy](https://pypi.org/project/numpy/2.5.5/)|2.5.5|BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0|配布メタデータ|
|[packaging](https://pypi.org/project/packaging/26.4/)|26.4|Apache-2.0 OR BSD-2-Clause|配布メタデータ|
|[pandas](https://pypi.org/project/pandas/3.1.2/)|3.1.2|BSD-3-Clause|配布メタデータ|
|[pillow](https://pypi.org/project/pillow/13.0.0/)|13.0.0|MIT-CMU|配布メタデータ|
|[protobuf](https://pypi.org/project/protobuf/7.37.1/)|7.37.1|BSD-3-Clause|配布メタデータ|
|[pyarrow](https://pypi.org/project/pyarrow/26.0.1/)|26.0.1|Apache-2.0|配布メタデータ|
|[pydeck](https://pypi.org/project/pydeck/0.9.4/)|0.9.4|Apache License 2.0|配布メタデータ|
|[python-dateutil](https://pypi.org/project/python-dateutil/4.0.0/)|4.0.0|BSD-3-Clause|配布メタデータ|
|[python-multipart](https://pypi.org/project/python-multipart/0.0.37/)|0.0.37|Apache-2.0|配布メタデータ|
|[referencing](https://pypi.org/project/referencing/0.37.0/)|0.37.0|MIT|配布メタデータ|
|[requests](https://pypi.org/project/requests/2.34.2/)|2.34.2|Apache-2.0|配布メタデータ|
|[rpds-py](https://pypi.org/project/rpds-py/2026.9.1/)|2026.9.1|MIT|配布メタデータ|
|[starlette](https://pypi.org/project/starlette/1.11.1/)|1.11.1|BSD-3-Clause|配布メタデータ|
|[streamlit](https://pypi.org/project/streamlit/1.68.0/)|1.68.0|Apache-2.0|配布メタデータ（wheel 内に独立 LICENSE を確認できず）|
|[typing_extensions](https://pypi.org/project/typing-extensions/4.16.0/)|4.16.0|PSF-2.0|配布メタデータ|
|[tzdata](https://pypi.org/project/tzdata/2026.6/)|2026.6|Apache-2.0|配布メタデータ|
|[urllib3](https://pypi.org/project/urllib3/2.8.1/)|2.8.1|MIT|配布メタデータ|
|[uvicorn](https://pypi.org/project/uvicorn/0.58.0/)|0.58.0|BSD-3-Clause|配布メタデータ|
|[watchdog](https://pypi.org/project/watchdog/7.1.1/)|7.1.1|Apache-2.0|配布メタデータ|
|[websockets](https://pypi.org/project/websockets/17.4/)|17.4|BSD-3-Clause|配布メタデータ|

このソース一式には依存ライブラリ本体、Python、uv を含めていません。ライブラリ内の付属コードやデータには別の条件があり得ます。実行ファイル化やライブラリの同梱時は、個別の原文・NOTICE・付属物を再確認してください。開発用のブラウザ自動化ツールはアプリに不要です。

アプリ本体は [MIT License](LICENSE) です。依存パッケージにはそれぞれのライセンスが適用されます。
