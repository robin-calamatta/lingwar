# Play Console answers for Lingwar

Answers for every item under **Dashboard → Set up your app**, based on what the app actually does. Review each one: you're the one declaring them to Google.

Replace `YOUR-SITE.web.app` with your Firebase address.

---

## Privacy policy
`https://YOUR-SITE.web.app/privacy.html`

## App access
**All or some functionality is restricted** → Add instructions:
- Create a test account for the reviewer first: open your site, choose **Sign up with email**, e.g. `lingwar.review@gmail.com` (any address you control) with a password, and finish the short onboarding.
- Instructions name: `Reviewer login`
- Username / password: the test account
- Any other information: `Sign in with the email and password above. Everything is free; nothing is locked behind payments.`

## Ads
**No, my app does not contain ads.**

## Content rating (IARC questionnaire)
- Email: your email · Category: **Game** *(or "Reference, News, or Educational" if you listed it as an Education app)*
- Violence: **cartoon/fantasy violence, mild**. Monsters are emoji characters "attacked" by answering questions, with no blood, gore or realistic harm. Answer *Yes* to fantasy/cartoon violence and *No* to realistic violence, blood or gore.
- Sexuality, language/profanity, drugs, alcohol, tobacco, gambling (including simulated): **No**
- **Users can interact or exchange content: Yes.** Players see each other's display names, usernames and avatars, can add friends and challenge each other. *There's no free-text chat.*
- Shares user's current physical location with other users: **No**
- Allows users to purchase digital goods: **No**
- Unrestricted internet access (web browser): **No**

Expected result: around **Everyone 10+ / PEGI 7**.

## Target audience and content
- Target age groups: **13–15, 16–17, 18 and over**. Leave the under-13 groups unticked: the app has accounts, usernames and social features, and choosing children's ages brings in the stricter Families policies.
- Could the app unintentionally appeal to children? Answer honestly. If asked, say it's designed for teens and adults learning languages.

## News app
**No**

## Data safety
**Does your app collect or share any of the required user data types?** **Yes**
- Is all user data encrypted in transit? **Yes**
- Do you provide a way for users to request that their data is deleted? **Yes**
  - In-app: Me → Settings → Delete my account
  - Web link (asked for under "Delete account URL"): `https://YOUR-SITE.web.app/delete-account.html`

**Data types collected** (all *Collected*, **not Shared**. Firebase is a service provider acting for you, which Google doesn't count as sharing):

| Category → type | Collected | Required? | Purposes | Processed ephemerally? |
|---|---|---|---|---|
| Personal info → **Email address** | Yes | Required | Account management, App functionality | No |
| Personal info → **Name** *(display name)* | Yes | Required | App functionality, Account management | No |
| Personal info → **User IDs** *(username, account ID)* | Yes | Required | App functionality, Account management | No |
| App activity → **App interactions** *(lessons, XP, scores, battles)* | Yes | Required | App functionality | No |
| App activity → **Other user-generated content** *(friend requests, challenges)* | Yes | Optional | App functionality | No |

**Not collected:** location, financial info, health, messages, photos/videos, audio, files, calendar, contacts, web browsing, app info and performance (no crash analytics), device or other IDs (no advertising ID).

## Government app
**No**

## Financial features
**My app doesn't provide any financial features.**

## Health
**My app doesn't have any health features.**

## Store settings
- App category: **Game → Educational**
- Contact email: your email (public on the listing)

## Countries
Pick where you want it, e.g. Canada, United States, United Kingdom, Ireland, Australia, Malta, Spain, France, Germany, Italy, Portugal, Brazil. *(Your trader status: non-trader for now. See your Play Console account details.)*

## Closed test → production
After 14 days with 12+ opted-in testers: **Dashboard → Apply for production**. Google asks how you recruited testers, what feedback you got and what you changed. Short honest answers work best, for example:
- *Recruited friends and classmates learning languages; ~15 testers on Android phones.*
- *Feedback: wanted slower audio, more games, co-op with friends. Added slow playback, arcade games, co-op and versus modes.*
- *Ready for production because testers have used it daily for two weeks and the core lessons, battles and sync are stable.*
