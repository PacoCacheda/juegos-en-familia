# Family Games (Juegos en familia)

> Home-made TV games played with a tablet, a phone or the TV remote.
> No accounts and no ads. Photos, names and scores stay on the TV.

*[Versión en español](README.md)*

**[See the games in action at kchda.pacocacheda.com](https://kchda.pacocacheda.com/)** (in Spanish)

At Christmas 2025 we played a drawing game at home that came with a subscription. A year later we no longer had it, so I made
our own.

| App | What it is |
|---|---|
| **Garabatos** | Draw and guess, with word families and three levels. Children get a picture and extra time; the youngest just paint. |
| **Borrones** | A picture appears little by little, and the first to shout what it is wins. Each home adds its own pictures. |
| **Fotomatón** | A photo booth: take photos with your phone and they show up framed on the TV. Includes a wheel of challenges. |
| **¿Qué suena?** | Name that tune: a snippet plays and the first to guess wins. No phones: there is a single buzzer in the middle, the TV remote or an iPad, and you answer by speaking to it. |
| **¿Quién sabe más?** | A quiz: the TV reads each question aloud and everyone answers at once with coloured buttons on their phone. The faster, the more points. |
| **Juegos en familia** | The TV screen that brings them together. Newly installed games show up on their own. |

## How it plays

Each animation shows the TV and the controller side by side. Names, drawings and the "photo" are made up, album covers are hidden, and the games are in Spanish.

**Juegos en familia**: the TV menu; pick with the remote, open with OK. *(Recreated from the code: it is a native Android screen that cannot be recorded from outside.)*

![The Juegos en familia menu](docs/menu.gif)

**Garabatos**: one person draws on the iPad, the TV shows it live and the rest guess.

![A round of Garabatos](docs/garabatos.gif)

**Borrones**: the picture appears little by little; the sooner you guess, the more points.

![A round of Borrones](docs/borrones.gif)

**Fotomatón**: take a photo with your phone, it shows up framed on the TV, plus a wheel of challenges.

![The Fotomatón](docs/fotomaton.gif)

**¿Qué suena?**: the names are entered on the iPad and the remote goes in the middle. The song plays in snippets (1, 3, 7 and 30 seconds); whoever knows it grabs the remote, presses OK and says it. If they're right, they pick their name on the TV with the arrows, and another OK moves on to the next song.

![A round of ¿Qué suena?](docs/que_suena.gif)

**¿Quién sabe más?**: the TV reads the question and everyone answers at once from their phone; a podium at the end.

![A round of ¿Quién sabe más?](docs/quien_sabe.gif)

## How it works

The TV app contains a small web server written without libraries. Nothing is installed on the phone: you scan a code and a
page opens. Photos, names and custom words stay on the TV.

## What leaves the house

Almost everything stays on the home network: photos, names, scores, drawings and custom questions are kept on the TV. Three
things go out:

- **¿Qué suena?** asks Apple for the songs in each game (30-second previews and covers). Apple sees which songs are requested and
  from which connection.
- **Voice.** What you say into the TV remote is transcribed by the TV's Google speech recognition, and what you say to the iPad,
  by Apple's. Each follows its own terms.
- **Reading aloud** in ¿Quién sabe más? uses the TV's own voice (Google), which can work offline.

## Design decisions

- **Rules first, then screens, then code.** Each game was agreed in writing and as a storyboard before it was programmed.
- **Eyes on the TV, not the phone.** Garabatos and Borrones share one controller that gets passed around. ¿Qué suena? has a
  single buzzer in the middle (the TV remote or the iPad): before each song the TV asks for it to be put back, and whoever grabs it
  first and gets it right scores. In ¿Quién sabe más? everyone has a phone, but only to press: the question and scores are on the TV.
- **All the start screens look alike.** "Who's playing?" with the player list, the settings on cards, and at the bottom
  "A game of about N minutes" and "Let's play!", the same in Garabatos, Borrones, ¿Qué suena? and ¿Quién sabe más?.
- **Wi-Fi lag costs no points.** In ¿Quién sabe más? the phone buttons are live from the moment the question appears, so nobody
  waits for the TV's signal. You may answer while the TV reads (it counts as second 0), and the TV times each answer from the end
  of the reading.
- **Use the microphone you have.** Browsers only give the microphone to secure (https) pages, and a guest's phone won't trust
  the TV. So ¿Qué suena? listens through the TV remote (which only opens its mic when a button is pressed, hence the OK) or an
  iPad that trusts a home-made certificate. On the iPad you tap "¡La sé!" and then "Pulsa y habla". Safari's dictation sometimes
  transcribes nothing; then you say it out loud and mark on the iPad what was right. The remote works better.
- **The TV doesn't know the word.** In Garabatos it never receives it while it is in play, so it can't give it away.
- **A Wi-Fi for guests.** In ¿Quién sabe más?, whoever runs the game can enter a guest Wi-Fi from their phone, and the lobby shows two codes: one
  to join that Wi-Fi and one to join the game. The password stays on the TV: phones only see the network name. The TV's address
  isn't shown under the codes, just what to do.
- **A Wi-Fi drop doesn't spoil the night.** The game carries on where it was, and photos wait on the phone.
- **Measured on the real device.** The median time from stroke to TV response is 47 ms on a Mi Box 3 and 33 ms on a Sony with
  Android 12. These are one-off readings, not a benchmark.

## Limits

- Tested only on a Xiaomi Mi Box 3 (Android 9) and a Sony BRAVIA (Android 12). Fotomatón, ¿Qué suena? and ¿Quién sabe más?, only on the Sony.
- Pages travel unencrypted over the local network, so use it on a Wi-Fi you trust. Anyone on it can see and delete the
  photos in Fotomatón.
- Borrones ships without pictures.
- ¿Qué suena? uses the 30-second previews and covers from Apple's public catalogue (no account). The TV downloads and keeps
  them, so the first game needs the internet. Apple's terms limit that content to promoting its store, not to entertainment, so the game
  shows the official Apple Music badge on the TV. Use it at your own risk.
- The "Review of 2026" questions in ¿Quién sabe más? go out of date and need redoing each year.

See the [Spanish README](README.md) for how to run and build it.

Designed by Francisco López Cacheda and built with AI assistance (Claude). MIT licence; third-party fonts and the QR library
keep their own. Borrones' sample pictures (also seen in its animation) are [Noto Emoji](https://github.com/googlefonts/noto-emoji)
by Google, Apache 2.0.

<a href="https://kchda.pacocacheda.com/"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/kchda-oscuro.svg"><img src="docs/kchda-claro.svg" alt="KCHDA" height="26"></picture></a>
