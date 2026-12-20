# Feng Shui Name Finder (directory edition)

Score names with the feng shui / Pythagorean name number (1–9), and find English, Chinese, Vietnamese, Thai and Indonesian given names that hit a target number for your surname.

This edition is made of skills and Markdown files only. It runs no scripts, fetches nothing and saves nothing. Every name in its lists is already scored, so Claude looks up the right list instead of counting letters. The full edition, with bigger lists and a scoring script, is linked from the plugin's homepage.

## Getting it

In the Claude directory, search for Feng Shui Name Finder.

## Commands

| Command | What it does |
|---|---|
| `/fsname-lite:discover` | Guesses your culture from your surname, asks you to confirm it, then suggests given names that hit your target number |
| `/fsname-lite:score Phi Lan` | Works out a name's number, showing the working |
| `/fsname-lite:find Phi, target 6: Lan, Mai, Anh` | Checks which of your candidate names hit the target |
| `/fsname-lite:meaning 6` | Explains what a number means, in Vietnamese or English |

## How the number works

Remove accents, give each letter a value (A J S = 1, B K T = 2, … I R = 9), add them all up for the full name, and add the digits until one digit is left. PHI LAN = 7+8+9+3+1+5 = 33 → 6.

## Name lists

| Culture | Names | Where the names come from |
|---|---|---|
| English | 12,000 most common | US Social Security baby names 2000–2025 (public domain), NSW Births, Deaths and Marriages popular names (CC BY 4.0), Wikidata (CC0) |
| Chinese | 7,000 | ChineseNames by Han-Wu-Shuang Bao (GPL-3.0), Chinese-Names-Corpus by wainshine (Apache-2.0), pinyin from Unicode Unihan |
| Vietnamese | all 3,141 | vietnamese-namedb by Duyet Le (MIT) |
| Thai | 4,500 | PyThaiNLP name corpus (Apache-2.0), romanised |
| Indonesian | about 3,000 | Wikidata given names of Indonesian citizens (CC0) |

The number meanings are original summaries inspired by class notes from Huỳnh Mai's group.

## Privacy

The plugin sends nothing anywhere and stores nothing. Names you type stay in your conversation.

## Limits

Name numerology is a tradition for reflection, not a prediction. Thai numerology traditionally uses Thai letter values and the birth weekday, which this plugin does not apply. Chinese lists show one choice of characters per pinyin spelling. A few names and short surnames that look like computer terms are left out; Claude can still score them letter by letter.

## Licence

GPL-3.0-or-later. See LICENSE.
