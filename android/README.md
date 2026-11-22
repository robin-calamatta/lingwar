# Lingwar for Android (Google Play)

The Android app is a **Trusted Web Activity (TWA)**: a small native wrapper that opens your live Firebase site full-screen in Chrome's engine, with no browser bar. That means:

- **Updates are automatic.** Anything you ship with `firebase deploy` reaches the Android app too. You only upload a new Android build when you change the app's name, icon or package settings.
- Offline play, voices, notifications, accounts and friends all work exactly like the web app.
- The app is tiny (well under 2 MB).

You build it once on your PC with Google's **Bubblewrap** tool. Everything else (store graphics, listing text, privacy policy, deletion page and Play Console answers) is already in this folder.

> Replace `YOUR-SITE.web.app` below with your real Firebase address, e.g. `lingwar-1a2b3.web.app`. Find it in the Firebase console under Hosting, or run `firebase hosting:sites:list`.

---

## 1. Deploy the website first

The Android app reads the live site, so deploy the latest web version first. It includes `privacy.html`, `delete-account.html` and the updated `manifest.webmanifest`:

```powershell
cd D:\repos\lingwar-deploy
firebase deploy
```
Check that these open in your browser:
- `https://YOUR-SITE.web.app/manifest.webmanifest`
- `https://YOUR-SITE.web.app/privacy.html`
- `https://YOUR-SITE.web.app/delete-account.html`

## 2. Install Bubblewrap (once)

```powershell
npm install -g @bubblewrap/cli
```
You need Node 18 or newer (you already have it for Firebase).

## 3. Create the Android project (once)

Keep the Android project in its own folder, **outside** the website repo:

```powershell
mkdir D:\repos\lingwar-android
cd D:\repos\lingwar-android
bubblewrap init --manifest=https://YOUR-SITE.web.app/manifest.webmanifest
```

**First run only:** it asks to download a Java JDK and the Android SDK for you. Answer **Y** to both, and **y** to accept the Android licences. This takes a few minutes and about 1 GB.

Then it asks about the app. Most answers come pre-filled from your site, so press Enter to accept them. Use these values:

| Question | Answer |
|---|---|
| Domain | `YOUR-SITE.web.app` |
| URL path | `/` |
| Application name | `Lingwar` |
| Short name | `Lingwar` |
| **Application ID** | `com.lingwar.app` *(permanent: can never change after publishing)* |
| Starting version code | `1` |
| Display mode | `standalone` |
| Orientation | `portrait` |
| Status bar colour | `#0F1226` |
| Splash screen colour | `#0F1226` |
| Icon URL | `https://YOUR-SITE.web.app/icon-512.png` |
| Maskable icon URL | `https://YOUR-SITE.web.app/icon-maskable-512.png` |
| Monochrome icon URL | *(leave empty)* |
| Include app shortcuts? | `Yes` |
| Play Billing | `No` |
| Geolocation permission | `No` |
| Key store location | press Enter (`android.keystore`) |
| Key name | press Enter (`android`) |

It then creates your **signing key**. Choose a strong password (you can use the same one for the key store and the key) and fill in your name and country.

Finally, open `twa-manifest.json` in this folder and check that it says `"enableNotifications": true`, so streak reminders work as Android notifications. If you changed anything, run `bubblewrap update`.

### ⚠️ Back up your key NOW
Copy `android.keystore` and your password somewhere safe, such as a password manager plus a USB stick or cloud drive. Every future update must be signed with this key. **Never commit it to GitHub.**

## 4. Build

```powershell
bubblewrap build
```
Enter the passwords when asked. It produces:
- **`app-release-bundle.aab`**: the file you upload to Google Play
- `app-release-signed.apk`: for installing on your own phone to test

If the build stops at the "PWA quality check", run `bubblewrap build --skipPwaValidation`.

**Optional, test on your phone first:** copy `app-release-signed.apk` to your Android phone, open it and allow "install unknown apps". You'll see a thin address bar at the top until step 7 is done. That's expected.

## 5. Create the app in Play Console

1. [Play Console](https://play.google.com/console) → **Create app**
   - App name: `Lingwar` · Default language: English · **App** · **Free**
   - Tick the declarations → Create
2. Work through **Dashboard → Set up your app**. Every answer is in [`store/play-console-answers.md`](store/play-console-answers.md).
3. **Main store listing**: text in [`store/listing.md`](store/listing.md), graphics in `store/`:
   - App icon: `store/app-icon-512.png`
   - Feature graphic: `store/feature-graphic-1024x500.png`
   - Phone screenshots: `store/screenshots/1.png` … `6.png`

## 6. Closed test (required for new personal accounts)

Google requires new personal developer accounts to run a **closed test with at least 12 testers, opted in for 14 days in a row**, before the app can go public.

1. **Test and release → Testing → Closed testing → Create track** (or use the default "Alpha").
2. **Testers**: create an email list with 12+ friends' Gmail addresses (aim for 15 to 20 in case people drop out).
3. **Create release → upload `app-release-bundle.aab`**. When asked about **Play App Signing**, accept Google's default (Google holds the final signing key, and yours becomes the "upload key").
4. Release name: `1.0 (1)` · Release notes: `First release of Lingwar!`
5. Choose countries (e.g. Canada, US, UK, Malta and so on) → **Review → Start rollout**.
6. After Google's review (a few hours to a few days), copy the **opt-in link** from the track's Testers tab and send it to your testers. Each one must tap **Become a tester**, then install from Play.
7. Keep everyone opted in, and ideally playing, for 14 days. Then **Dashboard → Apply for production** and answer the questions about your test.

## 7. Remove the address bar (Digital Asset Links)

Android only hides the browser bar when your site proves it owns the app. Do this once the first upload has been processed:

1. Play Console → your app → **Test and release → Setup → App signing** (sometimes called **App integrity**).
2. Copy the **SHA-256 certificate fingerprint** under **App signing key certificate**.
3. In your Android folder:
   ```powershell
   cd D:\repos\lingwar-android
   bubblewrap fingerprint add PASTE:THE:SHA256:HERE --name=play
   bubblewrap fingerprint generateAssetLinks --output=D:\repos\lingwar-deploy\public\.well-known\assetlinks.json
   cd D:\repos\lingwar-deploy
   firebase deploy
   ```
   The file now contains both your upload key and Google's signing key, so sideloaded test builds and Play installs both work.
4. Check that `https://YOUR-SITE.web.app/.well-known/assetlinks.json` opens and shows the fingerprints.
5. Uninstall and reinstall the app on your phone: the address bar is gone.

## 8. Allow Google sign-in from the app

Firebase console → **Authentication → Settings → Authorized domains**: make sure `YOUR-SITE.web.app` and `YOUR-SITE.firebaseapp.com` are listed (they normally are already). Inside the Android app, "Continue with Google" uses a full-page redirect instead of a pop-up. That's handled automatically.

## Updating later

- **Website, features, lessons or voices:** just `firebase deploy`. The Android app picks it up automatically.
- **Android side** (icon, name, Bubblewrap update, or when Google raises the required Android version each year):
  ```powershell
  npm update -g @bubblewrap/cli
  cd D:\repos\lingwar-android
  bubblewrap update
  bubblewrap build
  ```
  `bubblewrap update` bumps the version code automatically. Upload the new `.aab` to the same track.

## Troubleshooting

| Problem | Fix |
|---|---|
| Address bar visible at the top | Step 7 isn't done, or `assetlinks.json` doesn't open in a browser. Re-deploy and reinstall the app. |
| "Couldn't sign in with Google" in the app | Check step 8's authorized domains. |
| Build says the JDK or SDK is missing | `bubblewrap doctor`. Point it at the downloads with `bubblewrap updateConfig --jdkPath=... --androidSdkPath=...` |
| Lost `android.keystore` | Play Console → App signing → **Request upload key reset**. Google lets you register a new upload key. |
