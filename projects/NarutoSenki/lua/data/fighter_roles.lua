-- Fighter roles. Display data only: must not affect stats, balance or which picks are allowed.
-- range: Close <50, Mid 50-99, Long 100+ units (median distance when damage lands).
local RoleOrder = {'Frontliner', 'Bruiser', 'Assassin', 'Ranged', 'Summoner', 'Controller', 'Support'}

local FighterRoles = {
    Naruto = {primary = 'Bruiser', secondary = 'Frontliner', range = 'Mid', tags = {'Close-range hits', 'Clones', 'Transforms'}, blurb = 'Dash in, let clones add pressure, and grow stronger with each form.'},
    Sakura = {primary = 'Frontliner', secondary = 'Bruiser', range = 'Close', tags = {'Self-heal', 'Burst', 'Close-range'}, blurb = 'Stay in the fight: she heals most of her health back every 15 seconds.'},
    Sai = {primary = 'Ranged', secondary = 'Summoner', range = 'Mid', tags = {'Ink creatures', 'Crowd control', 'Escape'}, blurb = 'Keep your distance and send ink creatures. Best behind a tougher teammate.'},
    Kakashi = {primary = 'Ranged', secondary = 'Assassin', range = 'Mid', tags = {'Homing dogs', 'Burst', 'Reveal'}, blurb = 'Land single heavy hits from mid range, then dash in to finish.'},
    Shikamaru = {primary = 'Controller', secondary = 'Ranged', range = 'Long', tags = {'Long holds', 'Long-range', 'Slow'}, blurb = 'Pin one enemy in place from far away while your team attacks.'},
    Ino = {primary = 'Controller', secondary = 'Bruiser', range = 'Close', tags = {'Chain hits', 'Mind control', 'Dash'}, blurb = 'Dash in, keep enemies locked in hits, and take over one of them.'},
    Choji = {primary = 'Bruiser', secondary = 'Frontliner', range = 'Close', tags = {'Area damage', 'High health', 'Late power'}, blurb = 'Crash into groups. Truly tanky only in his second ultimate.'},
    Asuma = {primary = 'Assassin', secondary = 'Controller', range = 'Close', tags = {'Dash', 'Stun', 'High risk'}, blurb = 'Rush in, stun and burst someone down, then get out.'},
    Kiba = {primary = 'Summoner', secondary = 'Bruiser', range = 'Mid', tags = {'Partner', 'Tower damage', 'Super armor'}, blurb = 'Split from Akamaru to fight as two, or stay together for super armor.'},
    Hinata = {primary = 'Controller', secondary = 'Bruiser', range = 'Close', tags = {'Pull', 'Chakra denial', 'Combo'}, blurb = 'Hold enemies in long combos while denying them ultimate chakra.'},
    Shino = {primary = 'Controller', secondary = 'Ranged', range = 'Mid', tags = {'Homing bugs', 'Area damage', 'Knock-up'}, blurb = 'Flood an area with insects so enemies cannot act freely.'},
    Neji = {primary = 'Bruiser', range = 'Close', tags = {'Super armor', 'Pull', 'Combo'}, blurb = 'Turn on Byakugan and trade blows without being interrupted.'},
    Tenten = {primary = 'Ranged', secondary = 'Controller', range = 'Mid', tags = {'Projectiles', 'Mines', 'Area damage'}, blurb = 'Throw tools from mid range and guard yourself with mines.'},
    Lee = {primary = 'Bruiser', secondary = 'Assassin', range = 'Close', tags = {'Scaling', 'Speed', 'Combo'}, blurb = 'Open gates over time. Slow start, fast and dangerous later.'},
    Tobirama = {primary = 'Controller', secondary = 'Assassin', range = 'Mid', tags = {'Displacement', 'Teleport', 'Area damage'}, blurb = 'Drag enemies out of place, push them back, and strike.'},
    Hiruzen = {primary = 'Ranged', secondary = 'Bruiser', range = 'Mid', tags = {'Projectiles', 'Finisher', 'Self-sacrifice'}, blurb = 'Zone with giant shuriken and save the Reaper for a decisive kill.'},
    Minato = {primary = 'Assassin', secondary = 'Controller', range = 'Close', tags = {'Teleport', 'Combo', 'Mobility'}, blurb = 'Mark a spot, teleport in, combo one target, and leave.'},
    Jiraiya = {primary = 'Ranged', secondary = 'Bruiser', range = 'Mid', tags = {'Homing drop', 'High health', 'Transforms'}, blurb = 'Drop attacks on enemies from range, then dash in with Rasengan.'},
    Tsunade = {primary = 'Bruiser', secondary = 'Frontliner', range = 'Close', tags = {'Self-heal', 'Minion healing', 'Slow'}, blurb = 'Brawl up close and use the slug to keep your minions alive.'},
    Orochimaru = {primary = 'Bruiser', secondary = 'Controller', range = 'Close', tags = {'Dash', 'Pull', 'Full heal'}, blurb = 'Dash through enemies and use Eight Branches to refill your health.'},
    Gaara = {primary = 'Ranged', secondary = 'Controller', range = 'Long', tags = {'Auto-aim sand', 'Holds', 'Late power'}, blurb = 'Hit and hold targets with sand from far away.'},
    Kankuro = {primary = 'Summoner', secondary = 'Controller', range = 'Mid', tags = {'Puppets', 'Holds', 'Area damage'}, blurb = 'Stay behind your puppets and let them do the fighting.'},
    Chiyo = {primary = 'Support', secondary = 'Summoner', range = 'Close', tags = {'Team chakra', 'Team armor', 'Puppets'}, blurb = 'Fight with puppets, then charge and armor your whole team.'},
    Sasuke = {primary = 'Frontliner', secondary = 'Bruiser', range = 'Close', tags = {'Taunt', 'Counter', 'Dash'}, blurb = 'Draw attacks with Lightning Armor and punish anyone who hits you.'},
    Karin = {primary = 'Support', secondary = 'Controller', range = 'Close', tags = {'Team healing', 'Stun', 'Dash'}, blurb = 'Stun up close and heal nearby allies with your first ultimate.'},
    Suigetsu = {primary = 'Bruiser', secondary = 'Ranged', range = 'Mid', tags = {'Heavy hit', 'Thrown blade', 'Pull'}, blurb = 'Control space with the thrown blade, then land one huge swing.'},
    Jugo = {primary = 'Bruiser', secondary = 'Assassin', range = 'Close', tags = {'Heavy hit', 'Dash', 'Burst'}, blurb = 'Dash in and deliver single, very heavy hits.'},
    Tobi = {primary = 'Assassin', secondary = 'Controller', range = 'Close', tags = {'Phasing', 'Mobility', 'Holds'}, blurb = 'Phase through attacks, grab a target, and pull them away.'},
    Konan = {primary = 'Ranged', secondary = 'Assassin', range = 'Mid', tags = {'Invisibility', 'Projectiles', 'Flight'}, blurb = 'Vanish, reposition, and throw paper weapons from mid range.'},
    Pain = {primary = 'Ranged', secondary = 'Support', range = 'Mid', tags = {'Area push', 'Pull', 'Revive (late)'}, blurb = 'Push and pull whole groups. Once transformed, revives fallen allies.'},
    Deidara = {primary = 'Ranged', secondary = 'Summoner', range = 'Mid', tags = {'Homing birds', 'Tower damage', 'Invisibility'}, blurb = 'Bomb lanes and towers with clay while staying out of reach.'},
    Kakuzu = {primary = 'Frontliner', secondary = 'Summoner', range = 'Close', tags = {'Damage reduction', 'Reflect', 'Revive'}, blurb = 'Soak hits, return damage, and collect hearts to come back.'},
    Hidan = {primary = 'Bruiser', secondary = 'Frontliner', range = 'Close', tags = {'Taunt', 'Reflect', 'High risk'}, blurb = 'Brawl with the scythe and turn damage back from inside the ritual circle.'},
    Kimimaro = {primary = 'Ranged', secondary = 'Assassin', range = 'Mid', tags = {'Bone shots', 'Dash', 'Burst'}, blurb = 'Fire bones from mid range and dash through for the kill.'},
    Itachi = {primary = 'Ranged', secondary = 'Bruiser', range = 'Mid', tags = {'Fire zones', 'Holds', 'Late power'}, blurb = 'Burn an area and trap a target, then dominate as Susanoo.'},
    Kisame = {primary = 'Bruiser', secondary = 'Ranged', range = 'Mid', tags = {'Water projectiles', 'Chakra gain', 'High health'}, blurb = 'Open with sharks, then walk in with a big health pool.'},
}

return {order = RoleOrder, fighters = FighterRoles}
