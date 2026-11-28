Link back to [README.md](README.md).

(I hate when projects don't do this)

---

## Environment Variables
Variables set to non-empty strings ("\<value\>") or that are pre-populated are required

Variables set to empty strings ("") are optional

### OpenData511 variables
#### OPEN_DATA_511_API_KEY_\<NUM\>
```
OPEN_DATA_511_API_KEY_0="<api-key>"
OPEN_DATA_511_API_KEY_1=""
```
Get an API key here - https://511.org/open-data/token

OpenData511 is not responding to requests for rate limit increases, meaning if you want to refresh more than once per minute you must use additional API keys. Please use this responsibly and do not abuse their API.

Only `OPEN_DATA_511_API_KEY_0` is required. Any number of additional keys can be provided as `OPEN_DATA_511_API_KEY_1`, `OPEN_DATA_511_API_KEY_2`, and so on, with each key adding another 60 requests per hour to the program's effective rate limit. Keys must be numbered consecutively starting from 0. Ingestion stops at the first missing (or empty) key, so any keys after a gap are ignored.

#### OPEN_DATA_511_AGENCY_ID
```
OPEN_DATA_511_AGENCY_ID="<agency-id>"
```
Agency ID of the transit agency you wish to monitor the stops of

Your transit agency's agency ID can be found by visiting the following url: `https://api.511.org/transit/operators?api_key=<your-api-key>`

#### OPEN_DATA_511_STOPCODES
```
OPEN_DATA_511_STOPCODES="<stopcode-0>,<stopcode-1>"
```
Comma-delimited list of stopcodes to monitor. These are the unique ids assigned to transit stops by a transit agency and should be accessible via your transit agencies website. Alternatively, visit the following URL and search for `StopPointRef` in the returned XML document: `https://api.511.org/transit/StopMonitoring?api_key=<your-api-key>&agency=<your-agency-id>`

Arrivals come from the OpenData511 trip updates API, which predicts every upcoming stop of every trip the agency is running, often an hour or two ahead. Stopcodes are matched to its stop ids and lines to its route ids, which are the same as the stopcodes and line references for Muni (agency `SF`).

### LED Matrix variables
These are all values inherent to `rpi-rgb-led-matrix`. See the linked documentation for how they should be configured.

[Panel configuration](https://github.com/hzeller/rpi-rgb-led-matrix?tab=readme-ov-file#types-of-displays)
```
LED_MATRIX_ROWS="<integer>"
LED_MATRIX_COLS="<integer>"
LED_MATRIX_CHAIN_LENGTH="<integer>"
LED_MATRIX_PARALLEL="<integer>"
```

[GPIO speed](https://github.com/hzeller/rpi-rgb-led-matrix?tab=readme-ov-file#gpio-speed)
```
LED_MATRIX_GPIO_SLOWDOWN="2"
```
How much to slow the GPIO writes so the panel can keep up. Too low and pixels glitch or ghost. Too high and the refresh rate drops, and a low or uneven refresh rate is what reads as flicker. Measured on a Raspberry Pi 3 Model A+ with the Adafruit bonnet: a slowdown of 10 refreshed anywhere from 107 to 161 Hz, while 2 swung between about 163 and 208 Hz. The library accepts 0 to 10 and defaults to 1, or 2 on a Pi 4. Start at 2 on a Pi 3 or 4 on a Pi 4, and raise it only if pixels glitch.

[Hardware mappings](https://github.com/hzeller/rpi-rgb-led-matrix/blob/master/wiring.md#alternative-hardware-mappings)
```
LED_MATRIX_HARDWARE_MAPPING="<hardware-mapping>"
```
This will be `adafruit-hat` if you use the Adafruit RGB Matrix Bonnet linked in the BOM

[Brightness](https://github.com/hzeller/rpi-rgb-led-matrix?tab=readme-ov-file#misc-options)
```
LED_MATRIX_MAX_BRIGHTNESS="<integer>"
```

[Refresh rate and color depth](https://github.com/hzeller/rpi-rgb-led-matrix?tab=readme-ov-file#misc-options)
```
LED_MATRIX_PWM_BITS=""
LED_MATRIX_LIMIT_REFRESH_RATE_HZ=""
LED_MATRIX_PWM_LSB_NANOSECONDS=""
```
All optional. `LED_MATRIX_LIMIT_REFRESH_RATE_HZ` caps the refresh rate. Without a cap the rate swings with whatever else the Pi is doing, and those swings read as flicker. A cap a little under the lowest rate the panel holds while the Pi is busy keeps it steady: on the Pi 3 Model A+ above, a slowdown of 2 with a 160 Hz cap held 156 to 160 Hz. Defaults to 0, no cap.

`LED_MATRIX_PWM_BITS` sets the color depth per channel, 1 to 11. Fewer bits refresh faster, but dim colors band or vanish, which matters for a display that dims at night. Defaults to 11, the library's default.

`LED_MATRIX_PWM_LSB_NANOSECONDS` sets how long the lowest color bit stays lit, in nanoseconds. Each higher bit stays lit twice as long as the one below it. Lower values refresh faster, which helps when the CPU runs slow. On the Pi 3 Model A+ above, with its CPU held at 600 MHz as described below, the default of 130 topped out near 130 Hz, while 80 with a 160 Hz cap averaged 160 Hz. The cost can be a dimmer panel at the same brightness, and on some panels ghosting. Defaults to 130, the library's default. The library allows 50 to 3000.

Brightness that jumps, rather than flickers, can mean the Pi is throttling. Check `vcgencmd get_throttled`: `0x50005` means under-voltage and throttling right now, and the Pi can also throttle when it runs hot. With the `adafruit-hat` mapping the library times the LED pulses in software, with busy loops tuned for full CPU speed, so when the firmware lowers the CPU clock the pulses stretch and the panel brightens. The fix is power: a stronger supply, or a separate one for the Pi. Soldering the bonnet's GPIO4 to GPIO18 jumper and using `adafruit-hat-pwm` also helps, since the pulses are then timed in hardware. As a temporary workaround, tested only on the Pi 3 Model A+ above: pinning its CPU at 600 MHz at runtime, by writing 600000 to `/sys/devices/system/cpu/cpu0/cpufreq/scaling_max_freq`, left throttling nothing to lower, and the under-voltage warnings stopped during testing. The slower CPU costs refresh rate. With a slowdown of 1 the panel tops out near 130 Hz, and now and then one frame takes up to about 90 ms, which shows as a blink on a still screen. A slowdown of 1, `LED_MATRIX_PWM_LSB_NANOSECONDS` of 80 and a 160 Hz cap brought it back to an average of 160 Hz, with no frame over about 27 ms in a minute of testing. The runtime pin resets at reboot. The boot setting `arm_freq=600` in `/boot/firmware/config.txt` (`/boot/config.txt` on Raspberry Pi OS before Bookworm) should make it permanent, but it has not been tested here, and other Pi models throttle to different clocks.

### Refresh interval variables
#### REFRESH_API_INTERVAL_SECONDS
```
REFRESH_API_INTERVAL_SECONDS="62"
```
How often new data is fetched from the OpenData511 API. Recommended default of 62 to be just above default rate limit of 60 requests per hour.

All stopcodes are checked every `REFRESH_API_INTERVAL_SECONDS` with a single trip updates request, so the minimum `REFRESH_API_INTERVAL_SECONDS` can be calculated to be:
```
60 / number of API keys provided
```

With `ENABLE_EN_ROUTE_INDICATOR` on, every other refresh also makes a vehicle positions request, so the minimum becomes:
```
90 / number of API keys provided
```

It is recommended to set `REFRESH_API_INTERVAL_SECONDS` slightly higher than the calculated value to avoid running into the rate-limit.

The trip updates response covers every trip of the agency and is not compressed: for Muni it is about 850 KB per request, roughly 1.2 GB per day at a 62 second refresh interval.

#### REFRESH_DISPLAY_INTERVAL_SECONDS
```
REFRESH_DISPLAY_INTERVAL_SECONDS="5"
```
How often arrival time calculations are performed based on data fetched from the API and written to the display. Recommended default of 5.

It is necessary for this to be separate from `REFRESH_API_INTERVAL_SECONDS` to allow minutes until arrival time to be re-calculated and updated independent of API requests.


### Line configuration
```
LINE_REFERENCES=""
LINE_STOPCODES=""
LINE_DISAMBIGUATION_SYMBOLS=""
LINE_ANIMATION_DIRECTIONS=""
LINE_COLORS=""
LINE_REFERENCE_ORDER="LINE_REFERENCE"
```
When multiple transit lines share the same reference but travel in different directions (or serve different stops), you can use the disambiguation variables to assign unique symbols next to line references on your display.

Lines configured here are also always shown on the display, even when they have no upcoming arrivals. In that case only the line reference and its symbol are displayed. Lines not configured here only appear when they have upcoming arrivals.

#### LINE_REFERENCES
Comma-separated list of line references that need disambiguation.

There should be an entry for each line + stopcode combination needing disambiguation.

Example: Line 1 and line 2 both serve stops A and B, but in different directions:
```
LINE_REFERENCES="1,2,1,2"
```

#### LINE_STOPCODES
Comma-separated list of stopcodes corresponding to each entry in LINE_REFERENCES.

Each entry matches up to a corresponding entry at the same position in LINE_REFERENCES.

Example: The first two entries in `LINE_REFERENCES` are for stop A and the next two for stop B:
```
LINE_STOPCODES="A,A,B,B"
```

#### LINE_DISAMBIGUATION_SYMBOLS
Comma-separated list of symbols (like N, S, E, W) to display for each line/stop combination.

Each symbol matches the same position as in the other two variables.

Example: Line 1 at stop A is northbound, line 2 at stop A is westbound, line 1 at stop B is southbound, and line 2 at stop B is eastbound:
```
LINE_DISAMBIGUATION_SYMBOLS="N,W,S,E"
```
NOTE: these can be whatever you want, including arrows or even multiple characters, just ensure there is room on your display

**Putting It All Together:**

Each position in the three lists corresponds to a unique (line, stop) pair and its symbol:

| LINE_REFERENCES | LINE_STOPCODES | LINE_DISAMBIGUATION_SYMBOLS |
|:---:|:---:|:---:|
| 1 | A | N |
| 2 | A | W |
| 1 | B | S |
| 2 | B | E |

Make sure all three variables have the same number of entries, and that the entries correspond to the correct reference, stopcode, and symbol across all lists.

Previous example configuration:
```
LINE_REFERENCES="1,2,1,2"
LINE_STOPCODES="A,A,B,B"
LINE_DISAMBIGUATION_SYMBOLS="N,W,S,E"
```
Example output:
```
1N 10 20
2W 10 20
1S 10 20
2E 10 20
```

If only some lines require disambiguation those which don't can be omitted but spacing may be affected.

Example configuration where stopcode B services line 2 and 3:
```
LINE_REFERENCES="1,1"
LINE_STOPCODES="A,B"
LINE_DISAMBIGUATION_SYMBOLS="N,S"
```
Example output:
```
1N 10 20
2 10 20
1S 10 20
3 10 20
```

Spaces (" ") can be used as a blank to keep stops which don't have disambiguation in alignment with those that do.

Example configuration where stopcode B services line 2 and 3 with spacing:
```
LINE_REFERENCES="1,2,1,3"
LINE_STOPCODES="A,B,B,B"
LINE_DISAMBIGUATION_SYMBOLS="N, ,S, "
```
Example output:
```
1N 10 20
2  10 20
1S 10 20
3  10 20
```

#### LINE_ANIMATION_DIRECTIONS
```
LINE_ANIMATION_DIRECTIONS=""
```
Optional comma-separated list of departure animation directions with each entry corresponding to the same position in LINE_REFERENCES and LINE_STOPCODES. `R` drives the animation left to right and `L` drives it right to left, letting the animation match each line's real direction of travel. The first sprite in DEPARTURE_ANIMATION_SPRITES always leads the convoy in its direction of travel.

If set it must have the same number of entries as the other lists in this section. If left empty (or for lines not listed) the animation drives left to right. See ENABLE_DEPARTURE_ANIMATION for the animation itself. With ENABLE_EN_ROUTE_INDICATOR on, each line's en route markers point the same way as its animation.

Example configuration where line 1 at stop A and line 2 at stop B animate left to right, and line 1 at stop B and line 2 at stop A animate right to left:
```
LINE_REFERENCES="1,2,1,2"
LINE_STOPCODES="A,A,B,B"
LINE_ANIMATION_DIRECTIONS="R,L,L,R"
```

#### LINE_COLORS
```
LINE_COLORS=""
```
Optional comma-separated list of colors for each line's identifier (the line reference and disambiguation symbol at the left of its row), with each entry corresponding to the same position in LINE_REFERENCES and LINE_STOPCODES. Valid values are the color names listed under FONT_COLOR.

If set it must have the same number of entries as the other lists in this section. If left empty (or for lines not listed) identifiers are displayed in FONT_COLOR.

Example configuration giving each line and direction its own color:
```
LINE_REFERENCES="1,2,1,2"
LINE_STOPCODES="A,A,B,B"
LINE_COLORS="MUNI,MUNI_ALT,MUNI_AMBER,TEAL"
```

#### LINE_REFERENCE_ORDER
```
LINE_REFERENCE_ORDER="LINE_REFERENCE"
```
Parameter which should be used to determine in which order line references should be displayed, the following parameter options are valid:
```
LINE_REFERENCE ARRIVAL_TIME
```

### Display info configuration
#### FUTURE_STOP_VISITS_SHOWN
```
FUTURE_STOP_VISITS_SHOWN="2"
```
How many future stop visits should be shown per line on the display

#### ENABLE_EN_ROUTE_INDICATOR
```
ENABLE_EN_ROUTE_INDICATOR="<0|1>"
```
Marks each displayed arrival time whose bus has left the first stop of its route, with a small arrowhead just left of the time in the time's color. The arrowhead points the way the line's departure animation drives, set by LINE_ANIMATION_DIRECTIONS (right by default). A time without the marker belongs to a bus that hasn't left yet, as far as 511's feeds show, and its time can keep growing if the bus leaves late. This matters most at stops a few minutes from the start of a route, where a time can count down while the bus hasn't moved. The marker sits in the space before the time, so no text moves to make room for it. Defaults to 0 (off).

Where each bus is comes from 511's vehicle positions feed, fetched every other API refresh, so turning this on adds half as many requests again. Keep `3600 / REFRESH_API_INTERVAL_SECONDS * 1.5 / <number of API keys>` under 511's limit of 60 requests per key per hour. For example, 4 keys at 30 seconds make 45. A marker can appear up to about two refreshes after the bus really leaves. For a trip with no vehicle in that feed, or when the vehicle positions requests have been failing for a few refreshes, the marker falls back to the trip updates feed, which is less reliable at the start of a route. That fallback shows a bus still waiting at the start of its route as gone, so a bus without a vehicle position is not marked while 511 expects it to leave the start of its route more than 2 minutes from now, or, just after the start, while the next stop it lists is more than 10 minutes away. A bus with a vehicle position is marked by where the vehicle is.

#### ENABLE_DEPARTURE_ANIMATION
```
ENABLE_DEPARTURE_ANIMATION="<0|1>"
```
Enables an animation played when a line's displayed arrival time reaches 0: the row fades out, then a convoy of vehicles (see DEPARTURE_ANIMATION_SPRITES) drives through it towing the row's remaining arrival times into place behind it. Defaults to 1 (enabled).

#### DEPARTURE_ANIMATION_SPRITES
```
DEPARTURE_ANIMATION_SPRITES=""
```
Optional comma-separated list of the sprites making up the departure animation's convoy, listed from the leading sprite back. The same convoy drives across the loading screen while the first stop data is fetched. Sprites can be repeated. Defaults to `BUS,STREETCAR,SUBWAY_CAR`. With ENABLE_HOLIDAY_CONVOYS on, this is the convoy on days without a holiday theme.

Valid sprite names:
```
BUS STREETCAR SUBWAY_CAR GHOST_BUS PUMPKIN_COACH HEARSE BAT CHICKEN_JOCKEY PIG COW CREEPER TURKEY MAYFLOWER PUMPKIN_PIE AUTUMN_LEAF
WATER_DROP ROCKY_ANGRY TUMBLEWEED CACTUS ROCKY_HAPPY WATER_DROP_HAPPY
RUDOLPH REINDEER SLEIGH GIFT FIREWORK GOLD_ROCKET CORK PARTY_BUS SNOWFLAKE SNOWBOARDER SNOWMAN DOVE DOVE_UP DOVE_DOWN
LANTERN DRAGON CUPID_ARROW LOVE_TRAIN ROSE HEART SHAMROCK LEPRECHAUN GOLD_COIN GOLD_COIN_EDGE
UPSIDE_DOWN_BUS UPSIDE_DOWN_STREETCAR UPSIDE_DOWN_SUBWAY_CAR BUNNY EGG CHICK PRIDE_FLAG RAINBOW_BUS RAINBOW_STREETCAR
FIREWORK_USA ROCKET EAGLE DUMP_TRUCK CEMENT_MIXER EXCAVATOR BLUE_ANGEL NAVY_SHIP
```
Names are case sensitive. Spaces around them are ignored. An unknown name stops the display at startup with an error listing the valid names.

With the animation listener on, a publisher can swap this convoy for another while the display runs, see [Swapping the departure convoy](#swapping-the-departure-convoy).

`GHOST_BUS`, `PUMPKIN_COACH`, `HEARSE`, and `BAT` are Halloween themed. The bat flies above the road line rather than driving along it.

`CHICKEN_JOCKEY`, `PIG`, `COW`, and `CREEPER` are Minecraft themed. The creeper faces you, since its face is what makes it a creeper.

`TURKEY`, `MAYFLOWER`, `PUMPKIN_PIE`, and `AUTUMN_LEAF` are Thanksgiving themed. The turkey and the Mayflower fill the row, the pie slice is shorter and slides along the road with its point leading, and the leaf blows along above the road like the bat. Like the other animals and vehicles they face their direction of travel, so on a right-to-left line they are mirrored.

The sprites from `RUDOLPH` on are the holiday convoys' sprites, listed with their themes under [ENABLE_HOLIDAY_CONVOYS](#enable_holiday_convoys). `UPSIDE_DOWN_BUS`, `UPSIDE_DOWN_STREETCAR`, and `UPSIDE_DOWN_SUBWAY_CAR` are the normal convoy upside down, for April Fools' Day. `DOVE_UP` and `DOVE_DOWN` are one dove starting its flap at opposite ends, so doves side by side beat out of step, and `GOLD_COIN` and `GOLD_COIN_EDGE` spin out of step the same way.

Some sprites are animated, alternating two frames four times a second as they drive: wings flap on `BAT`, `DOVE`, `DOVE_UP`, `DOVE_DOWN`, and `EAGLE`, legs step on `RUDOLPH`, `REINDEER`, `DRAGON`, and `LEPRECHAUN`, `BUNNY` hops, `FIREWORK` and `FIREWORK_USA` twinkle, `GOLD_ROCKET` and `ROCKET` flicker, `CORK`'s foam streams, `PARTY_BUS`'s lights blink, `HEART` beats, `GOLD_COIN` and `GOLD_COIN_EDGE` spin, and `CEMENT_MIXER`'s drum turns.

`WATER_DROP`, `ROCKY_ANGRY`, `TUMBLEWEED`, and `CACTUS` are for when Rocky, the house's black robot vacuum, runs out of water: the last drop flees ahead of an angry Rocky, with the desert he leaves behind. `ROCKY_HAPPY` and `WATER_DROP_HAPPY` are him refilled. Black is an unlit LED, so Rocky is dark gray under a lighter rim. The drops hop one pixel above the road.

Every pass of the animation takes the same amount of time, so longer convoys drive faster.

Example Halloween convoy with a bat flying out in front of a hearse towing the rest:
```
DEPARTURE_ANIMATION_SPRITES="BAT,HEARSE,PUMPKIN_COACH,GHOST_BUS"
```

Example Minecraft convoy, a chicken jockey leading a pig, a cow, and a creeper:
```
DEPARTURE_ANIMATION_SPRITES="CHICKEN_JOCKEY,PIG,COW,CREEPER"
```

Example Thanksgiving convoy, a leaf blowing ahead of a turkey fleeing the Mayflower, with a slice of pie bringing up the rear:
```
DEPARTURE_ANIMATION_SPRITES="AUTUMN_LEAF,TURKEY,MAYFLOWER,PUMPKIN_PIE"
```

#### ENABLE_HOLIDAY_CONVOYS
```
ENABLE_HOLIDAY_CONVOYS="<0|1>"
```
Swaps in a themed convoy for each holiday and season below, by the date in the display's system timezone (check it with `timedatectl`), and the DEPARTURE_ANIMATION_SPRITES convoy on every other day. Where two themes overlap the shorter one wins, so MLK weekend wins over the rest of January and Fleet Week over the rest of October. A convoy swapped in over MQTT, see [Swapping the departure convoy](#swapping-the-departure-convoy), wins over all of them. Defaults to 0 (off).

| Theme | Runs | Convoy, leading sprite first |
|---|---|---|
| New Year's | Dec 31 through New Year's Day's weekend | `FIREWORK,GOLD_ROCKET,CORK,PARTY_BUS` |
| Snowboarding | The rest of January | `SNOWFLAKE,SNOWBOARDER,SNOWBOARDER,SNOWMAN` |
| MLK weekend | Saturday to Monday of Martin Luther King Jr. Day | `DOVE,DOVE_DOWN,DOVE_UP,DOVE_DOWN` |
| Lunar New Year | The weekend of, through 2040 | `LANTERN,DRAGON,LANTERN` |
| Valentine's Day | The weekend of | `CUPID_ARROW,LOVE_TRAIN,ROSE,HEART` |
| St. Patrick's Day | The weekend of | `SHAMROCK,LEPRECHAUN,GOLD_COIN,GOLD_COIN_EDGE` |
| April Fools' Day | April 1 | `UPSIDE_DOWN_BUS,UPSIDE_DOWN_STREETCAR,UPSIDE_DOWN_SUBWAY_CAR` |
| Easter | Good Friday to Easter Sunday | `BUNNY,EGG,CHICK,EGG` |
| Pride | All of June | `PRIDE_FLAG,RAINBOW_BUS,RAINBOW_STREETCAR` |
| Independence Day | The weekend of, through the Monday off when the Fourth is a Sunday, and from July 1 at the earliest so Pride keeps June | `FIREWORK_USA,ROCKET,EAGLE,ROCKET` |
| Labor Day | Saturday to Labor Day | `DUMP_TRUCK,CEMENT_MIXER,EXCAVATOR` |
| Fleet Week | Saturday to Monday of Indigenous Peoples' Day, San Francisco's air show weekend | `BLUE_ANGEL,BLUE_ANGEL,BLUE_ANGEL,NAVY_SHIP` |
| Halloween | All of October | `BAT,HEARSE,PUMPKIN_COACH,GHOST_BUS` |
| Thanksgiving | All of November | `AUTUMN_LEAF,TURKEY,MAYFLOWER,PUMPKIN_PIE` |
| Christmas | December 1 to 30 | `RUDOLPH,REINDEER,SLEIGH,GIFT` |

The weekend of a holiday on a fixed date is the Friday to Sunday it falls in, the Saturday to Monday when it falls on a Monday, and from the Saturday before through the day itself when it falls Tuesday to Thursday.

#### Departure pulse configuration (optional)
```
PULSE_WINDOW_SECONDS=""
PULSE_FREQUENCY_HZ=""
PULSE_MIN_BRIGHTNESS_PERCENT=""
PULSE_FRAMES_PER_SECOND=""
```
During the last `PULSE_WINDOW_SECONDS` (default 5) before a departure animation plays, the row's leading arrival time gently pulses. `PULSE_FREQUENCY_HZ` (default 1.0) is how many times per second it pulses, `PULSE_MIN_BRIGHTNESS_PERCENT` (default 0.4) is the fraction of full brightness it dips to (must be above 0 so the lettering never goes fully blank, at most 1), and `PULSE_FRAMES_PER_SECOND` (default 30) is how smoothly it animates. The pulse only plays when ENABLE_DEPARTURE_ANIMATION is enabled.

#### Arrival urgency thresholds (optional)
```
ARRIVAL_RUN_MINUTES=""
ARRIVAL_LEAVE_NOW_MINUTES=""
ARRIVAL_RUN_COLOR=""
ARRIVAL_LEAVE_NOW_COLOR=""
```
A row's leading arrival time changes color as it becomes urgent: `ARRIVAL_RUN_COLOR` (default MUNI) when `ARRIVAL_RUN_MINUTES` (default 1) or fewer displayed minutes remain, and `ARRIVAL_LEAVE_NOW_COLOR` (default MUNI_MID) when `ARRIVAL_LEAVE_NOW_MINUTES` (default 3) or fewer remain. Valid color values are the color names listed under FONT_COLOR.

### Font configuration
#### FONT
```
FONT="5x7.bdf"
```
Font of the display, see `fonts/` directory

Event animation banners (see the animation listener section) always use `5x7.bdf`, whatever this is set to, so their timing holds.

#### FONT_COLOR
```
COLOR="<color-string>"
```
Color of font on the display, the following color options are valid:
```
BLACK WHITE RED GREEN BLUE YELLOW CYAN MAGENTA GRAY ORANGE PURPLE BROWN PINK LIME NAVY TEAL OLIVE MAROON SILVER GOLD CREAM MUNI MUNI_LESS MUNI_ALT MUNI_ALT_LESS MUNI_MID MUNI_FAINT MUNI_AMBER MUNI_AMBER_LESS
```
NOTE: These are just default RGB color values I ripped from the internet. Some of them are pretty off on LED matrix displays. Feel free to modify any of them by going into `modules/display_utils.py` and tweaking the RGB values by hand, or adding your own color entries.

FONT_COLOR sets the baseline color of arrival times and the default color of line identifiers (see LINE_COLORS to color identifiers per line). A row's leading arrival time changes color as it becomes urgent (see the arrival urgency threshold variables), and far-off `:(` times are shown in MUNI_FAINT.

#### FONT_X_ALIGNMENT
```
FONT_X_ALIGNMENT="CENTER"
```
Alignment of text in the X (left/right) direction, the following alignment options are valid:
```
CENTER LEFT
```

#### COLOR_LUMINANCE_CAP
```
COLOR_LUMINANCE_CAP=""
```
Optional perceived brightness cap (1-255) applied to every color the display uses: text, the departure animation vehicles, and the status LED. Colors like white and yellow drive multiple sub-LEDs at once and appear much brighter than colors like red or blue at the same values. Any color whose perceived brightness (0.299R + 0.587G + 0.114B) exceeds the cap is uniformly dimmed down to it, which preserves the color's hue. Colors already at or below the cap are left unchanged, so deliberately dim colors stay dim.

Some perceived brightness reference points: full red is 76, full green is 150, full blue is 29, full white is 255, MUNI is 155, and MUNI_LESS is 62. A good starting point is a value near the perceived brightness of your FONT_COLOR so no decoration outshines the arrival text. Leave empty to disable.

### Time-based Brightness configuration
These environment variables are intended to be used to increase/decrease the brightness throughout the day as the sun rises and sets in your area. GPS coordinates are only ever sent to the [SunriseSunset API](https://sunrise-sunset.org/).

During times in which full daylight is expected the display will have a brightness of `LED_MATRIX_MAX_BRIGHTNESS`. During times in which no daylight is expected the display will have a brightness of `LED_MATRIX_MIN_BRIGHTNESS`. The display's brightness will transition between these two values as the sun rises and sets.

#### ENABLE_SUN_BASED_BRIGHTNESS
```
ENABLE_SUN_BASED_BRIGHTNESS="<0|1>"
```
Enables functionality to change brightness based on when the sun rises and sets. Requires all environment variables in this section to be configured.

#### SUN_BASED_BRIGHTNESS_LAT
```
SUN_BASED_BRIGHTNESS_LAT="<latitude>"
```
Latitude for which to do sun-based brightness calculations

#### SUN_BASED_BRIGHTNESS_LNG
```
SUN_BASED_BRIGHTNESS_LNG="<longitude>"
```
Longitude for which to do sun-based brightness calculations

#### SUN_BASED_BRIGHTNESS_TZ
```
SUN_BASED_BRIGHTNESS_TZ="<iana-tz-string>
```
Timezone for which to do sun-based brightness calculations.

You can find your IANA timezone string in the TZ Identifier column of this [Wikipedia page](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones).

Unfortunately the SunriseSunset API made a weird decision to have a timezone value that affects what "today" is in the API response. So in order to get the sun-related information for the current day in your timezone they have to be provided the timezone you live in as well. Otherwise if I provide a timezone of "UTC" it will give me sun-related information for the provided coordinates for the current date in UTC time.

#### SUN_DAYLIGHT_OFFSET
```
SUN_DAYLIGHT_OFFSET="<int>"
```
Number of seconds after/before sunrise/sunset that full daylight starts/ends. This is used in combination with day length from the SunriseSunset API to adjust how quickly the display increases/decreases brightness. In most parts of the world this can be set to 0. If your display brightness is changing too quickly then increase this value, and if it is changing too slowly decrease it.

#### LED_MATRIX_MIN_BRIGHTNESS
```
LED_MATRIX_MIN_BRIGHTNESS="<int>"
```
Minimum brightness for time-based brightness configuration. This will be the brightness value the display trends towards as it gets darker. Once it is estimated to be fully dark based on the provided GPS coordinates this will be the brightness value used by the display. Defaults to `LED_MATRIX_MAX_BRIGHTNESS` if not set.

### Animation listener variables
These let other programs play short animations on the display by publishing to an MQTT broker, for example Home Assistant's `mqtt.publish` service, `mosquitto_pub`, or a bridge that turns Minecraft events into animations. The display only connects out to the broker, it never opens a port of its own. All of these are optional while the listener is disabled.

#### ENABLE_ANIMATION_LISTENER
```
ENABLE_ANIMATION_LISTENER="<0|1>"
```
Enables the listener. Defaults to 0 (disabled), and a display with it disabled behaves exactly as it does without the feature. When it is 1, `ANIMATION_MQTT_HOST`, `ANIMATION_MQTT_USERNAME`, and `ANIMATION_MQTT_PASSWORD` are required, and `paho-mqtt` must be available: the prebuilt binary bundles it, and when running from source the setup script installs it.

#### ANIMATION_MQTT_HOST, ANIMATION_MQTT_PORT, ANIMATION_MQTT_USERNAME, ANIMATION_MQTT_PASSWORD
```
ANIMATION_MQTT_HOST="<broker-host>"
ANIMATION_MQTT_PORT=""
ANIMATION_MQTT_USERNAME="<broker-username>"
ANIMATION_MQTT_PASSWORD="<broker-password>"
```
The broker to listen on and the login to use. `ANIMATION_MQTT_PORT` defaults to 1883. A broker that is down when the display starts never stops the transit view: the display keeps reconnecting in the background.

#### Publishing an animation
Publish to `transit-display/animations/play` with QoS 0 and without retain, as UTF-8 JSON of at most 4 KiB:
```
{"v": 1, "animation": "convoy", "params": {"sprites": ["CHICKEN_JOCKEY", "PIG", "COW", "CREEPER"], "direction": "R"}}
```
| Animation | Params | Duration |
|:---|:---|:---|
| `convoy` | `sprites`: 1 to 6 of the valid sprite names listed under DEPARTURE_ANIMATION_SPRITES, leading sprite first. `direction`: `"R"` (default) or `"L"` | 3 s |
| `flash` | `colors`: 1 to 20 `[r, g, b]` triples of integers 0 to 255. `step_ms`: 500 to 2000, default 700. `repeats`: 1 to 4, default 1 | colors × step_ms × repeats |
| `banner` | `text`: 1 to 103 printable ASCII characters. `color`: `[r, g, b]`, default white | (84 + 5 × characters) ÷ 60 s: it starts and finishes 10 px past the panel's edges |

Every animation takes over the whole panel, then the transit view comes back. A request longer than 10 seconds, or one that breaks any of the rules above, is dropped and logged rather than cut short, with rejections logged at most once a minute.

Animations wait their turn: at most 3 wait at once (a fourth drops the oldest), an identical request already waiting is ignored, and a request that hasn't started within 15 seconds is dropped. One never starts if it would still be playing when the next displayed arrival begins its departure pulse, so departures keep their animation, except when a data refresh moves an arrival earlier while an animation plays. It waits until after the departure instead, or expires.

`flash` fills the whole panel, so its colors are dimmed until their brightest channel is at most 60 to protect the power supply the panel shares with the Pi. It changes color at most twice a second.

The display publishes `online` to `transit-display/status` (retained) when it connects, and the broker publishes `offline` there when the display goes away.

#### Swapping the departure convoy
Publish to `transit-display/departure-convoy` with retain, as UTF-8 JSON of at most 4 KiB, to change which sprites the departure animations and the loading screen drive:
```
{"v": 1, "sprites": ["WATER_DROP", "ROCKY_ANGRY", "TUMBLEWEED", "CACTUS"]}
```
`sprites` is 1 to 6 of the valid sprite names listed under DEPARTURE_ANIMATION_SPRITES, leading sprite first. The swap wins over the day's holiday convoy, see ENABLE_HOLIDAY_CONVOYS, and lasts until an empty retained message on the same topic clears it, which puts back the holiday convoy or, on a day without one, the convoy DEPARTURE_ANIMATION_SPRITES configures. Retained matters: the broker keeps the last swap and sends it every time the display connects, so a restart or a reboot keeps it. Each connection clears the swap before that message arrives, so a clear published while the display was offline still takes effect when it reconnects. A request that breaks these rules is dropped and logged at most once a minute, and the current convoy stays.

Only the sprites change. A departure still fades and tows its own row, and nothing else on the panel is drawn over. From Home Assistant, for example:
```
action: mqtt.publish
data:
  topic: transit-display/departure-convoy
  payload: '{"v": 1, "sprites": ["WATER_DROP", "ROCKY_ANGRY", "TUMBLEWEED", "CACTUS"]}'
  qos: 1
  retain: true
```
and the same with `payload: ""` to clear it.

### Development
#### LOG_LEVEL
```
LOG_LEVEL=<fatal|error|warning|info|debug>
```
Sets the log level of the program. If you're using this I assume you know what you're doing so not going to get into it.

---

Link back to [README.md](README.md).

(Seriously, just give me a document tree to crawl dammit)
