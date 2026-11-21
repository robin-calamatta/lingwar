# Lingwar 🦥⚔️

Learn languages. Battle your friends. Become the best.

A mobile-first app people install from the browser onto their phone's home screen. Hosting, accounts and the database run on Firebase's free **Spark** plan, so no credit card is needed.

## What's in here

| File | What it does |
|---|---|
| `public/index.html` | The whole app: lessons, battles, leagues, accounts, friends, tour, admin panel |
| `public/sw.js` | Offline support and automatic updates |
| `public/audio/` | Pronunciation recordings for every word and sentence (about 7 MB) |
| `public/version.json` | Version stamp the app checks to know when an update is out |
| `public/manifest.webmanifest` + icons | Makes it installable as a phone app |
| `public/firebase-config.js` | Leave as is on Firebase Hosting (it configures itself) |
| `firestore.rules` | Server-side security, including who the admin is |
| `firebase.json` | Hosting, caching and rules config |

## First-time setup

Follow the step-by-step guide from our chat. In short:
1. Create a Firebase project on the free Spark plan.
2. Register a **web app** in the project.
3. Under Authentication, enable **Email/Password** and **Google**.
4. Create the **Firestore** database (Standard edition, production mode, default ID).
5. Deploy:
   ```bash
   npm install -g firebase-tools
   firebase login
   firebase use --add
   firebase deploy
   ```

## Shipping updates

Edit the files, then run `firebase deploy`. That's all: every deploy automatically stamps a new version (`scripts/stamp-version.cjs` runs first).

Installed apps pick up the new version on their own:
- **When it's checked:** when someone opens the app, when it comes back online, and every 30 minutes while it's open.
- **When it applies:** if they're on the map screen, it reloads straight away and shows "Lingwar updated". If they're mid-lesson or mid-battle, a ⬆️ button appears in the top bar and the update applies as soon as they finish.

## Offline play

After the first visit, everything needed to run (the app, the Firebase code and the fonts) is stored on the phone.
- **Works offline:** lessons, XP, streaks, quests, the shop, rival battles and Pass & Play. A 📴 icon shows in the top bar.
- **Syncs later:** progress, friend requests and battle results made offline are queued and sent when the phone reconnects.
- **Needs internet:** signing up or logging in for the first time on a device, and searching for new players.

## Admin panel (robin.calamatta@gmail.com)

1. Sign in with **Continue with Google** using robin.calamatta@gmail.com. Google accounts are already verified.
   - If you use email and password instead, first click the verification link that's emailed to you.
2. Go to **Profile → 🛡️ Admin panel**.

What you can do there:
- See every user with their email, @username, join date, **last active** time, XP, streak and course.
- Search by email, name or username, and filter by All, Active, Deactivated or Deleted.
- See how many users there are and how many were active in the last 24 hours and 7 days.
- **Deactivate or reactivate** a user. While deactivated, they're locked out on their next tap, can't save anything, and are hidden from search, leagues and friend lists.
- **Delete** a user. This erases their progress, username, friendships and battles, and blocks the account.
  - To also free up their email address, delete them in **Firebase Console → Authentication → Users**. Removing sign-in accounts needs a server, which the free plan doesn't include.

The admin email is written into `firestore.rules`, so the server enforces it. To change it, edit both `firestore.rules` and the `ADMIN_EMAIL` line in `public/index.html`, then deploy.

## Pronunciation audio

Every word and sentence can be tapped to hear it.
- **Which voice plays:** the phone's built-in voice where it has one (usually Spanish, French, German, Italian, Portuguese and English). Otherwise, the recordings in `public/audio/` play. Maltese always uses the recordings, because phones don't include a Maltese voice.
- **Offline:** each course's recordings download quietly in the background, so they also play offline.
- **Choosing the voice:** players can pick **Phone's voice** or **Lingwar recordings** in *Settings → Pronunciation voice*.

If you add or change words, regenerate the recordings and redeploy:
```bash
pip install espeakng-loader      # once
python scripts/generate-audio.py # needs ffmpeg installed
firebase deploy
```
The recordings come from the free, offline espeak-ng engine, so they sound robotic. For more natural audio, especially Maltese, you could later record a native speaker or generate them with a neural voice service. The app only needs one `.mp3` per word, so swapping them in is easy.

## Guided tour

New players get a 30-second walkthrough from Slomo after setup. Anyone can replay it from **Profile → Settings → App tour**.

## Free-tier limits (plenty for a friend group)
- **Firestore:** 50,000 reads and 20,000 writes per day
- **Hosting:** 10 GB storage and 360 MB transfer per day
- **Auth:** email/password and Google sign-in at no cost

On the Spark plan you can never be charged. If a limit is reached, that feature pauses until the next reset.

## Good to know
- **Notifications:** they appear on the phone while the app is open or was used recently, provided it's installed and notifications are allowed. Notifications that wake a closed phone need a server (Cloud Functions, paid plan only). That's a job for the native app later.
- **Guest mode:** people can play without an account, saved on that device only, and create an account later to sync and add friends.
