# KtE Corrected Data Findings — speaker notes
Deck: https://claude.ai/artifact/46ZVyJ74TGWiHdsigKttXp (private until shared)

## 1. Corrected data, re-run and technical features

This is the follow-up to our Stage 1 findings. KtE sent a corrected dataset in December. We did three things with it: checked exactly what changed, re-ran all 171 models from Stage 1 on the corrected data, and built and tested 15 technical features that the last meeting asked for. Same discipline as before: every model trained once, frozen, and scored on all of 2025.

## 2. Better data, same conclusion: AR(1) or the random walk

Three findings up front. First, the corrected data fixes exactly what we reported: the TTF closes were a day late. Second, re-running everything leaves power and EUA identical and makes TTF look better, but on inspection that improvement comes from days around month-end contract rolls, not from real predictability. Third, the 15 technical features don’t improve direction forecasts, but range-based volatility measures do forecast TTF volatility much better than historical volatility. So our recommendation doesn’t change, and we now have a concrete lead on volatility.

## 3. KtE corrected the TTF closes, and only those

We diffed every cell of the old and corrected workbooks. Only the two TTF close columns changed, on almost every day. The corrected closes now sit inside their own day’s trading range almost all the time, and gas and power move together on the same day, as they should. Interestingly, KtE didn’t simply shift the old values back a day as we did: these are different numbers. They line up slightly less well with power than our shifted series did, which might mean they are taken at a fixed time rather than being the official settlement. That’s one question for KtE.

## 4. One new error, and three old ones still open

The correction introduced one new error: five Cal+1 closes are zero, which is impossible for a gas price and breaks any log return. We now treat any price at or below zero as missing. The month-end pattern is new too and matters later: on roll days the close seems to belong to a different contract than that day’s high and low. And the issues we reported last time that weren’t about TTF timing are still in the file. Our pipeline keeps flagging and handling them, but they should go back to KtE.

## 5. Three pipeline changes; everything else identical

To keep the comparison clean, we changed as little as possible. The corrected data goes in through the same conversion script. Our TTF one-day shift is switched off, because the correction already fixes the dating. And there is one new cleaning rule for the zero prices. Every other part of the pipeline, including the roll handling we discussed last time, is exactly as before, so any difference in results comes from the data.

## 6. Power and EUA unchanged; TTF looks better

We re-ran all three Stage 1 notebooks unchanged, so 171 model runs again. Power and EUA come out identical, which is a good sanity check, since only the TTF columns changed. TTF looks much better: AR(1) now beats the random walk significantly at D+1 and D+5. Cointegration between power, gas, carbon and coal now also holds after the crisis, which strengthens the case for an intermarket model. But the next slide shows why we don’t take the TTF improvement at face value.

## 7. The TTF D+1 gain comes from month-end roll days

Here’s why we don’t trust the TTF D+1 result. We split 2025 into days around month-ends, where the contract rolls, and all other days. Around month-ends the corrected closes jump and then revert, because the close and that day’s high and low seem to come from different contracts. AR(1) picks that up: all of its gain, more than all of it in fact, comes from those days. On the other 82% of days it is no better than the random walk. That’s a data-construction effect, not market predictability. If KtE builds the 2026 file the same way it would help scoring, which is why we ask them. Five days ahead the effect is diluted, and the small gain survives.

## 8. The recommended models stay the same

Our recommendation holds: one AR(1) equation per market, rolled forward for three and five days, and the random walk where AR(1) doesn’t beat it. TTF D+1 stays on the random walk because its apparent gain is the roll effect. The one target that is now clearly stronger is TTF five days ahead: error down 1.7% against the random walk, significant, and the gain holds away from roll days. That makes it our most credible result so far.

## 9. 15 technical features, fixed before testing

The last meeting asked for technical features. We fixed the list before looking at any results, to avoid picking whatever happened to work. Fifteen feature types across trend, overbought and oversold, volatility, intraday structure, volume and one cross-market spread: 26 columns once built for each market. EUA only has a closing price, so it gets the close-based ones. Everything is built from data lagged to the forecast time, so there’s no look-ahead.

## 10. Many of them measure the same thing

Before testing, we checked how much the features overlap. A lot: the two volatility measures are almost the same series, gas and power indicators move together, and RSI is close to the 20-day return. Putting all of them in a regression at once would recreate the multicollinearity problem we fixed last time. So the selection step skips any feature correlated above 0.8 with one already chosen, and the ridge model shrinks them together.

## 11. One feature survives the multiple-testing check

With 78 tests, about four will look significant by pure chance at the 5% level, and that’s exactly how many we found. So we used a false-discovery-rate correction, which raises the bar when many tests are run. Only one feature clears it: where TTF closes within the day’s range. A close near the day’s low tends to be followed by a bounce. About half of that signal comes from the month-end roll days, but the rest holds up, including in 2025.

## 12. For direction, nothing beats AR(1)

Here is the direction test. For each target we compared AR(1) alone, AR(1) plus the features that passed selection on training data, and AR(1) plus all 26 features shrunk with ridge regression. No combination beats AR(1) significantly. For six targets no feature even passed selection. For EUA, the feature that looked good in training made 2025 forecasts worse, the same pattern we saw with fundamental drivers. The one lead is TTF next-day, where close location gives 61% direction accuracy and still helps a little away from roll days, but not by enough to be significant.

## 13. Range-based measures do forecast TTF volatility

This is the result that matters most from the technical features. Instead of the direction of the next move, we asked whether they predict how large the moves will be over the next week. For TTF, Garman–Klass and ATR, which use each day’s high, low, open and close, cut the error of the volatility forecast by about a quarter compared with plain 21-day historical volatility, and significantly so. For power the gain is smaller but significant when combined with historical volatility. Bollinger bandwidth is worse than historical volatility. Why it matters: forecasting smaller moves was the one thing that helped our models, and a good volatility forecast tells us when to shrink harder.

## 14. What this round taught us

Six lessons. Check a correction as carefully as the original data. When a result suddenly improves, find out which days it comes from. Fix the list of features before testing, or chance alone produces winners. Many technical indicators are the same signal in different clothes. For direction, technical indicators add nothing beyond what AR(1) already captures. And the real value of the OHLC data is in forecasting volatility, which is where we go next.

## 15. Questions for KtE, and where we go next

Four questions for KtE, the first being the most important: how the TTF close is built on roll days and whether 2026 will follow the same convention, since it decides how much of the TTF result is usable in Stage 2. For our next round: use the Garman–Klass volatility forecast to scale or shrink the AR(1) forecasts; test news and geopolitical-risk indices, mainly as volatility predictors; build the intermarket VECM now that cointegration holds after the crisis; and keep re-testing TTF close location as more data arrives.
