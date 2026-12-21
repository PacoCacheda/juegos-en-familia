# Family Games (Juegos en familia)

> Home-made TV games that use a phone or tablet as the controller.
> No accounts, no ads, and nothing leaves your home Wi-Fi.

*[Versión en español](README.md)*

![Garabatos, Borrones and Fotomatón on the TV](docs/pantallas.png)

*Names, drawing and "photo" are made up. The games are in Spanish.*

At Christmas 2025 we played a drawing game at home that came with a subscription. A year later we no longer had it, so I made
our own.

| App | What it is |
|---|---|
| **Garabatos** | Draw and guess, with word families and three levels. Children get a picture and extra time; the youngest just paint. |
| **Borrones** | A picture appears little by little, and the first to shout what it is wins. Each home adds its own pictures. |
| **Fotomatón** | A photo booth: take photos with your phone and they show up framed on the TV. Includes a wheel of challenges. |
| **Juegos en familia** | The TV screen that brings them together. Newly installed games show up on their own. |

## How it plays

Each animation shows the TV and the controller side by side. Names, drawings and the "photo" are made up; the games are in Spanish.

**Juegos en familia**: the TV menu; pick with the remote, open with OK. *(Recreated from the code: it is a native Android screen that cannot be recorded from outside.)*

![The Juegos en familia menu](docs/menu.gif)

**Garabatos**: one person draws on the iPad, the TV shows it live and the rest guess.

![A round of Garabatos](docs/garabatos.gif)

**Borrones**: the picture appears little by little; the sooner you guess, the more points.

![A round of Borrones](docs/borrones.gif)

**Fotomatón**: take a photo with your phone, it shows up framed on the TV, plus a wheel of challenges.

![The Fotomatón](docs/fotomaton.gif)

## How it works

The TV app contains a small web server written without libraries. Nothing is installed on the phone: you scan a code and a
page opens. Photos, names and custom words stay on the TV.

## Design decisions

- **Rules first, then screens, then code.** Each game was agreed in writing and as a storyboard before it was programmed.
- **Nobody stares at their own phone.** The games share one controller that gets passed around; everyone else watches the TV
  and shouts.
- **The TV doesn't know the word.** In Garabatos it never receives it while it is in play, so it can't give it away.
- **A Wi-Fi drop doesn't spoil the night.** The game carries on where it was, and photos wait on the phone.
- **Measured on the real device.** The median time from stroke to TV response is 47 ms on a Mi Box 3 and 33 ms on a Sony with
  Android 12. These are one-off readings, not a benchmark.

## Limits

- Tested only on a Xiaomi Mi Box 3 (Android 9) and a Sony BRAVIA (Android 12). Fotomatón, only on the Sony.
- Pages travel unencrypted over the local network, so use it on a Wi-Fi you trust. Anyone on it can see and delete the
  photos in Fotomatón.
- Borrones ships without pictures.

See the [Spanish README](README.md) for how to run and build it.

Designed by Francisco López Cacheda and built with AI assistance (Claude). MIT licence; third-party fonts and the QR library
keep their own.

<a href="https://pacocacheda.com/kchda.html"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/kchda-oscuro.svg"><img src="docs/kchda-claro.svg" alt="KCHDA" height="26"></picture></a>
