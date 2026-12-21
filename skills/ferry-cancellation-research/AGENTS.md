# Ferry Cancellation Research Skill Guide

欠航リサーチ、時刻表JSON、航路・便別データを扱う時だけ読む。

## Source Of Truth

- フェリー時刻表の機械処理正ソース（年ごと）:
  `references/heartland_{year}_timetable.json`（現在 2026・2027）
- 飛行機時刻表:
  `references/rishiri_flight_{year}_timetable.json`
- 人間向け資料よりJSONを優先する。

## Ferry Timetable Rules

- `schedules` を `start_date <= target_date <= end_date` で検索して当日ダイヤを決定する。
- 時刻表に存在しない便を欠航・運航どちらとしても記録しない。
- 沓形-香深便は各年の 6/1〜9/30（2026・2027年とも）以外には存在しない。
- 切り替え当日は新ダイヤで扱う。
- 便数が変わる日の取得件数差は正常であり、即 `parser_error` にしない。

## 2026 Change Dates

| 日付 | 変化内容 |
|---|---|
| 2026-04-28 | 稚内-鴛泊・稚内-香深が1日2便から3便へ |
| 2026-06-01 | 夏ダイヤ開始、沓形-香深便が新設 |
| 2026-10-01 | 沓形-香深便終了、稚内-香深に鴛泊経由便が復活 |
| 2026-11-01 | 冬ダイヤ、全航路1日2便へ |

## 2027 Change Dates

| 日付 | 変化内容 |
|---|---|
| 2027-01-01〜01-02 | 年始ダイヤ。1隻で 稚内→鴛泊→香深→稚内（午前）・稚内→香深→鴛泊→稚内（午後）を周回。鴛泊→香深 09:10 |
| 2027-01-03 | 通常の冬ダイヤ（2026年冬と同一）に戻る |
| 2027-04-28 / 06-01 / 10-01 / 11-01 | 2026年と同じ日付・同じ時刻で切替 |
| 2027-12-31 | 年末ダイヤ（1/1〜1/2と同一） |

- 稚内-鴛泊の香深経由便（公式表の `＜ ＞`）は `{"via_kafuka": true}` で記録している。
  現在の気象割当コードは `via_oshidomari` のみ読み、`via_kafuka` は未対応（経由港の気象点が付かない）。

## Valid Ferry Keys

- `wakkanai_oshidomari` / `oshidomari_wakkanai`
- `wakkanai_kafuka` / `kafuka_wakkanai`
- `oshidomari_kafuka` / `kafuka_oshidomari`
- `kutsugata_kafuka` / `kafuka_kutsugata`

禁止キー:
- `wakkanai_kutsugata`
- `kutsugata_wakkanai`

## Flight Rules

- RIS/RJERの滑走路は07/25。横風計算は `RUNWAY_HEADING_DEG = 70`。
- HACは通年の丘珠便、ANAは6/1〜9/30のみの新千歳便。
- 飛行機リスクは横風成分と視程を使う。風速のみで判定しない。
