# Bundled name lists

These lists ship inside the plugin, so it works without downloading anything
(for example in claude.ai chat or Cowork, where downloads may be blocked).
If you download a newer copy with `sources.py fetch <source>`, the downloaded
copy is used instead. Maintainers refresh these files with `sources.py bundle`.

| File | Source | Licence |
|---|---|---|
| names_vi_vi-namedb.tsv | vietnamese-namedb by Duyet Le, https://github.com/duyet/vietnamese-namedb | MIT |
| names_zh_zh-names.tsv | ChineseNames by Han-Wu-Shuang Bao, https://github.com/psychbruce/ChineseNames | GPL-3.0; check before any public or commercial release |
| names_zh_zh-corpus*.tsv | Chinese-Names-Corpus (1.2M real names) by wainshine, https://github.com/wainshine/Chinese-Names-Corpus: given names used in 10+ full names, gender by majority label; pinyin from the Unicode Unihan database (kMandarin), https://www.unicode.org/charts/unihan.html | Apache-2.0 (names); Unicode License v3 (Unihan) |
| names_th_th-names*.tsv | PyThaiNLP name corpus, https://github.com/PyThaiNLP/pythainlp, romanised with thai2rom_onnx | Apache-2.0 |
| names_id_id-wikidata.tsv | Wikidata: given names of people with Indonesian citizenship, with how many carry each (Latin-alphabet names only), queried via https://qlever.cs.uni-freiburg.de | CC0 |
| names_en_en-wikidata.tsv | Wikidata: given names of people with US, UK, Australian, Canadian, NZ or Irish citizenship born since 1960, carried by 5+ people (Latin-alphabet names only), queried via https://qlever.cs.uni-freiburg.de | CC0 |
| names_en_nsw.tsv | NSW Registry of Births, Deaths and Marriages, popular baby names since 2000, https://data.nsw.gov.au/data/dataset/popular-baby-names-from-1952 | NSW open data (CC BY 4.0; check the dataset page) |
| names_en_ssa*.tsv | US Social Security Administration baby names 2000-2025, names given to 100+ babies in total, https://www.ssa.gov/oact/babynames/ (names.zip downloaded by hand in a browser; ssa.gov refuses scripts) | US government work, public domain |

Thai, Chinese and US names are split into parts so that every file stays under 256 KiB.
