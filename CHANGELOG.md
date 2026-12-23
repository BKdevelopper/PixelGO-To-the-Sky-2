# Changelog — PixelGO - To the Sky 2

## v3.3 — 2026-12-06

- Fancy Toasts : texture noir et violet « PixelGO » (`config/fancytoasts/textures/pixelgo.png` + `.json`), dessinée par `tools/pixelgo-toasts/texture.py` et activée dans `config/fancytoasts/toast.json` (`fancytoasts:config/textures/pixelgo.png`).
- Fancy Toasts : son `goal_complete.ogg` (`minecraft:pixelgo.goal_complete`, déclaré dans `kubejs/assets/minecraft/sounds.json`) pour les progrès Goal, les quêtes et les chapitres ; tâches, défis et livre terminé inchangés.

## v3.2 — 2026-11-14

- Configs générées par les mises à jour de mods (Pixelmon 9.4.3, ModernFix, FancyMenu, JourneyMap x Pixelmon, Radar, Waystones, Sophisticated Storage…).
- Mods ajoutés : Refined Storage - JEI Integration 1.0.0 ; pack de ressources LootrXcobblemon (installé, non activé par défaut).
- Boutique (`tools/pixelgo-shop/categories.mjs`) : catégories Outils et Armes retirées, plus d'armures (le marchand 16_armor devient « Armor Trims » : modèles d'ornement + porte-armure), élytres retirées du Transport ; Time Capsule à 100 000 à l'achat (`PRICE`) et plus revendable, comme l'annonce la page Welcome.
- Recette `kubejs:deepslate_from_cobblestone` : 2 cobblestone en ligne -> 1 deepslate (`10_minecraft.js`).
- `60_lucky_blocks.js` : message « … spawned nearby! » et logs en anglais (le message était en français).
- Quêtes Cobblestone Minion II à IV de *The beginning* supprimées en jeu ; `MINION_LINES` (content.mjs) arrête la ligne Cobblestone au palier I pour que `generate.mjs` ne les recrée pas.
- Chapitre Pokémon League : plus de spoil, les équipes des 12 Champions et du Rival ne sont plus listées (`CHAMPIONS` sans `team`, texte du Rival réécrit dans content.mjs) ; fr_fr.snbt patché à l'identique pour garder ses titres traduits.
- PixelGO - Minions 7.0.0 (tous les crafts dans la Minion Crafting Table du mod) : `kubejs/data/pixelgo_minions/recipe/` supprimé (19 outils + Compactor en double à l'établi vanilla, 4 recettes de types disparus) ; chapitre Minions : quête Minion Crafting Table (`MINION_TABLE`, dépendance posée à la main sur Your First Minion), textes des minions palier I, outils et objets enchantés mis à jour ; accueil du marchand Minion Tools corrigé ; commentaires de 00_removals / 15_farm_gate / 35_machines / 40_tags.
- Mods retirés : Iris Shaders 1.8.14-beta.1 (et `config/iris.properties`, `config/iris-excluded.json`). Cause de la chute de FPS des Ultra Wormholes (profil spark) : Pixelmon crée un nouveau `RenderType` à chaque frame pour dessiner le wormhole (`PixelmonRendering.getDebugLineStripRenderType`), et le rendu groupé d'Iris (`FullyBufferedMultiBufferSource`) garde un tampon par type et les parcourt tous à chaque `endBatch` : ~68 % du temps de rendu. Sodium reste.
- Chapitres « PixelGO Gates / Items / Minions » renommés « Gates / Items / Minions » (FR : Portes / Objets / Minions), dégradés conservés ; renvois aux chapitres dans content.mjs mis à jour, unités FR ajoutées à `tools/pixelgo-lang/fr/001.json`.
- Icônes « ? » corrigées (4 dans Expeditions, 2 dans Rival Kyusama) : `pixelmon:great_ball` & co n'existent pas, une ball = `pixelmon:poke_ball` + composant `pixelmon:poke_ball`. `BALL_ICON` dans content.mjs, et generate.mjs sait écrire une icône avec composants.
- Page Welcome remise à jour (content.mjs possède maintenant toutes ses cartes, LINE_FIX PokeDollars retiré) : touches (PokeNav P, AutoBattle Alt+V, Origin Alt+O, waypoint Alt+B, Farming Fortune Alt+K), origines Pixelmon et leurs arbres, XP vanilla dans le Trainer's Path, JEI seul, Portable Shop par catégories, minions (Minion Crafting Table, 160 / 1440), tamis (pas de minerai avant le maillage de fer, crushed deepslate), Radar 2.0 (Tera Raids, Zygarde), Gates (10 à 20 blocs, toutes les 5 min, la Ligue comme autre sommet), Time Capsule au shop Island, butin des Mystery Bags non revendable.
- Mystery Bags (`tools/pixelgo-loot/bags.mjs`, ajouts du 2026-12-06) : 38 objets en plus sur les 4 sacs - minions palier I (du Cobblestone / Wheat au Netherite / Mithril), outils de récolte, Compactor, Auto Smelter, Solar Panel, Super Compactor 3000, Personal Compactors, bonbons EXP S à XL, Rare Candy, PP Up / Max, Ability Capsule / Patch. Pas d'objets enchantés (ils doivent rester revendables). Tables FTB régénérées ; ces objets ne se revendent plus en boutique (Minion Gear, Minion Tools, Natures & Abilities).
- Lootr (`config/lootr-common.toml`) : `enable_break = true` (casser un coffre Lootr sans s'accroupir) et `should_drop_player_loot = true` (le contenu du joueur qui casse tombe au sol, généré s'il n'avait pas encore ouvert le coffre).
- Mystery Egg (`custom_item/random_egg.js`) : `pokegive … random egg legendarychance:1` au lieu de `legendary:false` - 1 % de chance d'un légendaire ou fabuleux (spec du mod PixelGO - Specs, appliquée après `random` ; `legendary:false` aurait retiré la chance). Texte de quête et infobulle mis à jour.
- Mods mis à jour : Balm 21.0.67 -> 21.0.68, Better Ball UI 2.0.1 -> 2.0.5, ColoFixes 2.4 -> 2.5, Controlling 19.0.5 -> 19.0.7, Cooking for Blockheads 21.1.24 -> 21.1.26, Curios API 9.5.1 -> 9.6.1, Cyclops Core 1.30.1 -> 1.30.2, Ender IO 8.2.13-beta -> 8.2.14-beta, Entity Culling 1.12.1 -> 1.12.2, Ex Compressum 21.1.15.0 -> 21.1.16.0, Fancy Toasts 1.5.1 -> 1.6.0, FancyMenu 3.10.0 -> 3.11.0, FTB Library 2101.1.39 -> 2101.1.40, FTB Quests 2101.1.38 -> 2101.1.39, Fusion 1.3.16 -> 1.3.17, GeckoLib 4.9.3 -> 4.9.6, JourneyMap 6.0.9 -> 6.0.10, JEI 19.70.0 -> 19.76.1, McJtyLib 9.0.22 -> 9.0.23, ModernFix 5.27.27 -> 5.28.0, Particle Rain 4.0.3 -> 4.0.4, Particular Reforged 1.6.1 -> 1.6.2, PixelGO - JourneyMap x Pixelmon 1.0.1 -> 2.0.0, PixelGO - Minions 6.0.0 -> 7.2.0, PixelGO - Pixelmongo 2.0.0 -> 3.0.0, PixelGO - Radar Pixelmon 1.0 -> 2.0, Pixelmon 9.4.2 -> 9.4.3, Reese's Sodium Options 2.2.4 -> 2.2.6, RFTools Base 6.0.11 -> 6.0.13, RFTools Builder 7.0.8 -> 7.0.11, RFTools Utility 7.0.13 -> 7.0.16, ShatterLib / OctoLib 0.6.3.2 -> 0.6.3.3, Sophisticated Backpacks 3.26.21 -> 3.26.23, Sophisticated Core 1.5.35 -> 1.5.44, Sophisticated Storage 1.6.18 -> 1.6.24, SuperMartijn642's Core Lib 1.1.26a -> 1.1.26b, Waystones 21.1.46 -> 21.1.48.

## v3.1 — 2026-11-14

- Île Windhaven réenregistrée (même taille 81x50x81) : maison meublée (mobilier et Pokédolls avec leurs données), minerais, 4 Master Chests cachés à usage unique (graines d'inferium, clé Ultra, totem, livre Harvesting IV), 8 tonneaux vides, 2 Portes de rang E à la place de la Porte de rang C, waystone déplacée.
- Configs générées par les mises à jour : réservoirs Sophisticated Storage, Jade, InvMove.
- Sacs mystère : générateurs d'énergie et tamis / marteaux automatiques ajoutés, objets créatifs retirés, objets en netherite passés en diamant, objets non revendables en boutique.
- Loot : Origin Ball retirée, bases de Poké Ball ajoutées (tables de matériaux de ball).
- L'osmium brut se cuit au four / haut fourneau.
- Loot : les lingots de netherite deviennent 3 à 4 débris de netherite (coffres, Battle Tower, sacs Treasure Bags, drops de Pokémon).
- Lingot de crystaltine (Extended Crafting) : les 2 étoiles du Nether de la recette remplacées par 2 émeraudes.
- Quêtes : chapitre Légendaires refait en collection (`tools/pixelgo-quests/legendaries.mjs`) — 108 quêtes de capture (légendaires, fabuleux, oiseaux de Galar, Ultra-Chimères) en anneaux autour d'un grand checkmark final ; quêtes d'objets et d'explications supprimées.
- Quêtes : nouveau chapitre Baies (`tools/pixelgo-quests/berries.mjs`), même page de collection — 78 baies (toutes celles de Pixelmon), 1 Dime par baie, 10 Poke Coins au checkmark central.
- Random EV / IV / Level / Size (PixelGO Items) : seul craft = table ultime Extended Crafting, les 78 baies + saphir / rubis / super bonbon / silicium (`35_machines.js`). Anciennes recettes retirées (établi du mod, enrichissement Mekanism, four à alliage et lieur d'âmes Ender IO, solidificateur Cyclic). Quêtes ajoutées au chapitre Créatif, textes du chapitre PixelGO Items mis à jour.
- PixelGO - JourneyMap x Pixelmon 1.0.0 -> 1.0.1 : le mod avait le même modId (`pixelgo`) que PixelGO Enchant, NeoForge ne gardait que la version la plus haute (Enchant 1.1) et ignorait la carte sans erreur. Jar repatché avec le modId `pixelgo_journeymap` (classes, `neoforge.mods.toml`, `assets/pixelgo_journeymap`).
- Mods ajoutés : PixelGO - JourneyMap x Pixelmon 1.0.1, Huge Structure Blocks 1.1.6.
- Mods mis à jour : Architectury API 13.0.11 -> 13.0.12, Ender IO 8.2.12-beta -> 8.2.13-beta, Entity Culling 1.11.3 -> 1.12.1, FTB Chunks 2101.1.23 -> 2101.1.24, Particular Reforged 1.5.7 -> 1.6.1, PixelGO - Backpack 1.0.0 -> 2.0.0, PixelGO - Information - Jade 2.0.0 -> 3.0.0, PixelGO - Minions 5.0.0 -> 6.0.0, ShatterLib / OctoLib 0.6.3 -> 0.6.3.2, Sophisticated Core 1.5.33 -> 1.5.35, Sophisticated Storage 1.6.17 -> 1.6.18.

## v3.0

- Version de départ du dépôt GitHub.
- Changelogs précédents : [`docs/changelogs/`](docs/changelogs/).
