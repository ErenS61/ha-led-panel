# LED Panel — Home Assistant Integration

Intégration HACS pour les panneaux LED iPixel Color 32×32 (BK Light Action).

## Fonctionnalités

- 💬 **Texte défilant** — polices, couleurs, animations
- 🕐 **Horloge numérique** — 6 styles natifs
- 🕑 **Horloge analogique** — ronde ou carrée pixel-art, mise à jour chaque seconde
- 🌤 **Météo pixel-art** — icônes dessinées en PIL, données Open-Meteo (sans clé API)
- 🔥 **Animations** — Feu, Matrix, Neige, Aurore boréale, Vagues, Arc-en-ciel, Plasma
- 🔆 **Contrôle luminosité**
- ⚡ **Alimentation** marche/arrêt

## Installation via HACS

1. Ouvrir HACS dans Home Assistant
2. **Trois points** → **Dépôts personnalisés**
3. Ajouter l'URL : `https://github.com/YOURUSER/ha-led-panel`
4. Catégorie : **Intégration**
5. Cliquer **Ajouter** puis chercher **LED Panel** et installer
6. Redémarrer Home Assistant
7. **Paramètres → Appareils et services → Ajouter une intégration → LED Panel**

## Installation manuelle

1. Copier `custom_components/led_panel/` dans votre dossier `config/custom_components/`
2. Redémarrer Home Assistant
3. Ajouter l'intégration via **Paramètres → Appareils et services**

## Prérequis

- Home Assistant 2024.1+
- HACS
- Dongle Bluetooth USB (ou HA Green avec dongle)
- Panneau BK Light iPixel Color 32×32

## Entités créées

| Entité | Type | Description |
|--------|------|-------------|
| `switch.led_panel_alimentation` | Switch | Marche/arrêt |
| `number.led_panel_luminosite` | Number | Luminosité (1-100) |
| `number.led_panel_vitesse_texte` | Number | Vitesse défilement |
| `number.led_panel_fps_animation` | Number | FPS animations |
| `select.led_panel_mode` | Select | Mode d'affichage |
| `select.led_panel_animation` | Select | Animation choisie |
| `select.led_panel_style_horloge` | Select | Style horloge (0-5) |
| `select.led_panel_police` | Select | Police de caractères |
| `text.led_panel_texte` | Text | Texte à afficher |
| `button.led_panel_effacer` | Button | Effacer l'écran |
| `button.led_panel_envoyer_texte` | Button | Envoyer le texte |
| `button.led_panel_lancer_animation` | Button | Lancer l'animation |
| `button.led_panel_stopper_animation` | Button | Stopper l'animation |
| `button.led_panel_afficher_meteo` | Button | Afficher météo |
| `button.led_panel_horloge_analogique` | Button | Horloge analogique ronde |
| `button.led_panel_horloge_analogique_carree` | Button | Horloge analogique carrée |

## Services HA

```yaml
# Afficher du texte
service: led_panel.send_text
data:
  text: "Bonjour !"
  color: "ff8800"
  speed: 60
  animation: 1

# Lancer une animation
service: led_panel.start_animation
data:
  animation: fire   # fire, matrix, snow, aurora, waves, rainbow, plasma
  fps: 10

# Afficher la météo
service: led_panel.show_weather
data:
  lat: 48.5
  lon: 7.7
  days: 3
  duration: 5

# Effacer
service: led_panel.clear
```

## Exemples d'automatisations

```yaml
# Afficher la température quand elle change
automation:
  trigger:
    platform: state
    entity_id: sensor.temperature_salon
  action:
    service: led_panel.send_text
    data:
      text: "{{ states('sensor.temperature_salon') }}°C"
      color: "ff4400"

# Animation feu le soir
automation:
  trigger:
    platform: time
    at: "20:00:00"
  action:
    service: led_panel.start_animation
    data:
      animation: fire
      fps: 12

# Éteindre la nuit
automation:
  trigger:
    platform: time
    at: "23:00:00"
  action:
    service: led_panel.clear
```

## Licence

GPL-3.0
