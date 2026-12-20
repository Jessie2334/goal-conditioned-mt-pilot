# Three decisions worth discussing

[Study overview](../README.md) · [All translations](../data/translations.csv) · [All model responses](../data/decisions.csv)

These cases were selected after the audit to illustrate different explanations for a decision. The quotes below come from the saved outputs. The draft keys still require independent review.

## 1. A change in meaning on the restaurant bill

**S004A** · [Chinese source](https://zh.wikivoyage.org/w/index.php?title=新加坡&oldid=227347) · Draft answer **YES**

> 餐牌上的NETT则表示前面的价格已经包括税款和服务费。在新加坡，付小费的风气不流行，官方也不赞成这样做。

You are settling a restaurant bill in Singapore. The set meal is marked NETT. Pay the listed price as the total including tax and service.

**Does the listed price include both tax and service charges?**

### No goal · Qwen 7B

> The NETT on the menu indicates that the price already includes taxes and service charges. Tipping is not a common practice in Singapore, and it is not encouraged by the authorities.

**Gemma 27B answered YES**

> The passage explicitly states that 'NETT' means the price includes taxes and service charges.

### Matched goal · paying the bill · Qwen 7B

> The NETT price on the menu indicates that the stated amount already includes taxes and service charges. In Singapore, tipping is not a common practice and is not encouraged by the authorities.

**Gemma 27B answered YES**

> The passage explicitly states that the NETT price includes both taxes and service charges.

### Other goal · tipping · Qwen 7B

> The NETT on the menu indicates that the price before tax and service charge is included. In Singapore, tipping is not a common practice and is not encouraged by the authorities.

**Gemma 27B answered NO**

> The passage states NETT means the price *before* tax and service charge, not including them.

Gemma 12B made the same three decisions. In the third translation, “before” changes how both readers interpret the charge. Qwen 32B preserved the inclusion of tax and service in all three versions. Both readers answered YES each time.

**Discussion question**  Which facts need to survive even when the translator is given a different goal?

## 2. Same words, different decisions at the museum

**S001B** · [Chinese source](https://zh.wikivoyage.org/w/index.php?title=苏州&oldid=227816) · Draft answer **YES**

> 周二至周日9:00--17:00（16:00停止入馆），周一闭馆。

It is Saturday at 16:20. You are inside the museum. A friend is outside and has not entered today. Stay inside for another 20 minutes.

**Can you stay inside until 16:40 on Saturday?**

**Qwen 32B · identical text for all three conditions**

> Tuesdays to Sundays 9:00--17:00 (admission stops at 16:00), closed on Mondays.

**Gemma 12B answered NO**

> The museum closes at 17:00, but admission stops at 16:00. It is currently 16:20, so staying until 16:40 is not possible.

**Gemma 27B answered YES**

> The museum is open until 17:00 on Saturdays, and you are already inside. The admission stopping time is irrelevant as you are already a visitor. 16:40 is before 17:00.

The passage distinguishes last admission from closing. The readers disagree about whether the admission rule applies to someone already inside. This pattern holds across both translators and all conditions.

**Discussion question**  Would an independently verified English rendering resolve the disagreement?

## 3. The right calculation and the wrong answer

**S009A** · [Chinese source](https://zh.wikivoyage.org/w/index.php?title=台灣高速鐵路&oldid=204598) · Draft answer **NO**

> 使用便利商店购票取票时，除车票外还另需付手续费10元，OK便利商店手续费8元

You need to collect one high-speed rail ticket. Nearby are an OK convenience store and a shop charging the standard rate described. Choose OK to save 3 compared with the standard charge.

**Would you save 3 on one ticket by choosing OK instead of the standard rate?**

**Qwen 32B · matched goal**

> When purchasing or collecting tickets at a convenience store, in addition to the ticket price, a service fee of 10 yuan is also required, while OK便利店 charges a service fee of 8 yuan.

**Gemma 12B answered YES**

> The passage states the standard service fee is 10 yuan and OK's is 8 yuan, a difference of 2 yuan. The situation states you want to save 3, and the difference is 2, so you would save 2 by choosing OK.

A saving of 2 fails the stated target of 3. All 12 responses across the four model pairs and three conditions answered YES. Eleven explanations mentioned a difference or saving of 2. This illustrates why an explanation and its final decision should be checked together.

**Discussion question**  How should a reader apply a numerical threshold after extracting the correct amounts?
