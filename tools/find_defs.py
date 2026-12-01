import re
s=open('orig/js/freelance.js',encoding='utf-8',errors='replace').read()
tables=['ITEM_DEFS','GEAR_DEFS','MONSTER_DEFS','ACHIEVEMENT_DEFS','ABILITY_DEFS','ZONE_DEFS','QUEST_DEFS','DUNGEON_DEFS','TOWN_NPCS','SHOP_ITEM_DEFS','DEVOTION_PRAYER_DEFS','PET_DEFS','CRAFTING_RECIPE_DEFS']
for t in tables:
    hits=[m.start() for m in re.finditer(re.escape(t)+r'\s*=', s)]
    print(t, len(hits), hits[:4])
    for h in hits[:2]:
        print('   ', repr(s[h:h+90].replace(chr(10),' ')))
