# বুলেটিন.৬০ (Bulletin.60) — GitHub Pages সংস্করণ

## দ্রুত শুরু (চেকলিস্ট)
1. GitHub-এ `bulletin60` নামে Public রিপোজিটরি বানিয়ে এই zip-এর **সব** ফাইল আপলোড করুন (`.github` ফোল্ডারসহ)।
2. Settings → Pages → Source: **GitHub Actions**।
3. Settings → Secrets and variables → Actions → Variables: `SITE_URL` = `https://USERNAME.github.io/bulletin60`, `CONTACT_EMAIL` = আপনার ইমেইল।
4. Actions ট্যাবে কাজ শেষ হলে সাইট খুলুন: `https://USERNAME.github.io/bulletin60/`
5. অ্যাডমিন: `.../bulletin60/admin/` — Fine-grained token দিয়ে লগইন করুন (নিচে নিয়ম আছে)।
6. নমুনা ৬টা খবর অ্যাডমিনের "ডিলিট" থেকে মুছে নিজের খবর দিন।
7. পরে: Search Console (`GSC_VERIFY`), Analytics (`GA_ID`), ডোমেইন কিনে AdSense (`ADSENSE_CLIENT`) — নিচের টেবিল দেখুন।


খবর থাকে `news.json`-এ। অ্যাডমিন প্যানেল থেকে খবর দিলে সেটা এই ফাইলে জমা হয়,
তারপর GitHub Actions নিজে থেকে `build.py` চালিয়ে প্রতিটা খবরের আলাদা পেজ বানিয়ে সাইট লাইভ করে।

## একবারের সেটআপ
1. GitHub-এ নতুন রিপোজিটরি বানান (যেমন `bulletin60`) — **Public** রাখুন (ফ্রি Pages-এর জন্য)।
2. zip-এর ভেতরের সব ফাইল রিপোজিটরিতে আপলোড করুন।
   ⚠️ `.github` ফোল্ডারটাও যেন যায় — ব্রাউজারে আপলোড করলে ফোল্ডারটা ধরে টেনে ছাড়ুন।
3. রিপোজিটরি → **Settings → Pages → Source: GitHub Actions** বাছাই করুন।
4. **Settings → Secrets and variables → Actions → Variables** ট্যাবে নতুন ভেরিয়েবল:
   `SITE_URL` = `https://USERNAME.github.io/REPO`
5. **Actions** ট্যাবে গিয়ে "সাইট লাইভ করা" চালু হয়েছে কিনা দেখুন (না হলে Run workflow)।
   ১–২ মিনিট পর সাইট খুলবে: `https://USERNAME.github.io/REPO/`

## অ্যাডমিন প্যানেল
ঠিকানা: `https://USERNAME.github.io/REPO/admin/`

প্রথমবার লগইনের জন্য একটা টোকেন লাগবে:
GitHub → Settings → Developer settings → Personal access tokens → **Fine-grained tokens** → Generate new token
- Repository access: **Only select repositories** → শুধু এই রিপো
- Permissions → **Contents: Read and write**
- মেয়াদ (Expiration) নিজের মতো দিন; মেয়াদ শেষ হলে নতুন টোকেন বানিয়ে আবার লগইন করবেন।

টোকেন শুধু আপনার ব্রাউজারে থাকে। অন্য কেউ অ্যাডমিন পেজ খুললেও টোকেন ছাড়া কিছু বদলাতে পারবে না।
টোকেন কাউকে দেবেন না, রিপোজিটরির কোনো ফাইলে লিখবেন না। অন্যের কম্পিউটারে লগইন করলে কাজ শেষে লগআউট করুন।

## বাংলা + English
- সাইটের বাংলা সংস্করণ মূল ঠিকানায়, English সংস্করণ `/en/`-এ। উপরের বোতাম দিয়ে ভাষা বদলানো যায়।
- অ্যাডমিনে খবরের English অংশ পূরণ করলে সেটা English সাইটেও দেখাবে, খালি রাখলে শুধু বাংলায় থাকবে।

## ছবি
- অ্যাডমিন থেকে যেকোনো ছবি দিন; ব্রাউজারেই ছোট করে (চওড়া ১২০০px, WebP) `images/` ফোল্ডারে জমা হয়।
- খবর মুছলে বা ছবি বদলালে পুরোনো ছবিও মুছে যায়।

## বিভাগ
- বিভাগ থাকে `categories.json`-এ (বাংলা নাম, ইংরেজি নাম, রং)। অ্যাডমিনের বিভাগ তালিকায় "+ নতুন বিভাগ" দিয়েও যোগ করা যায়।
- প্রতিটা বিভাগের নিজের পেজ আছে: `category/national.html`, `en/category/national.html` ইত্যাদি।

## নমুনা খবর
শুরুতে থাকা ৬টা খবর আর `images/`-এর ছবিগুলো নমুনা — আসল খবর দেওয়ার পর অ্যাডমিন থেকে মুছে দিন।

## পরে নিজের ডোমেইন কিনলে
- GitHub Pages-এই রাখতে পারেন: Settings → Pages → Custom domain-এ ডোমেইন বসান,
  আর `SITE_URL` ভেরিয়েবল নতুন ডোমেইনে বদলান। এটা ফ্রি।
- AdSense-এর জন্য নিজের ডোমেইন লাগবে (`github.io` ঠিকানায় অনুমোদন হয় না)।
  অনুমোদনের পর `build.py`-তে `ADSENSE_CLIENT = "ca-pub-..."` বসিয়ে কমিট করুন — বিজ্ঞাপন আর `ads.txt` নিজে চালু হবে।
- আলাদা হোস্টিংয়ে নিতে চাইলে `python build.py` চালিয়ে `site/` ফোল্ডার আপলোড করলেই হবে।

## SEO, ট্র্যাকিং ও AdSense — কোথায় কী বসাবেন
সব মান GitHub → Settings → Secrets and variables → Actions → **Variables**-এ বসান (কোড বদলাতে হবে না)।
বসানোর পর Actions ট্যাব থেকে "Run workflow" চাপুন বা যেকোনো খবর সেভ করুন।

| ভেরিয়েবল | কী দেবেন | কোথা থেকে পাবেন |
|---|---|---|
| `SITE_URL` | সাইটের পুরো ঠিকানা, শেষে `/` ছাড়া | নিজের ডোমেইন বা `https://USERNAME.github.io/REPO` |
| `CONTACT_EMAIL` | যোগাযোগের ইমেইল | — |
| `GSC_VERIFY` | Search Console-এর HTML tag-এর `content="..."` অংশটুকু | search.google.com/search-console → URL prefix → HTML tag |
| `GA_ID` | `G-XXXXXXXXXX` | analytics.google.com → Admin → Data streams → Web |
| `ADSENSE_CLIENT` | `ca-pub-...` | AdSense → Account → Account information |
| `AD_SLOT` (ঐচ্ছিক) | Display ad unit-এর slot নম্বর | AdSense → Ads → By ad unit |

- `ADSENSE_CLIENT` দিলে Auto ads চালু হয় আর `ads.txt` তৈরি হয়। `AD_SLOT`-ও দিলে খবরের ভেতরে ও তালিকায় নির্দিষ্ট জায়গায় বিজ্ঞাপন বসে।
- `ads.txt` ডোমেইনের মূলে থাকতে হয় (`yourdomain.com/ads.txt`) — তাই AdSense-এর জন্য নিজের ডোমেইন লাগবে।
- Search Console যাচাই হলে সেখানে `sitemap.xml` জমা দিন।
- AdSense → Privacy & messaging থেকে ইউরোপের পাঠকদের জন্য সম্মতি (consent) বার্তা চালু করুন — Google এটা চায়।

## লোগো
- লোগো (`images/logo-bn.png`, `images/logo-en.png`) লিপিঘরের **Li Bhasa 52** ফন্টে লেখা ছবি। ফন্ট ফাইল সাইটে রাখা হয়নি —
  লিপিঘরের লাইসেন্সে ডিজাইনে ব্যবহার ফ্রি, কিন্তু ওয়েবফন্ট হিসেবে ব্যবহার করতে ইমেইলে অনুমতি লাগে। তাই লোগো ছবি হিসেবে দেওয়া।
- কৃতজ্ঞতা জানাতে চাইলে (ঐচ্ছিক): "Font Credit- lipighor.com"
