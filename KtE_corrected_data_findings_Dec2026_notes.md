# KtE Corrected Data Findings — speaker notes
Deck: https://claude.ai/artifact/46ZVyJ74TGWiHdsigKttXp (private until shared)

## 1. Corrected data, technical features and intermarket models

This is the follow-up to our Stage 1 findings. KtE sent a corrected dataset in December. We did three things with it: checked exactly what changed, re-ran all 171 models from Stage 1 on the corrected data, built and tested 15 technical features that the last meeting asked for, and tested volatility models, a VECM, a Bayesian VAR and forecast combinations. Same discipline as before: every model trained once, frozen, and scored on all of 2025.

## 2. One real gain: intermarket models for TTF

Four findings up front. First, the corrected data fixes exactly what we reported, the TTF timing, and power and EUA results are unchanged. Second, TTF next-day looks better, but that improvement comes from month-end roll days, not real predictability. Third, technical features add nothing for direction, but range-based measures forecast TTF volatility much better. Fourth, and new: models that use all four markets together, a Bayesian VAR and a VECM, are the first to beat AR(1) for TTF at three and five days, by a margin that holds through 2025. So we change the recommendation for those two targets only.

## 3. KtE corrected the TTF closes, and only those

We diffed every cell of the old and corrected workbooks. Only the two TTF close columns changed, on almost every day. The corrected closes now sit inside their own day’s trading range almost all the time, and gas and power move together on the same day, as they should. Interestingly, KtE didn’t simply shift the old values back a day as we did: these are different numbers. They line up slightly less well with power than our shifted series did, which might mean they are taken at a fixed time rather than being the official settlement. That’s one question for KtE.

## 4. One new error, and three old ones still open

The correction introduced one new error: five Cal+1 closes are zero, which is impossible for a gas price and breaks any log return. We now treat any price at or below zero as missing. The month-end pattern is new too and matters later: on roll days the close seems to belong to a different contract than that day’s high and low. And the issues we reported last time that weren’t about TTF timing are still in the file. Our pipeline keeps flagging and handling them, but they should go back to KtE.

## 5. Power and EUA unchanged; TTF looks better

We re-ran all three Stage 1 notebooks unchanged, so 171 model runs again. Power and EUA come out identical, which is a good sanity check, since only the TTF columns changed. TTF looks much better: AR(1) now beats the random walk significantly at D+1 and D+5. Cointegration between power, gas, carbon and coal now also holds after the crisis, which strengthens the case for an intermarket model. But the next slide shows why we don’t take the TTF improvement at face value.

## 6. The TTF D+1 gain comes from month-end roll days

Here’s why we don’t trust the TTF D+1 result. We split 2025 into days around month-ends, where the contract rolls, and all other days. Around month-ends the corrected closes jump and then revert, because the close and that day’s high and low seem to come from different contracts. AR(1) picks that up: all of its gain, more than all of it in fact, comes from those days. On the other 82% of days it is no better than the random walk. That’s a data-construction effect, not market predictability. If KtE builds the 2026 file the same way it would help scoring, which is why we ask them. Five days ahead the effect is diluted, and the small gain survives.

## 7. Technical features add nothing for direction

The last meeting asked for technical features. We fixed a list of 15 before looking at results, 26 columns once built per market. Many repeat each other. With 78 tests, about four look significant by chance, and that is what we found; only one survives a correction for multiple testing: where TTF closes within the day’s range, which predicts a next-day bounce. In the forecasting test no technical model beats AR(1) significantly for any target; the table shows the best cases plus EUA, where the feature chosen in training made 2025 worse. For six of the nine targets no feature even passed selection.

## 8. Range data and GARCH forecast volatility better

Instead of the direction of the next move, this asks how large moves will be over the next week. For TTF, measures built from each day’s high, low, open and close cut the volatility forecast error by about a quarter compared with 21-day historical volatility. For EUA, which only has closing prices, an asymmetric GARCH model does best. Power gains are small. We also tried using these volatility forecasts to scale or shrink the AR(1) direction forecasts, and that did not help. So the value of the volatility work is for risk and forecast ranges, not for the point forecast.

## 9. A Bayesian VAR beats AR(1) for TTF at D+3 and D+5

Last time cointegration between power, gas, carbon and coal was borderline after the crisis; with the corrected data it holds, so we built models that use all four markets together. A VECM ties them to their long-run relationship, and a Bayesian VAR shrinks every coefficient toward the random walk, which suits these markets. All settings were fixed before testing. For TTF three and five days ahead they beat AR(1): the Bayesian VAR significantly so, and the combination gives the lowest error of the whole project, about 4.6% below the random walk. It isn’t the roll effect: the gain holds off month-end days, and in both halves of 2025. Gas appears to adjust back toward its link with power, carbon and coal. The VECM is less stable and hurts power and EUA, so we use these models for TTF only.

## 10. Bayesian VAR for TTF D+3 and D+5; the rest unchanged

The updated recommendation. Seven targets are unchanged: AR(1) for German power, and the random walk for TTF next-day, where the apparent gain is the roll effect, and for all of EUA. The change is TTF three and five days ahead, where we move to the Bayesian VAR: about 2.5 to 3% lower error than the random walk and significantly better than AR(1). We pick it over the slightly better combination because it is the most stable through 2025, which matters for a model KtE will freeze for 2026. It still rests on one test year, so we present it as promising, not proven.

## 11. Questions for KtE, and where we go next

Four questions for KtE, the first being the most important: how the TTF close is built on roll days and whether 2026 follows the same convention. For our next round, the priority is to stress-test the Bayesian VAR, since our TTF recommendation now rests on it: different test windows and sensitivity to its prior settings. Then use the volatility models to give forecast ranges, add news and geopolitical-risk data as volatility predictors, and keep re-testing TTF close location. Lessons from this round: verify every correction, ask which days a gain comes from, fix feature lists before testing, and expect technical indicators to repeat each other.
