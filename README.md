<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/custom_components/blattwaechter/brand/icon@2x.png" width="130" alt="Blattwächter"></p>
<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/mascot-faces.png" width="360" alt="The Blattwächter guardian in five moods"></p>

# Blattwächter for Home Assistant

[![Validate](https://github.com/DanStasiak/blattwaechter/actions/workflows/validate.yml/badge.svg)](https://github.com/DanStasiak/blattwaechter/actions/workflows/validate.yml)
[![Release](https://img.shields.io/github/v/release/DanStasiak/blattwaechter)](https://github.com/DanStasiak/blattwaechter/releases)
![Home Assistant 2026.10+](https://img.shields.io/badge/Home%20Assistant-2026.10%2B-41BDF5.svg)
[![License: MIT](https://img.shields.io/github/license/DanStasiak/blattwaechter)](LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-%E2%98%95-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/dstasiak) [![Support via PayPal](https://img.shields.io/badge/PayPal-Support-0070BA?logo=paypal&logoColor=white)](https://paypal.biz/DanStasiak)

🇩🇪 [Deutsche Version](README.de.md)

**Your AI co-grower for Home Assistant.** An AI looks at your plant every day, reads your sensors and tells you how it is doing and what to do next. Around it sits everything a grow needs: seeds, plantings from day 1 to harvest, care log, photos, live values and charts.

English and German, light and dark, phone and desktop. You choose the AI: a cloud service or a model that runs at home.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/overview.webp" width="720" alt="Overview with a planting on day 49"></p>

[![Open your Home Assistant instance and add this repository to the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=DanStasiak&repository=blattwaechter&category=integration)

## Install
1. In Home Assistant open the Marketplace, add `https://github.com/DanStasiak/blattwaechter` from its link (type: integration) and install **Blattwächter**.
2. Restart Home Assistant.
3. Settings → Devices & services → Add integration → **Blattwächter**.

Without the Marketplace: copy `custom_components/blattwaechter` into your `config/custom_components` folder and restart.

## The AI co-grower
1. **It looks.** Once a day, or when you tap **Ask the AI**, the AI sees a fresh picture from the plant's camera.
2. **It knows the plant.** It also gets the day count, temperature, humidity, soil and light, the last waterings and feedings, your newest notes and its own last verdict.
3. **It tells you.** Healthy, keep an eye on it, or needs help, with the reason in plain words and one small next step.
4. **It keeps the log.** The daily check writes one entry and saves its picture. You can switch that off.
5. **The guardian shows it.** His face changes with the verdict, so one glance at the page is enough.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/ai.webp" width="720" alt="A planting with the verdict of the AI"></p>

**Switch it on:** set up any AI integration that offers an [AI Task](https://www.home-assistant.io/integrations/ai_task/) and can read pictures, and make it the default for AI tasks in Home Assistant. In Blattwächter open a planting → **Settings and sensors**, pick the camera and tick the daily check.

**Good to know:** the AI only advises. It never switches a device and never waters or feeds by itself. It can be wrong, so look at the plant before you act. The picture and the readings above go to the AI service you chose, and that service may charge for it. If the camera gives no picture, the page tells you since when. Without an AI everything else works the same.

## What it does
- **A guardian with moods:** he smiles when all is well, looks alert when feeding is due today, and lets his leaves hang when a plant needs you.
- **Growth stages as a picture:** seedling, young plant, stretching, flowering, buds or fruit, ready to harvest. You see at a glance where your plant is.
- **Varieties:** seed packs with what is left in them, shop, facts, tags, notes and a wishlist.
- **Plantings:** one page each, with a day counter, harvest window, growing, drying, storage and result.
- **Target ranges:** set them for temperature, humidity, VPD and the water tank. Values outside are marked and the guardian looks alert.
- **Control from the same place:** tap a live value for its history, or to switch a lamp, fan or humidifier with the controls of Home Assistant.
- **Care log:** water and fertiliser with dose and pH, and a reminder on the page when the next feed is due.
- **Your sensors:** pick temperature, humidity, CO2, soil, light, water tank, the drying sensors and a camera per planting. See live values and charts of the whole planting. VPD is worked out for you.
- **Photos:** upload them or take one with your camera. Place and camera data are removed first.
- **Equipment:** what you own and which planting uses it.
- **Safe copy:** a small file about one planting to give away, without places, prices or sensors. Switch on **Share view** next to the search, then open the planting.

| Charts | Shelf | Phone, dark, German |
|---|---|---|
| <img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/charts.webp" width="330" alt="Charts"> | <img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/shelf.webp" width="330" alt="Shelf"> | <img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/phone-dark-de.webp" width="150" alt="Phone"> |

## On your dashboards
Blattwächter has its own page, and it also fits into any page of your Home Assistant. Edit a dashboard, add a card, pick **Blattwächter** and choose a planting.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/cards.webp" width="820" alt="The cards of Blattwächter, Wasserwächter and Luftwächter on a dashboard"></p>

The card shows the live camera, the last photo or the time-lapse, the growth stage as a drawing, the harvest, the verdict of the AI, the climate with small curves, the next feeding and your devices. Tap a value for its history, or the name to open the app. Without a planting it lists everything that is growing.

**Do you already have a page full of cards?** [How to replace old cards with ours](https://github.com/DanStasiak/wasserwaechter/blob/main/docs/PANELS.md) shows what to replace, what to keep and how nothing gets lost.

**Three guardians, one card.** With [Wasserwächter](https://github.com/DanStasiak/wasserwaechter) and [Luftwächter](https://github.com/DanStasiak/luftwaechter-ha) the card gets the tabs **Plant**, **Water** and **Air**. Each guardian also has a card of its own.

```yaml
type: custom:blattwaechter-card
planting: tomato.g1   # id or name; leave out for the short list
# picture: false   stage: false   verdict: false   climate: false
# family: false    devices: false  tabs: false     language: de
```

If only administrators may see the journal, the card is empty for everybody else.

<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/stages.webp" width="760" alt="The six growth stages: seedling, young plant, stretching, flowering, buds or fruit, ready to harvest"></p>

**The growth stage** goes from seedling, young plant and stretching to flowering, buds or fruit and ready to harvest. It is found from the harvest window, the photo of the daily AI check, the name of the current phase and the flowering date. Wrong? Choose it yourself under Settings and sensors.

## On the desktop
At the bottom of the page choose **Open in its own window**. The journal then fills a window of its own, without the Home Assistant sidebar.

## Move to another Home Assistant
1. In the old one, open **Your data: export and import** at the bottom of the page and choose **Export everything**.
2. In the new one, choose **Import from another Blattwächter** and pick that file.
3. If sensors or cameras have other names there, Blattwächter lists them and you pick the new ones.

The file holds everything: varieties, plantings, logs, photos, equipment, sensor choices and settings. It is not encrypted, so treat it as private.

## Set up your sensors
1. Open a planting and tap **Change sensors** next to *Climate now* (or **Settings** next to *Ask the AI*).
2. Each line says what the sensor is for, which one is used and its value right now. Tap **Choose** or **Change**, type a part of the name and pick it.
3. The sections **Limits and warnings**, **Feeding** and **AI co-grower and health** switch on the rest.

The question mark on the page answers "How do I …" step by step, takes you to the right setting, and explains what every reading means.

## Find the settings of a planting
1. Tap **Open planting** under *Now growing*, or tap **Plantings** and pick one.
2. Stay at the top of its page. Under the day count, next to **Ask the AI**, tap **Settings**. **Settings and sensors**, a little further down, opens the same window.
3. Tap a heading to open its part, for example **AI co-grower and health**. **Save** keeps your changes, **Cancel** leaves everything as it was.

On a wide screen the list on the left scrolls by itself. To move the page, keep the mouse over the right side.

## The buttons are missing?
- **Share view is on.** A bar at the top says so: tap **Switch off** in it. Share view is for showing the page to somebody. It hides prices, sensors, places and everything for editing, and deletes nothing. Each browser remembers it by itself, so it can be on at the computer and off on the phone.
- **You can only read.** Only administrators of Home Assistant can change things. Sign in with an administrator account.
- **The planting is finished.** *Ask the AI* and the settings next to it stand at running plantings only. Use **Settings and sensors**.

## Update
New versions show up as a bar on the page (for administrators): **Update now**, then **Restart Home Assistant**. The usual way through Settings → Updates works as well.

**Did it work?** The version in use stands at the very bottom of the page. Compare it with the [changelog](CHANGELOG.md). Still the old one? Restart Home Assistant, then reload the page.

## Entities
Each running planting is a device with three entities. They disappear when the planting is finished.

| Entity | State | Attributes |
|---|---|---|
| Health | good, fair, poor, or unknown when the verdict is older than three days | reason, next_step, judged_by, judged_on |
| Day | days since day 1 | |
| Attention | on when something needs you | reasons: temp_low, temp_high, hum_low, hum_high, vpd_low, vpd_high, tank_low, soil_dry, drying_humid, too_wet, feed_overdue, no_picture, health_poor; phase; water and drying |

## With the other guardians
<p align="center"><img src="https://raw.githubusercontent.com/DanStasiak/blattwaechter/main/docs/family.webp" width="720" alt="The guardians side by side"></p>

**One bar for all.** If more than one guardian is installed, the bar at the top takes you from one to the next. The small faces show how things stand there, and an orange or red dot means: have a look. The language you pick there counts for all of them in this browser.

Each app works alone. Together they do more:
- **[Wasserwächter](https://github.com/DanStasiak/wasserwaechter):** choose the planting in the settings of its zone. Its warnings appear at the plant, dry soil is reported only once, you see when the plant will need water, every watering goes into the care log, and after the harvest the zone goes quiet. If a plant looks unwell in soil that has been wet for a day, you are told not to water.
- **[Luftwächter](https://github.com/DanStasiak/luftwaechter-ha):** while a harvest dries, its room tells Blattwächter how humid the air is and what to do about it. In cold weather it asks for short airing where plants grow. Blattwächter finds the room from the sensors of the plant; if it is wrong, choose it under **Settings and sensors → The planting → Room**.
- **[Spawächter](https://github.com/DanStasiak/spawaechter)** looks after the hot tub: frost, costs and care. It has nothing to do with plants, but it shares the bar, the look and the language.
- **[Stromwächter](https://github.com/DanStasiak/stromwaechter)** watches solar system, battery, freezers and the use at night, and speaks up when power is lost. It works on its own too.
- **The AI** sees the last waterings and the air of the room as well.

For developers: [the common language](docs/FAMILY.md).

> **What do you think?** One app above all guardians, with one “Do now” list for the whole house: so far only an idea. Look at the preview and tell me with one click if you would use it: [stasiak.net](https://www.stasiak.net/#hauswaechter). It would cost a small amount; the guardians stay free.

## Blueprints
| Blueprint | What it does |
|---|---|
| [Plant needs attention](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanStasiak%2Fblattwaechter%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fblattwaechter%2Fattention.yaml) | Runs your actions when a planting needs attention for a while |
| [Health changed](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanStasiak%2Fblattwaechter%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fblattwaechter%2Fhealth_changed.yaml) | Runs your actions when the verdict changes to a level you choose |
| [Daily plant report](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FDanStasiak%2Fblattwaechter%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fblattwaechter%2Fdaily_report.yaml) | One short text about your plants, once a day |

## Automations
Five actions work with the journal. The id of a planting is shown on its page.

```yaml
triggers:
  - trigger: time
    at: "12:00:00"
actions:
  - action: blattwaechter.take_photo
    data:
      planting: tomato-red-cherry.g1
      camera: camera.greenhouse
      caption: Daily photo
```

`blattwaechter.add_care` records water or fertiliser, `blattwaechter.add_entry` writes a log entry.

`blattwaechter.ai_check` asks the AI and returns its verdict, for example to send yourself a message when a plant needs help. `blattwaechter.set_health` takes a verdict from anywhere else.

```yaml
triggers:
  - trigger: time
    at: "18:00:00"
actions:
  - action: blattwaechter.ai_check
    data:
      planting: tomato-red-cherry.g1
    response_variable: check
  - if: "{{ check.level == 'poor' }}"
    then:
      - action: notify.notify
        data:
          message: "{{ check.text }} {{ check.tip }}"
```

## Good to know
- Questions? Tap the question mark on the page or see [SUPPORT.md](SUPPORT.md).
- Everyone in the house can read the journal; only administrators can change it. An option limits it to administrators altogether.
- Charts need sensors with long-term statistics (a `state_class`). Temperatures are shown in °C.
- Photos are served without a login under a random 128-bit address, like pictures you upload to Home Assistant itself. Anyone who has the exact address can open the photo.
- The journal is part of your Home Assistant backups.
- Removing the integration leaves your journal on disk: `.storage/blattwaechter.*` and the folder `blattwaechter`.

## From the same house
[Luftwächter for Home Assistant](https://github.com/DanStasiak/luftwaechter-ha) looks after the air in your rooms, and there is a [Windows widget](https://github.com/DanStasiak/airguard-widget) too.

## Support
Found a problem? [Open an issue](https://github.com/DanStasiak/blattwaechter/issues). If you like it, you can [buy me a coffee](https://buymeacoffee.com/dstasiak) or [use PayPal](https://paypal.biz/DanStasiak).

MIT License. The fonts Figtree and Gabarito are included under the SIL Open Font License.

<p align="center"><a href="https://www.stasiak.net"><img src="https://www.stasiak.net/brand/banner-github.png?v=5" width="640" alt="Dan Stasiak: Home Assistant tools, 3D prints, smart caravan"></a></p>
