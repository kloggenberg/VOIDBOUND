# VOIDBOUND combat art direction

The concept sheet below is the official visual reference for Sector 03
weapons, enemy silhouettes and combat effects. Use the playable bay for
perspective, lighting, scale and the scavenger's appearance. See
[gameplay design](GAMEPLAY.md) for mechanics and [project scope](PROJECT_SCOPE.md)
for the environment palette.

![Sector 03 combat concept showing the Cleaver sweep, Rivet Gun shot, future weapons, Skitterer, Bruiser Bot and Turret Node](docs/references/combat-concept.jpeg)

Kyle supplied this Gemini-generated concept sheet. Its poses show key
moments in an attack. Production sprites will need separate frames with
consistent scale, transparent backgrounds and stable foot positions.

## The scavenger

Keep the orange helmet, cyan visor, red scarf and backpack from the
[existing character artwork](SHOWCASE_ART.md). Fit the weapons to that
silhouette. Check that the visor and weapon tip remain distinct when the
scavenger aims across their body.

Show weapon aim in eight directions while the legs follow actual travel.
Use the reticle to show precise aim between poses. The current full-body
sprites may need separate upper-body and leg layers for strafing.

## Weapons

| Weapon | Recognisable shape | Action to animate |
| --- | --- | --- |
| Coolant Cleaver | Broad, chipped steel blade with a cyan cutting edge and wrapped grip | Draw back, sweep a short cyan arc through the attack area, then recover. Add a white spark on contact. |
| Rivet Gun | Boxy orange housing, short barrel and cyan charge window | Kick the barrel back as an amber bolt leaves the muzzle. Let the flash fade quickly so the bolt stays visible. |
| Hydraulic Ram | Oversized piston head with black and yellow hazard stripes | Show the piston compress before impact and vent on recovery. |
| Slag Scattergun | Worn stock, heavy barrel and hot red muzzle | Use a widening burst to distinguish it from the single rivet. |

Start with the Cleaver and Rivet Gun. The Ram and Scattergun are future
salvage concepts. Keep their designs available for later weapon experiments.

## Enemy silhouettes and attack warnings

Give each threat a distinct outline and a visible warning before damage.
Use movement and shape alongside colour so players can identify the attack
even when the floor is brightly lit.

| Threat | Read at rest | Warning, attack and recovery |
| --- | --- | --- |
| Skitterer | Low, segmented shell, thin legs and green eyes | Crouch, lunge along the floor, then spread the legs to brake. Keep groups readable as separate bodies. |
| Bruiser Bot | Broad orange armour, heavy forearms and a narrow red sensor | Raise one arm, hold the pose, slam down and pause with the fist planted. |
| Turret Node | Stationary tripod with a bright magenta lens | Track the target, brighten the lens, fire a distinct projectile and dim during recovery. |

Prepare idle, movement where applicable, attack, hit and destruction poses.
On defeat, distinguish shell fragments from machine scrap. These archetypes
guide future artwork. The first combat playtest can use training targets.

## Combat colours and feedback

| Cue | Use |
| --- | --- |
| Cyan | Reticle, blade edge, charge indicators and short dash afterimages |
| Orange and amber | Industrial housings, muzzle flashes and friendly rivet bolts |
| Toxic green | Biological threats and hazard markings |
| Magenta | Hostile ranged charge and projectile trails |
| White | Brief target flash and contact sparks on confirmed hits |
| Red or coral | Damage, critical warnings and hostile sensors |

Keep the reticle open at the centre so it never covers the target.
Let a dash trail fade behind the scavenger. Reserve impact pauses and
subtle camera shake for solid hits. A missed swing still shows the blade
arc but produces no contact flash.

## Review in Sector 03

- Check the weapon outline against pale concrete, teal foliage and dark shafts.
- Strafe in both directions while aiming at a fixed target. Watch for foot
  sliding or a weapon jumping between hands.
- Check that a player can distinguish a rivet from an incoming turret shot
  when their paths cross.
- Review at 1280 x 720 and in fullscreen. Keep the reticle, attack warnings
  and player silhouette visible during overlapping effects.
