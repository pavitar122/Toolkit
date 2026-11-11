# Jigyasa (जिज्ञासा) — how to write a viral Hindi fact video

Channel promise: **दुनिया के चौंकाने वाले सच** — shocking, true, surprising facts, told like a gripping story.
Audience: Indian YouTube viewers on phones and TVs, Hindi first. Length: 10–20 minutes.

## Structure (documentary.json)
| part | what | how long |
|---|---|---|
| **hook** (chapter with `"hook": true`, no chapter card) | the single most shocking line + a promise: "…और इस वीडियो के आखिर में जो सच आप जानेंगे, वो आपको हैरान कर देगा।" | 15–30 s |
| channel sting + episode title | automatic (brand intro, then the skin's title page) | ~8 s |
| **chapters** = the facts / parts of the story, each with a short punchy title | 1–2.5 min each, 6–12 chapters | most of the video |
| last chapter | the biggest reveal, then a 1-line recap and a question for the comments (`comment_question`) | 1–2 min |
| end screen | automatic, in the skin's look (`outro_sec`) | ~7 s |

Two formats work:
- **One topic, deep** (e.g. "रूपकुंड झील का रहस्य"): chapters = discovery → the mystery → theories → the science → the twist → what it means today.
- **List video** (e.g. "भारत के 7 सबसे रहस्यमयी गाँव"): each chapter = one item, counted down to the best one; chapter title = the item's name.

## Writing rules (Hindi)
- Spoken Hindustani as a top Indian facts channel would say it: short sentences, everyday words, English words where people use
  them (साइंटिस्ट, रिसर्च, सैटेलाइट). Not textbook Hindi.
- Talk to the viewer: "सोचिए…", "क्या आप जानते हैं…", "यकीन नहीं होगा, लेकिन…".
- **Open loops** at the end of every chapter so people keep watching: "लेकिन असली रहस्य तो अभी बाकी है…",
  "और यहीं से कहानी पलट जाती है…". Never give away the best fact early.
- One idea per scene (an image every ~5–6 s, ~12–16 words of narration). Numbers in `text` as words (साठ करोड़),
  in `caption` as digits (60 करोड़). Mark 1–2 power words per scene with `*…*`: `*रहस्य*`, `*हड्डियाँ*`.
- Facts must be true and checkable. Say "माना जाता है" / "वैज्ञानिकों का कहना है" for disputed things; no made-up numbers.
  Put 1 `fact` card in roughly every 3rd scene (the big number of that moment).
- Respect: no mocking of religions, communities or tribes; for sensitive places (North Sentinel, temples) stay factual.

## Image prompts (English, for Google Flow)
- Cinematic, photorealistic, dramatic light, 16:9, no text. Real places → describe them ("an ancient Himalayan glacial lake
  at 5,000 m surrounded by snow and scattered old bones"). No real people's faces: use silhouettes, hands, crowds from behind.
- Vary shot types like a film: wide establishing → medium → close detail → map/aerial → reaction (silhouette).

## Voice
Brand voice (Gemini `Charon`, deep narrator with a lively style direction) from brands/jigyasa.json. ~155 words/min (measured with Fenrir; Charon may read a little slower, so re-check after the first `tts`):
10 min ≈ 1,350 words, 15 min ≈ 2,050 words, 20 min ≈ 2,750 words (`DK new --minutes N` prints the exact target).

## Topic bank (from the channel plan)
India: शनि शिंगणापुर (बिना दरवाज़ों का गाँव) · कुलधरा (रातोंरात खाली हुआ गाँव) · रूपकुंड (कंकालों की झील) · कैलाश पर्वत (जिसे कोई नहीं चढ़ा) ·
भाखड़ा–नंगल ट्रेन (75+ साल से मुफ़्त) · मावलिननॉन्ग (एशिया का सबसे साफ़ गाँव) · कोडिन्ही (जुड़वाँ बच्चों का गाँव) · लोनार झील (उल्कापिंड से बनी) ·
दशरथ मांझी (पहाड़ काटने वाला इंसान) · नॉर्थ सेंटिनल द्वीप.
World mysteries: बरमूडा ट्रायंगल · नरक का दरवाज़ा (तुर्कमेनिस्तान) · तिब्बत के ऊपर विमान क्यों नहीं उड़ते · प्रिप्यात (चेर्नोबिल) · पॉइंट नीमो.
Strange countries: बिना एयरपोर्ट/सेना/राजधानी वाला देश · उत्तर कोरिया के हेयरकट नियम · नॉर्वे का आधी रात का सूरज · जापान की ट्रेन की माफ़ी · आइसलैंड में मच्छर नहीं.
Body & science: पेट की नई परत · 11 दिन बिना नींद · खुद को गुदगुदी क्यों नहीं कर पाते · 68 साल की हिचकी · बिना सूट अंतरिक्ष में.
Money & records: मनसा मूसा · मंदिरों का सोना · इतिहास की सबसे महंगी गलती.
