# How a name number is worked out

This is the same rule the full fsname plugin uses (Pythagorean letter values, as used in Vietnamese name numerology).

## 1. Clean the spelling
- Remove every accent and tone mark: Ngọc → NGOC, Hương → HUONG, Đức → DUC (Đ/đ becomes D).
- Thai or Chinese characters: use the Latin spelling the person will actually use on documents (pinyin, Hán-Việt or RTGS). The spelling changes the number.
- Ignore spaces, hyphens and apostrophes. Every letter counts, including the surname and any middle name.

## 2. Letter values
| Number | Letters |
|---|---|
| 1 | A J S |
| 2 | B K T |
| 3 | C L U |
| 4 | D M V |
| 5 | E N W |
| 6 | F O X |
| 7 | G P Y |
| 8 | H Q Z |
| 9 | I R |

## 3. Add and reduce
Add the values of all letters. If the total is 10 or more, add its digits together, and repeat until one digit (1–9) is left.

Worked example, PHI LAN: P7 + H8 + I9 + L3 + A1 + N5 = 33 → 3 + 3 = **6**.

Always write the working letter by letter, like the example, so the person can check it. If you have a code tool, you may use it to double-check the sum.

## 4. Fast path for given names
Every name in the discover skill's lists is already scored: the file a name sits in (`names/<culture>/<girl|boy>-<n>.md`) gives its number. The number of a full name is the number of its parts added and reduced, so you only need to work out the parts that aren't in a list.

## 5. Which given-name number hits the target
Work out the number of the fixed part (surname + middle name + any suffix), then read the given-name number from this table.

| Fixed part number ↓ / Target → | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| **1** | 9 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| **2** | 8 | 9 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| **3** | 7 | 8 | 9 | 1 | 2 | 3 | 4 | 5 | 6 |
| **4** | 6 | 7 | 8 | 9 | 1 | 2 | 3 | 4 | 5 |
| **5** | 5 | 6 | 7 | 8 | 9 | 1 | 2 | 3 | 4 |
| **6** | 4 | 5 | 6 | 7 | 8 | 9 | 1 | 2 | 3 |
| **7** | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 1 | 2 |
| **8** | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 1 |
| **9** | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |

Example: surname Phi = 6 (P7 + H8 + I9 = 24 → 6). For target 6, the given name must be **9**.
