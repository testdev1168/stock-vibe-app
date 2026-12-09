# 버크셔 해서웨이 주주서한 핵심 principles 정리 (1977-2024)

원본: `Berkshire-Hathaway-Letters-to-Shareholders-to2024.md` (프로젝트 루트)
워伦 버핏이 직접 작성한 연차 서한에서 발췌한 핵심 투자 철학

---

## 1. ⏳ 장기 가치 투자 (Long-term Value Investing)

> "We want the business to be (1) one that we can understand, (2) **with favorable long-term prospects**, (3) operated by honest and competent people, and (4) available at a very attractive price."
> — 1977년 서한

> "We ordinarily make no attempt to buy equities for anticipated favorable stock price behavior in the short term. In fact, if their business experience continues to satisfy us, **we welcome lower market prices of stocks we own as an opportunity to acquire even more of a good thing at a better price.**"
> — 1977년 서한

> "successfully forecasting short term stock price movements is something we think neither we nor anyone else can do. **In the longer run, however, we feel that many of our major equity holdings are going to be worth considerably more money than we paid.**"
> — 1978년 서한

**핵심**: 단기 주가 예측은 불가능. 장기적으로優良 기업의 가치는 상승한다.

---

## 2. 🏰 경제적 해자 (Economic Moat / Franchise)

> "The difference between GEICO's costs and those of its competitors is **a kind of moat that protects a valuable and much-sought-after business castle.** No one understands this moat-around-the-castle concept better than Bill Snyder... He continually widens the moat by driving down costs still more, thereby defending and strengthening the **economic franchise**."
> — 1986년 서한

> "An **economic franchise** arises from a product or service that: (1) is needed or desired; (2) is thought by its customers to have **no close substitute**; and (3) is **not subject to price regulation**. The existence of all three conditions will be demonstrated by a company's ability to regularly price its product or service aggressively and thereby to earn **high rates of return on capital**."
> — 1991년 서한

> "**a business that constantly encounters major change also encounters many chances for major error.** Furthermore, economic terrain that is forever shifting violently is ground on which it is difficult to build a fortress-like business franchise. **Such a franchise is usually the key to sustained high returns.**"
> — 1987년 서한

> "Consumer franchises are a prime source of economic Goodwill. Other sources include governmental franchises not subject to profit regulation, such as television stations, and **an enduring position as the low cost producer in an industry.**"
> — 1983년 서한

**핵심**: 프랜차이즈(해자)의 3가지 조건 - (1) 必需/원함 (2) 대체불가 (3) 가격규제 없음. 해자는 불황에도 수익성을 지킨다.

---

## 3. 🛡️ 재무 건전성 (Financial Soundness)

> "The primary test of managerial economic performance is the achievement of **a high earnings rate on equity capital employed (without undue leverage, accounting gimmickry, etc.)**"
> — 1979년 서한

> "We have achieved this result while utilizing **a low amount of leverage** (both financial leverage measured by debt to equity, and operating leverage measured by premium volume to capital funds of our insurance business)"
> — 1980년 서한

> "Under all circumstances we plan to operate with plenty of liquidity, with **debt that is moderate in size and properly structured**, and with an abundance of capital strength. Our return on equity is penalized somewhat by this conservative approach, **but it is the only one with which we feel comfortable.**"
> — 1984년 서한

> "Really good businesses **usually don't need to borrow.**"
> — 1987년 서한 (Fortune 25대 기업 분석)

**핵심**: 낮은 부채, 높은 ROE, 풍부한 유동성.優良 기업은 빚질 필요가 없다.

---

## 4. 🦁 역발상 투자 (Contrarian Investing)

> "Our goal is more modest: we simply attempt to **be fearful when others are greedy and to be greedy only when others are fearful.**"
> — 1986년 서한

> "Investors should remember that **excitement and expenses are their enemies.** And if they insist on trying to time their participation in equities, they should try to **be fearful when others are greedy and greedy only when others are fearful.**"
> — 2004년 서한

> "Our behavior here parallels that which we employ in financial markets: **Be fearful when others are greedy, and be greedy when others are fearful.**"
> — 2008년 서한

**핵심**: 시장이 탐욕적일 때 공포를, 공포스러울 때 탐욕을. 단기 타이밍은 포기하되, 극단적 심리 구간에서 역으로行动.

---

## 5. 🧠 이해 가능한 비즈니스 (Circle of Competence)

> "We want the business to be **(1) one that we can understand**, (2) with favorable long-term prospects, (3) operated by honest and competent people, and (4) available at a very attractive price."
> — 1977년 서한

> "We get excited enough to commit a big percentage of insurance company net worth to equities only when we find **(1) businesses we can understand**, (2) with favorable long-term prospects, (3) operated by honest and competent people, and (4) priced very attractively."
> — 1980년 서한

**핵심**: Morgenstern принцип - 이해할 수 있는範囲(Competence Circle) 내에서만 투자.

---

## 6. 💰 가격과 가치 (Price vs Value)

> "In candy, as in stocks, **price and value can differ; price is what you give, value is what you get.**"
> — 1983년 서한 (See's Candy)

> "bargains in business ownership, which simply are not available directly through corporate acquisition, can be obtained indirectly through stock ownership. **When prices are appropriate**, we are willing to take very large positions... with the expectation that excellent business results by corporations will translate over the long term into correspondingly excellent market value."
> — 1977년 서한

**핵심**: 가격(Price)은 지불하는 것, 가치(Value)는 얻는 것.適正価格에서만 매수.

---

## 프로젝트 적용 현황

| 원칙 | 주주서한 근거 | 프로젝트 적용 위치 |
|------|------------|----------------|
| 장기 가치 투자 | 1977~1978년 서한 "favorable long-term prospects" | `buffett_principles.py` - long_term_value 평가, AI 프롬프트 |
| 경제적 해자 | 1986년 "moat-around-the-castle", 1991년 "economic franchise" 3요건 | `buffett_principles.py` - economic_moat 평가 (ROE/PER 기반) |
| 재무 건전성 | 1979~1984년 "low leverage", "debt moderate in size" | `buffett_principles.py` - financial_soundness 평가 (부채비율/현금흐름) |
| 역발상 투자 | 1986/2004/2008년 "be fearful when others are greedy" | `buffett_principles.py` - contrarian 평가 (단기 등락률/52주 위치) |
| 이해 가능範囲 | 1977/1980년 "one that we can understand" | AI 프롬프트에 반영 (섹터/산업 분석 중시) |
| 가격 vs 가치 | 1983년 "price is what you give, value is what you get" | PER 기반 평가에 반영 |
