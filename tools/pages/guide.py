"""Game mechanics & beginner guide (EN + TH): hunts, unsecured loot, threat, night, respawn, town gates,
progression (class change, attributes, passives, ascendancy, skill slots), quests, party, PvP and endgame.

Every fact on this page was observed in game; text lives here (no data file) because it is prose, not tables.
The party EXP bonus is read from data/levels.json so it stays in sync with the Levels page.
"""
import json
import os

KEY = "guide"

L = {
    "th": {"title": "กลไกเกม & คู่มือมือใหม่", "sub": "ระบบล่า ของที่ยังไม่ปลอดภัย กลางคืน การเก็บเลเวล และการเปลี่ยนอาชีพ",
           "intro": "สรุประบบหลักของ Pixel Empire ที่ตรวจสอบจากในเกมแล้ว ตั้งแต่ออกจากเมืองครั้งแรกจนถึงแมพ Lv 400+",
           "desc": "คู่มือมือใหม่ Pixel Empire: ระบบ Hunt และรูน ของ Unsecured, Threat, กลางคืน +25% ดรอป, บอส Mutant, เสาวาร์ป, ประตูเมือง Eldoria, AFK, เปลี่ยนอาชีพ Lv 10, พาสซีฟ, Ascendancy และช่องสกิล",
           "toc": "สารบัญ", "verified": "ตรวจสอบในเกมแล้ว", "tips": "เคล็ดลับ", "see": "ดูเพิ่ม"},
    "en": {"title": "Game Mechanics & Beginner Guide", "sub": "Hunts, unsecured loot, night, levelling and class change",
           "intro": "How Pixel Empire actually works, verified in game: from your first step out of town to the Lv 400+ maps.",
           "desc": "Pixel Empire beginner guide: hunts and rune cards, unsecured loot, threat level, night (+25% drops), mutant bosses, warp pillars, Eldoria gates, AFK mode, class change at Lv 10, passives, ascendancy and skill slots.",
           "toc": "Contents", "verified": "Verified in game", "tips": "Tips", "see": "See also"},
}


def _sections(lang, bonus):
    th = lang == "th"
    # each section: id, hud icon, title, art (optional), list of (label, text), tips, links [(label, href)]
    return [
        {"id": "winter", "ico": "achievements",
         "t": "อัปเดตฤดูหนาว (29 พ.ย. 2026)" if th else "Winter update (29 Nov 2026)",
         "items": ([("ทุกแมพ", "ทุกแมพกลายเป็นหิมะ"),
                    ("ในเมือง", "เมือง Eldoria ประดับไฟคริสต์มาสและกล่องของขวัญรอบน้ำพุ"),
                    ("ตอนอัปเดต", "ผู้เล่นทุกคนถูกส่งกลับเมือง เสียเฉพาะเงินที่ยังไม่ปลอดภัย และเวลาเกิดบอสกับระดับ Threat ถูกรีเซ็ต")] if th else
                   [("Every map", "All maps turned snowy."),
                    ("Town", "Eldoria got Christmas decorations: lights, and gift boxes around the fountain."),
                    ("At the update", "Every player was sent back to town, losing only unsecured field gold; boss timers and Threat were reset.")])},

        {"id": "town", "ico": "world-map", "art": "art-lanterns",
         "t": "เมือง Eldoria" if th else "Eldoria, the starting town",
         "items": ([("ประตู 4 ทิศ", "ทิศตะวันตก → ชายป่ากระซิบ, ตะวันออก → ทะเลทรายคาร์, ใต้ → ชานเมืองล่มสลาย, เหนือ → หนองมิเรวูด"),
                    ("โหมด AFK", "คุยกับทหารยาม (Guard) ที่ป้อมทางเหนือของร้านค้าทั่วไปเพื่อเข้าโหมด AFK"),
                    ("น้ำพุกลางเมือง", "หลังกลับเมืองด้วยเสาวาร์ป (Waystone) ของแมพไหน น้ำพุจะขึ้น \"Warp back (E)\" แล้วส่งคุณกลับไปที่เสาเดิม ถ้ากลับด้วยม้วนวาร์ปหรือยังไม่เคยวาร์ปจากเสา น้ำพุจะไม่มีปุ่มให้กด"),
                    ("Guild Hall", "มี Job Master ของ Warrior, Ranger, Mage และ Acolyte สำหรับเปลี่ยนอาชีพ"),
                    ("กระดานค่าหัว", "Bounty board ในเมืองให้เควสต์ล่ามอนสเตอร์"),
                    ("ลีดเดอร์บอร์ด", "แสดงผู้เล่นอันดับต้น ๆ ซึ่งเลเวลอยู่ราว 1,600–2,000+")] if th else
                   [("Four gates", "West → Whisperwood, East → Dunes of Khar, South → Fallen Outskirts, North → Mirewood Bog."),
                    ("AFK mode", "Talk to the Guard at the fort north of the General Store."),
                    ("Central fountain", "After you return to town from a map's waystone, the fountain shows \"Warp back (E)\" and sends you back to that same waystone. After a Town Portal scroll, or before any waystone return, it has no prompt."),
                    ("Guild Hall", "Home of the Warrior, Ranger, Mage and Acolyte Job Masters (class change)."),
                    ("Bounty board", "Picks up monster-hunting quests."),
                    ("Leaderboard", "Shows the top players, currently around Lv 1,600–2,000+.")]),
         "links": [("แผนที่" if th else "Maps", "../maps/"), ("เควสต์" if th else "Quests", "../quests/")]},

        {"id": "hunt", "ico": "codex", "art": "art-glider",
         "t": "การล่า (Hunt) & การ์ดรูน" if th else "Hunts & rune cards",
         "items": ([("เริ่มล่า", "ทันทีที่ออกจากเมืองจะเริ่ม Hunt ใหม่"),
                    ("Hunt Lv", "Hunt Lv เพิ่มขึ้นเมื่อฆ่ามอนสเตอร์ ทุกครั้งที่ขึ้นเลเวลจะให้เลือกการ์ดรูน 1 จาก 3 ใบ"),
                    ("Threat", "ยิ่งฆ่ามอนในแมพ ระดับ Threat ของแมพยิ่งสูงขึ้น (\"Threat rose to 2/3! Stronger monsters appear\") แสดงใต้ชื่อแมพ"),
                    ("เลือกการ์ดอัตโนมัติ", "มีปุ่ม \"Auto pick: OFF/ON\" เหนือแถวการ์ด ถ้าเปิด เกมจะเลือกการ์ดที่ดีที่สุดให้ ถ้าปิดแล้วไม่เลือก การ์ดจะถูกเลือกเองหลังผ่านไปไม่กี่วินาที")] if th else
                   [("Starting a hunt", "Leaving town starts a new Hunt."),
                    ("Hunt Lv", "Hunt Lv rises as you kill. Each Hunt level offers 3 rune cards to pick one from."),
                    ("Threat", "Killing in a zone raises its Threat level (\"Threat rose to 2/3! Stronger monsters appear\"), shown under the zone name."),
                    ("Auto pick", "An \"Auto pick: OFF/ON\" toggle sits above the cards. ON takes the best card of every offer for you; with it OFF, an unpicked offer still auto-picks after a few seconds.")]),
         "tips": ("เลือกรูนที่เสริมอาวุธหรือสกิลหลักของคุณก่อน" if th else
                  "Pick runes that boost your main weapon or skill first."),
         "links": [("การ์ดล่า" if th else "Hunt cards", "../hunt-cards/")]},

        {"id": "unsecured", "ico": "inventory",
         "t": "ของที่ยังไม่ปลอดภัย (Unsecured)" if th else "Unsecured loot",
         "items": ([("Unsecured", "เงินและไอเทมที่เก็บระหว่าง Hunt ยังเป็น \"Unsecured\" จนกว่าจะกลับเมือง"),
                    ("HUD", "หน้าจอแสดง \"Unsecured: X gold, Y items\""),
                    ("ความเสี่ยง", "ถ้าตายจะขึ้น \"Lost N unsecured gold\" คือเสียเงินที่เก็บมาตั้งแต่กลับเมืองครั้งล่าสุด แล้วเกิดใหม่ที่เสาวาร์ป"),
                    ("หายเองทุกชั่วโมง", "ประมาณชั่วโมงละครั้ง เงินที่พกอยู่หายไปราว 3% (เคยเห็น 23,000–30,000 gold ที่ Lv 59–68) โดยไม่ได้ตายหรือซื้อของ"),
                    ("ทำให้ปลอดภัย", "กลับถึงเมืองเมื่อไร เงินที่ยังไม่ปลอดภัยจะถูกรวมเข้ากระเป๋าเงิน กลับได้ด้วยเสาวาร์ป (กด E \"กลับเมืองไหม?\" → \"ไป (E)\") หรือม้วนวาร์ป")] if th else
                   [("Unsecured", "Gold and items picked up during a hunt stay \"Unsecured\" until you return to town."),
                    ("HUD", "The HUD shows \"Unsecured: X gold, Y items\"."),
                    ("Risk", "Dying shows \"Lost N unsecured gold\": the gold picked up since your last town visit is gone, and you respawn at your waystone."),
                    ("Hourly drain", "About once an hour, roughly 3% of the gold you carry disappears (23,000–30,000 gold seen at Lv 59–68) with no death and no shop visit."),
                    ("Securing it", "Reaching town banks the unsecured gold. Get there from a waystone (E, \"Return to town?\" → Go) or with a scroll.")]),
         "tips": ("กลับเมืองทุก ~45 นาที (กด E ที่เสาวาร์ปสองครั้ง หรือใช้ม้วนวาร์ป) และกลับทันทีเมื่อ Threat สูงหรือกระเป๋าใกล้เต็ม" if th else
                  "Go back to town every ~45 minutes (waystone E twice, or a Town Portal scroll), and right away when Threat is high or your bag is nearly full.")},

        {"id": "night", "ico": "achievements", "art": "art-siege",
         "t": "กลางวัน/กลางคืน & บอส Mutant" if th else "Day/night & mutant bosses",
         "items": ([("กลางคืน", "\"Night falls - monsters 25% stronger, item drops +25%\""),
                    ("รุ่งเช้า", "เมื่อฟ้าสาง ทุกอย่างกลับเป็นปกติ"),
                    ("Mutant", "บอส Lv 5 ขึ้นไปมีโอกาสกลายเป็น Mutant (มีออร่าสีรุ้ง)")] if th else
                   [("Night", "\"Night falls - monsters 25% stronger, item drops +25%\"."),
                    ("Dawn", "At dawn everything returns to normal."),
                    ("Mutants", "Bosses Lv 5+ can turn Mutant, marked by a rainbow aura.")]),
         "tips": ("กลางคืนเหมาะกับการฟาร์มของถ้าตัวละครแข็งแรงพอ" if th else "Night is the best time to farm drops if your character can handle stronger monsters.")},

        {"id": "respawn", "ico": "world-map",
         "t": "เสาวาร์ป จุดเกิด & การตาย" if th else "Warp pillars, respawn & death",
         "items": ([("เสาวาร์ป", "เสาวาร์ปของแต่ละแมพจะกลายเป็นจุดเกิดใหม่ของคุณเมื่อเปิดใช้"),
                    ("ตาย", "ขึ้นข้อความ \"You died… returning to town\" แล้วเกิดใหม่ที่เสาวาร์ปล่าสุดหรือในเมือง"),
                    ("ของที่เสี่ยง", "ของ Unsecured ที่ยังไม่ได้เก็บให้ปลอดภัยมีความเสี่ยงจะหายเมื่อตาย"),
                    ("กลับเมืองฟรี", "กด E ข้างเสาวาร์ป: \"กลับเมืองไหม?\" → \"ไป (E)\" / \"อยู่ต่อ\" กลับเมืองฟรีพร้อมทำให้ของปลอดภัย แล้วใช้น้ำพุกลางเมือง \"Warp back (E)\" กลับมาที่เสาเดิม"),
                    ("หนีบอส", "ถ้าบอสไล่ตามมาถึงเสา ให้กด E ที่เสาสองครั้งทันทีเพื่อกลับเมือง"),
                    ("Loot secured", "แค่ยืนบนเสาวาร์ปในแมพ จะขึ้น \"Loot secured\" เงินที่ยังไม่ปลอดภัยจะถูกเก็บเข้ากระเป๋าโดยไม่ต้องกลับเมือง"),
                    ("ตายเสีย EXP", "การตายเสีย EXP ไปบางส่วนของหลอด นอกเหนือจากเงินที่ยังไม่ปลอดภัย"),
                    ("รีสตาร์ตเซิร์ฟเวอร์", "ตอนรีสตาร์ต/อัปเดต ทุกคนถูกโหลดกลับ Eldoria (ไม่ต้อง Reconnect) และอาจเสียเงินที่ยังไม่ปลอดภัย (เคยหายราว 78,000) น้ำพุ Warp back ยังใช้ได้หลังจากนั้น"),
                    ("อีเวนต์แอดมิน", "บางครั้งแอดมินวาร์ปทุกคนมา Eldoria แล้วแจกของ เช่น Santa Ribbon Egg x30 (30 พ.ย. 2026)")] if th else
                   [("Warp pillar", "Each map's warp pillar becomes your respawn point once activated."),
                    ("Death", "\"You died… returning to town\": you respawn at your last warp pillar or in town."),
                    ("Loot at risk", "Unsecured loot that you have not secured yet is at risk when you die."),
                    ("Free town trip", "Press E at the pillar: \"Return to town?\" → Go (E) / Stay. It is free and secures your loot; the town fountain's \"Warp back (E)\" then takes you back to the same pillar."),
                    ("Escaping bosses", "If a boss follows you to the pillar, press E twice straight away to get to town."),
                    ("Loot secured", "Just standing on a field waystone shows \"Loot secured\": your unsecured gold is banked without a town trip."),
                    ("Death costs EXP", "Dying also takes a slice of your EXP bar, not just your unsecured gold."),
                    ("Server restarts", "A restart or update reloads everyone into Eldoria (no Reconnect needed) and can wipe unsecured gold (~78,000 lost once). The fountain's Warp back still works afterwards."),
                    ("Admin events", "Admins sometimes pull everyone to Eldoria and hand out gifts, e.g. Santa Ribbon Egg x30 (30 Nov 2026).")]),
         "tips": ("เปิดเสาวาร์ปทุกครั้งที่เข้าแมพใหม่" if th else "Activate the warp pillar every time you reach a new map.")},

        {"id": "warp-scroll", "ico": "inventory",
         "t": "ม้วนวาร์ปกลับเมือง vs เดินกลับ" if th else "Town Warp Scroll vs walking back",
         "items": ([("ม้วนกระดาษวาร์ปกลับเมือง", "150 gold ที่ร้านค้าทั่วไป วาร์ปกลับเมืองทันทีและทำให้ของที่เก็บมาปลอดภัย (Secured)"),
                    ("ถูกยกเลิก", "ม้วนวาร์ป (ปุ่ม X) จะไม่ทำงานถ้ากำลังโดนมอนตีหรือหน้าต่างเลือกการ์ดรูนเปิดอยู่ ให้เดินไปที่เสาวาร์ปแทน"),
                    ("จุดลง", "ม้วนวาร์ปพาไปลานกลางเมือง Eldoria ส่วนการกลับเมืองด้วยเสาของ ชานเมืองล่มสลาย จะไปโผล่ที่ประตูใต้ของ Eldoria"),
                    ("เดินกลับ", "ฟรี แต่ใช้เวลาและยังเสี่ยงตายระหว่างทาง ของจะปลอดภัยเมื่อถึงเมืองเท่านั้น")] if th else
                   [("Town Warp Scroll", "150 gold at the General Store: warps you to town at once and secures the loot you picked up."),
                    ("Cancelled", "The scroll (X) does not start while monsters are hitting you or a rune card choice is open; walk to a waystone instead."),
                    ("Where you land", "The scroll lands in Eldoria's central plaza; the Fallen Outskirts waystone's \"Return to town\" drops you at Eldoria's south gate."),
                    ("Walking back", "Free, but slow, and you can still die on the way; loot is only secured once you reach town.")]),
         "tips": ("เมื่ออยู่ลึกในแมพหรือ Threat สูง ม้วน 150 gold คุ้มกว่าเสี่ยงเสียของ" if th else
                  "Deep in a map or at high Threat, a 150-gold scroll is cheaper than losing the haul.")},

        {"id": "fallen-outskirts", "ico": "world-map",
         "t": "ชานเมืองล่มสลาย ประตู เส้นทาง & บอส" if th else "Fallen Outskirts: gates, routes & bosses",
         "items": ([("ทางเข้า", "ออกประตูใต้ของ Eldoria เดินตามถนนหลักลงใต้ (มอน Lv 28–36)"),
                    ("ประตู 3 ทาง", "เหนือ → ประตูใต้ของ Eldoria, ตะวันตก → ซากเมืองเถ้าธุลี (Lv 36–44), ตะวันออก → ปล่องภูเขาไฟเอมเบอร์ฟอลล์ (Lv 31–40)"),
                    ("เสาวาร์ป", "อยู่กลางแมพ เดินไปทางตะวันออกเฉียงใต้จากทางเข้าด้านเหนือนิดเดียว ประตูตะวันตกอยู่ระดับเดียวกับเสา เดินตามถนนไปทางตะวันตก"),
                    ("บอส", "ราชาหุ่นไล่กา ที่ ฟาร์มเก่า (ตะวันตกเฉียงเหนือ), คนขายเนื้อแห่งแฮร์โรว์ ที่ โรงสีพัง (ตะวันตกเฉียงใต้), กริมกอร์ด ฟักทองแห่งฤดูเก็บเกี่ยว แถว ฟาร์มเก่า บอสเดินไกลจนถึงเสากลางและทางเข้าจากเมือง"),
                    ("มินิบอส", "ฮูกเทพรัตติกาล เป็นมินิบอส Warrior Lv 52 ที่อัปเกรดของแล้วกับ Mage อีกคนฆ่าได้"),
                    ("ประกาศบอส", "\"A boss is coming\" ก่อนเกิด → \"A boss is in this map\" → \"BOSS DEFEATED / MINI-BOSS DEFEATED\" เครดิตเป็นของคนที่ตีปิด"),
                    ("ทางเข้าซากเมืองเถ้าธุลี", "บอส เว็กซิส ปีศาจถ่านเพลิง Lv 46 เฝ้าอยู่ข้างประตูจากฝั่งชานเมืองล่มสลาย")] if th else
                   [("Getting there", "Leave Eldoria by the south gate and follow the main road south (Lv 28–36 monsters)."),
                    ("Three gates", "North → Eldoria's south gate, west → Ashen Ruins (Lv 36–44), east → Emberfall Caldera (Lv 31–40)."),
                    ("Waystone", "In the middle of the map, a short walk south-east of the north entrance. The west gate is level with it: follow the road west."),
                    ("Bosses", "The Scarecrow King at Old Farmstead (NW), Butcher of Harrow at Broken Mill (SW), Grimgourd the Harvest Horror around Old Farmstead. They roam as far as the central waystone and the town entrance."),
                    ("Mini-boss", "Nocturne Owl is a mini-boss; a Lv 52 Warrior with upgraded gear plus a Mage can kill it."),
                    ("Boss banners", "\"A boss is coming\" before a spawn → \"A boss is in this map\" → \"BOSS DEFEATED / MINI-BOSS DEFEATED\". Credit goes to whoever lands the killing blow."),
                    ("Ashen Ruins entrance", "Vexis the Cinder Fiend, Lv 46, camps right by the gate from Fallen Outskirts.")]),
         "tips": ("ที่ Lv 41–42 ปาร์ตี้ 2 คนได้ ~600–2,300 EXP ต่อกลุ่ม แต่ที่ Lv 45+ ควรย้ายไปซากเมืองเถ้าธุลี ตัวละครที่ยืนเฉย ๆ ในแมพนี้ตายภายในราวหนึ่งนาที" if th else
                  "At Lv 41–42 a duo gets ~600–2,300 EXP per pack; from Lv 45 move on to Ashen Ruins. An idle character here dies within about a minute."),
         "links": [("แผนที่" if th else "Maps", "../maps/"), ("บอส" if th else "Bestiary", "../bestiary/")]},

        {"id": "varn-rift", "ico": "world-map",
         "t": "นครมรณะวาร์น & รอยแยกห้วงลึก: บอสอันตราย" if th else "Varn Necropolis & Abyssal Rift: dangerous bosses",
         "items": ([("เส้นทาง", "ชานเมืองล่มสลาย ถนนกลางไปทางตะวันตก → ซากเมืองเถ้าธุลี → เดินตะวันตก ~17 วิ ถึงเสาวาร์ปนครมรณะวาร์น → เดินตรงขึ้นเหนือ ~10 วิ ถึงประตูคริสตัลสีม่วง → รอยแยกห้วงลึก (Lv 52–62) รวมราว 3 นาทีจากเมือง"),
                    ("จอมลิชวาร์น", "บอส Lv 54 ของนครมรณะวาร์น ลำแสงสีแดงฆ่าตัวละคร HP ~4,500 ได้ในทีเดียว เกิดใหม่เร็วและเดินมาถึงเสาวาร์ปและทางเข้า"),
                    ("มอร์เวน & มอร์ธัค", "มอร์เวน ราชินีแบนชี (Lv 54) เฝ้าเสาวาร์ปวาร์น ส่วน มังกรกระดูกมอร์ธัค ก็เดินวนในแมพเช่นกัน"),
                    ("นิกซารา", "นิกซารา เมดูซ่าแห่งรอยแยก (Lv 64) อยู่ตรงทางเข้ารอยแยกห้วงลึก เหนือประตูคริสตัลนิดเดียว ฆ่า HP ~4,500 ได้ในทีเดียว แถบเลือดขึ้น \"Weaken it below 30% HP first\""),
                    ("ซากเมืองเถ้าธุลี", "ราชินีการ์กอยล์ เดินวนแถวประตูตะวันตกและเสาวาร์ปของซากเมืองเถ้าธุลี")] if th else
                   [("Route", "Fallen Outskirts middle road west → Ashen Ruins → west ~17 s to the Varn Necropolis waystone → straight north ~10 s to the purple crystal gate → Abyssal Rift (Lv 52–62). About 3 minutes from town."),
                    ("Lich Lord Varn", "Lv 54 Varn Necropolis boss. Its red beam one-shots ~4,500 HP characters; it respawns fast and roams to the waystone and the entrance."),
                    ("Morwen & Morthak", "Morwen the Banshee Queen (Lv 54) camps the Varn waystone, and Bone Dragon Morthak roams the map too."),
                    ("Nyxara", "Nyxara, Medusa of the Rift (Lv 64) sits at the Abyssal Rift entrance, just north of the crystal gate, and one-shots ~4,500 HP. Her bar reads \"Weaken it below 30% HP first\"."),
                    ("Ashen Ruins", "The Gargoyle Matriarch roams the Ashen Ruins west gate and its waystone.")]),
         "tips": ("ที่ Lv 65–72 ถ้าเห็นแถบชื่อบอสพวกนี้ อย่าเข้าไป ฟาร์มใกล้เสาวาร์ป (ไม่เกิน ~3 วิ) เพื่อกด E หนีได้ทัน" if th else
                  "At Lv 65–72, stay out while one of these boss bars is showing, and farm within ~3 s of a waystone so you can press E to escape."),
         "links": [("แผนที่" if th else "Maps", "../maps/"), ("บอส" if th else "Bestiary", "../bestiary/")]},

        {"id": "pets", "ico": "party",
         "t": "สัตว์เลี้ยง & ไข่" if th else "Pets & eggs",
         "items": ([("Pet Sanctuary", "อยู่ทางตะวันออกของ Arena Master ใน Eldoria มี Pet Healer, Stable Master, Egg Vendor และ Pet Capsule Kiosk (การบีบอัดต้อง Lv 200)"),
                    ("Starlight Egg", "Egg Vendor ขาย 10,000 gold วันละ 5 ใบ ฟักได้เมื่อกระเป๋ามีช่องว่าง โอกาส: Common 44%, Uncommon 25%, Rare 16%, Epic 8.5%, Legendary 3%, God 0.5%"),
                    ("เรียกสัตว์เลี้ยง", "C → แท็บ Pets → เลือกสัตว์เลี้ยง → Summon มีช่องใช้งาน 1 ช่อง ถ้าขึ้น \"Active 0/1\" แปลว่ายังไม่ได้เรียกออกมา"),
                    ("Trait", "Scholar: เจ้าของได้ EXP +10% และลดคูลดาวน์ 2%, Lucky: คริ +2% หลบ +4%")] if th else
                   [("Pet Sanctuary", "East of the Arena Master in Eldoria: Pet Healer, Stable Master, Egg Vendor and the Pet Capsule Kiosk (compressing needs Lv 200)."),
                    ("Starlight Egg", "10,000 gold at the Egg Vendor, 5 per day; it only hatches with free bag space. Odds: Common 44%, Uncommon 25%, Rare 16%, Epic 8.5%, Legendary 3%, God 0.5%."),
                    ("Summoning", "C → Pets tab → pick a pet → Summon. There is 1 active slot; \"Active 0/1\" means no pet is out."),
                    ("Traits", "Scholar: owner +10% EXP and +2% cooldown reduction. Lucky: +2% crit, +4% evasion.")]),
         "tips": ("เรียกสัตว์เลี้ยง Scholar ออกมาตอนฟาร์มเลเวล EXP +10% ฟรี" if th else "Summon a Scholar pet while levelling: a free +10% EXP."),
         "links": [("สัตว์เลี้ยง" if th else "Pets", "../pets/")]},

        {"id": "afk", "ico": "achievements",
         "t": "โหมด AFK" if th else "AFK mode",
         "items": ([("เข้า AFK", "คุยกับทหารยาม (Guard) ที่ป้อมทางเหนือของร้านค้าทั่วไป เกมจะย้ายไปเซิร์ฟเวอร์ AFK แยกต่างหาก"),
                    ("EXP", "ได้ EXP ทุก 10 วินาที เช่น ~458 ที่ Lv 17 (Mage) และ 479 ที่ Lv 16 (Warrior)"),
                    ("ของรางวัล", "ได้ของทุก 5 นาที เช่น อุปกรณ์และยา"),
                    ("ออกจาก AFK", "จะถูกส่งไปเซิร์ฟเวอร์อื่น ปาร์ตี้จึงอาจแยกกัน ต้องรวมปาร์ตี้ใหม่")] if th else
                   [("Entering", "Talk to the Guard at the fort north of the General Store; you are moved to a separate AFK server."),
                    ("EXP", "EXP every 10 seconds, e.g. ~458 at Lv 17 (Mage) and 479 at Lv 16 (Warrior)."),
                    ("Loot", "A loot drop every 5 minutes, e.g. gear and potions."),
                    ("Leaving", "Leaving AFK puts you on another server, so parties split and must regroup.")]),
         "tips": ("AFK เหมาะตอนไม่ได้อยู่หน้าจอ แต่การล่าเองได้เงินและของมากกว่า" if th else
                  "Use AFK when you are away; active hunting still earns more gold and loot.")},

        {"id": "settings", "ico": "codex",
         "t": "การตั้งค่าที่มีประโยชน์ & โค้ด" if th else "Useful settings & codes",
         "items": ([("ยาอัตโนมัติ", "Settings > Auto potions ดื่มยา HP/MP อัตโนมัติ ค่าเริ่มต้นที่ 50%"),
                    ("ช่องยาด่วน", "ยาอัตโนมัติใช้เฉพาะยาชนิดที่ผูกกับช่องยาด่วนเท่านั้น ยาขนาดอื่นในกระเป๋าจะไม่ถูกใช้ ตั้งค่าได้ทีละ 5%"),
                    ("ยา MP สำหรับ Mage", "Mage สาย INT ใช้ยา MP ราว 50–100 ขวดต่อชั่วโมง เช็กจำนวนยาบนแถบด่วนทุกครั้งก่อนออกล่า"),
                    ("ตัวกรองการเก็บของ", "Settings มีตัวกรองระดับความหายากของไอเทมที่จะเก็บอัตโนมัติ"),
                    ("โค้ด", "Settings > Code ใส่โค้ดรับของ โค้ดแจกตามอีเวนต์/Discord ใช้ได้ครั้งเดียวต่อตัวละคร (ยังไม่พบรายการโค้ดสาธารณะ)")] if th else
                   [("Auto potions", "Settings > Auto potions drinks HP/MP potions for you; thresholds default to 50%."),
                    ("Quick slots", "Auto potions only use the potion type bound to the quick slot; other sizes in your bag are ignored. Thresholds step in 5%."),
                    ("MP for mages", "An INT Mage burns roughly 50–100 MP potions an hour; check the quickbar counts before every trip out."),
                    ("Pick-up filter", "Settings has a rarity filter for which items you pick up."),
                    ("Redeem codes", "Settings > Code. Codes come from events/Discord and work once per character (no public code list found).")]),
         "tips": ("เปิดยาอัตโนมัติก่อนออกล่า และกรองของ Common ทิ้งเมื่อกระเป๋าเต็มเร็ว" if th else
                  "Turn on auto potions before hunting, and filter out Common items if your bag fills too fast.")},

        {"id": "quests", "ico": "quests",
         "t": "เควสต์ & กระดาน" if th else "Quests & boards",
         "items": ([("สมุดเควสต์", "กด L เปิดสมุดเควสต์ รับเควสต์ได้สูงสุด 10 อัน การยกเลิกต้องกดยืนยันอีกครั้ง ส่งเควสต์ที่เสร็จแล้วได้จากสมุดเลยตอนอยู่ในเมือง (ปุ่ม \"ส่งเควส\" มุมขวาล่าง)"),
                    ("กระดาน", "มีกระดานค่าหัว (Bounty) และกระดานเควสต์รายวัน (Daily) ในเมือง"),
                    ("รายวัน (ประจำวัน)", "รีเซ็ตตอนเที่ยงคืน ที่ Lv 69–72 ได้ประมาณ: Cull the Wilds (ฆ่า 60 ตัวที่เลเวลใกล้กัน ต่ำกว่าได้ไม่เกิน 8) ~161k XP, Elite Contract (อีลีท 2 ตัว) ~235k, Warlord's Head (ร่วมฆ่าบอส 1 ตัวที่ต่ำกว่าไม่เกิน 10 เลเวล) ~300k, Joint Patrol (ฆ่า 30 ตัวขณะอยู่ปาร์ตี้และมีเพื่อนอยู่แมพเดียวกัน) ~161k, Frenzied Hunt (Hunt Lv 8 ในการล่าครั้งเดียว) ~141–152k และ Stable Supplies"),
                    ("Warlord's Head", "ต้องตีโดนบอสเองถึงจะนับ เพื่อนในปาร์ตี้ที่ไม่ได้ตีบอสจะไม่ได้เครดิต"),
                    ("ค่าหัว (ล่าค่าหัว)", "ให้ EXP มหาศาลและเพิ่มตามเลเวลผู้เล่น ที่ Lv 69–72 เช่น Wailing Night (แบนชี Lv 45) ~182k, Boss Slayer (บอส 5 ตัว) ~131k, Harpy Season (Snow Harpy ที่ Wyvern Perch, Lv 57) ~303k, Hrimnir (ฮริมเนียร์ มังกรน้ำแข็ง Lv 68 บอสของมงกุฎแห่งเหมันต์) ~538k และ Bone Dragon"),
                    ("แท็บจดหมาย", "ของรางวัลยอดไลก์ (เช่น ไข่ Featherwing) ส่งมาที่แท็บ Mail ในสมุดเควสต์ บางครั้งต้องกดรับซ้ำ"),
                    ("รางวัลยอดไลก์", "เมื่อเกมถึงเป้ายอดไลก์ จะมีป๊อปอัปแจกของ (เช่น 1,000 ไลก์ → ไอเทม x6)")] if th else
                   [("Quest log", "Press L for the quest book. Up to 10 active quests; abandoning needs a second click. Finished quests are turned in straight from the book while you are in town (green \"Turn in\" button, bottom-right)."),
                    ("Boards", "Town has a bounty board and a daily quest board."),
                    ("Daily tab", "Resets at midnight. Rough rewards at Lv 69–72: Cull the Wilds (60 monsters near your level, up to 8 below) ~161k XP, Elite Contract (2 elites) ~235k, Warlord's Head (take part in killing 1 boss within 10 levels below) ~300k, Joint Patrol (30 monsters while in a party with a member on the same map) ~161k, Frenzied Hunt (reach Hunt Lv 8 in one hunt) ~141–152k, and Stable Supplies."),
                    ("Warlord's Head", "Only counts if you actually hit the boss; a party member who did no damage gets no credit."),
                    ("Bounties tab", "Huge EXP that scales with your level. At Lv 69–72: Wailing Night (Lv 45 banshees) ~182k, Boss Slayer (5 bosses) ~131k, Harpy Season (Snow Harpies at Wyvern Perch, Lv 57) ~303k, Hrimnir (Lv 68 frost dragon, a Crown of Winter boss) ~538k, and Bone Dragon."),
                    ("Mail tab", "Like-goal rewards (e.g. Featherwing Eggs) arrive in the quest book's Mail tab; a claim sometimes needs a second click."),
                    ("Like-goal rewards", "When the game hits a like goal, a popup hands out rewards (e.g. 1,000 likes → item x6).")]),
         "tips": ("รับเควสต์รายวันและค่าหัวทุกวันตอนอยู่ในเมือง ค่าหัวสูง ๆ ให้ EXP เท่ากับฟาร์มหลายชั่วโมง" if th else
                  "Pick up the dailies and bounties every day while in town; a high bounty is worth hours of farming."),
         "links": [("เควสต์" if th else "Quests", "../quests/")]},

        {"id": "class", "ico": "character", "art": "art-duel",
         "t": "เปลี่ยนอาชีพ (Lv 10)" if th else "Class change (Lv 10)",
         "items": ([("เควสต์", "ที่ Lv 10 ทำเควสต์ The Job Trial กับ Job Master"),
                    ("Job Master", "Warrior, Ranger, Mage, Acolyte อยู่ที่ Guild Hall ในเมือง")] if th else
                   [("Quest", "At Lv 10, take The Job Trial from a Job Master."),
                    ("Job Masters", "Warrior, Ranger, Mage and Acolyte masters stand in the Guild Hall.")]),
         "links": [("อาชีพ" if th else "Classes", "../classes/"), ("เลเวล" if th else "Levels", "../levels/")]},

        {"id": "stats", "ico": "character",
         "t": "แต้มสเตตัส & อุปกรณ์" if th else "Attributes & gear",
         "items": ([("Apply", "แต้มสเตตัสต้องกด Apply เพื่อยืนยัน ก่อนกดสามารถ Reset ได้"),
                    ("Equip best", "ปุ่ม \"Equip best\" ใส่อุปกรณ์ที่แรงที่สุดสำหรับอาชีพให้อัตโนมัติ"),
                    ("ม้วนรีเซ็ตสเตตัส", "ร้านค้าขาย ม้วนรีเซ็ตสเตตัส คืนแต้มสเตตัสทั้งหมด ใช้จากกระเป๋า (กดม้วน → \"ใช้\") ราคาเพิ่มตามเลเวล: 5,500 ตอนต้นเกม, 36,000 gold ที่ราว Lv 70 การเปลี่ยนอาชีพก็รีเซ็ตแต้มสเตตัสเช่นกัน"),
                    ("ขายยกกระเป๋า", "ในร้านค้า \"Select all shown\" แล้วกดขาย จะขายอุปกรณ์ทุกชิ้นที่แสดงตามตัวกรองตอนนั้น (รวม Rare/Epic) กด Equip best ก่อน")] if th else
                   [("Apply", "Attribute points must be confirmed with Apply; Reset is available until you apply."),
                    ("Equip best", "The \"Equip best\" button auto-equips the strongest gear for your class."),
                    ("Status Reset scroll", "The shop sells a Status Reset scroll that refunds every attribute point; use it from your bag (click it → Use). Its price rises with level: 5,500 early on, 36,000 gold around Lv 70. A class change also resets your attribute points."),
                    ("Bulk selling", "In the shop, \"Select all shown\" + Sell sells every piece of bag equipment the current filter shows (Rare/Epic included). Run Equip best first.")]),
         "tips": ("กด Equip best หลังกลับเมืองทุกครั้งที่ได้ของใหม่" if th else "Press Equip best every time you come back with new loot."),
         "links": [("สเตตัส & สูตร" if th else "Stats & formulas", "../stats/"), ("ไอเทม" if th else "Items", "../items/")]},

        {"id": "passives", "ico": "passive-tree",
         "t": "พาสซีฟ & Ascendancy" if th else "Passives & ascendancy",
         "items": ([("แต้มพาสซีฟ", "ได้ประมาณ 1 แต้มทุก ๆ ไม่กี่เลเวล (ที่ Lv 9 เกมแจ้งว่าแต้มถัดไปที่ Lv 16)"),
                    ("Ascendancy", "ได้ +2 แต้มที่ Lv 35/50/60/70 แต่ละโหนดใช้ 2 แต้ม เปิดที่ P → แท็บที่สอง ต้องต่อจากโหนดที่เรียนแล้ว ตัวอย่าง Elementalist: Fire +25%, Ice +25%, Elemental Echo (โอกาสร่ายซ้ำ 15%), Arcane Current (กระสุนนำวิถีทุก ๆ 100 MP ที่ใช้)"),
                    ("รีแต้ม", "ล้างโหนดละ 50,000 gold (หรือใช้ Orb of Regret) คลิกขวาที่โหนดที่เรียนแล้วเพื่อทำเครื่องหมาย ต้องถอดจากปลายสายเข้ามา")] if th else
                   [("Passive points", "Roughly 1 point every few levels (at Lv 9 the game showed the next point at Lv 16)."),
                    ("Ascendancy", "+2 ascendancy points at Lv 35, 50, 60 and 70; every ascendancy node costs 2. Open it with P → second tab; a node must connect to one you already learned. Elementalist examples: Fire +25%, Ice +25%, Elemental Echo (15% recast), Arcane Current (homing bolt per 100 MP spent)."),
                    ("Re-skill", "50,000 gold per node (or an Orb of Regret). Right-click a learned node to mark it; nodes come off from the branch end inward.")]),
         "tips": ("วางแผนใน Passive Tree Planner ก่อนลงแต้มจริง เพราะรีแต้มแพง" if th else "Plan in the Passive Tree Planner first; refunds are expensive."),
         "links": [("Passive Tree", "../tree/"), ("Ascendancy", "../ascendancy/")]},

        {"id": "skills", "ico": "inventory",
         "t": "ช่องสกิล" if th else "Skill slots",
         "items": ([("Q, E, G", "ใช้ได้ตั้งแต่ต้นเกม G คือสกิลเผ่า"),
                    ("R", "ปลดล็อกที่ Lv 65"), ("F", "ปลดล็อกที่ Lv 80")] if th else
                   [("Q, E, G", "Available early; G is your race skill."),
                    ("R", "Unlocks at Lv 65."), ("F", "Unlocks at Lv 80.")]),
         "links": [("สกิล" if th else "Skills", "../skills/"), ("เผ่า" if th else "Races", "../races/")]},

        {"id": "social", "ico": "party",
         "t": "ปาร์ตี้ & PvP" if th else "Party & PvP",
         "items": ([("โบนัสปาร์ตี้", f"เล่นเป็นปาร์ตี้ได้ EXP เพิ่ม (×{bonus}) ยิ่งคนเยอะยิ่งมาก ปาร์ตี้ 4 คนเคยเห็น ×2.45 แบ่งตามเลเวล"),
                    ("รีสตาร์ตเซิร์ฟเวอร์", "การรีสตาร์ต/อัปเดตเซิร์ฟเวอร์ทำให้ปาร์ตี้แตก ต้องชวนกันใหม่ (ปุ่มชวนขึ้นเมื่ออยู่แมพเดียวกัน)"),
                    ("War Mode", "จุดสีแดงบนมินิแมพคือผู้เล่นที่โจมตีคุณได้")] if th else
                   [("Party bonus", f"Partying grants bonus EXP (×{bonus}); bigger parties get more: a 4-player party showed ×2.45, split by level."),
                    ("Server restarts", "A server restart or update disbands parties, so re-invite (invite buttons appear when you are on the same map)."),
                    ("War Mode", "Red minimap dots are players who can hit you.")]),
         "tips": ("อยู่ใกล้เพื่อนร่วมปาร์ตี้เพื่อช่วยกันและรับโบนัส EXP" if th else "Stay close to your party to help each other and share the bonus."),
         "links": [("เลเวล & EXP" if th else "Levels & EXP", "../levels/")]},

        {"id": "endgame", "ico": "achievements",
         "t": "เส้นทางสู่ End-game" if th else "Road to the endgame",
         "items": ([("แมพสูงสุด", "แมพไปถึง Lv 430–490 (Duskhollow of Lost Things)"),
                    ("เรด", "The Lightless Realm (Lv ???)")] if th else
                   [("Highest map", "Maps go up to Lv 430–490 (Duskhollow of Lost Things)."),
                    ("Raid", "The Lightless Realm (Lv ???).")]),
         "links": [("แผนที่" if th else "Maps", "../maps/")]},
    ]


CSS = """<style>
.gd{display:grid;grid-template-columns:240px 1fr;gap:20px;align-items:start}
.gd-toc{position:sticky;top:80px}
.gd-toc ol{margin:0;padding:0;list-style:none;display:grid;gap:4px}
.gd-toc a{display:flex;gap:8px;align-items:center;padding:6px 8px;font-weight:700;color:var(--cream);text-decoration:none}
.gd-toc a:hover{background:var(--panel-3)}
.gd-sec{scroll-margin-top:80px;margin-bottom:20px;padding:14px 18px}
@media(max-width:600px){.gd-sec{padding:12px 12px}.gd-list li{grid-template-columns:1fr;gap:2px}}
.gd-sec .hd{display:flex;gap:12px;align-items:center}
.gd-sec .hd h2{margin:0}
.gd-art{width:100%;max-height:160px;object-fit:cover;image-rendering:pixelated;border:2px solid #000;margin:12px 0}
.gd-list{margin:12px 0 0;padding:0;list-style:none;display:grid;gap:8px}
.gd-list li{display:grid;grid-template-columns:150px 1fr;gap:10px}
.gd-list b{color:var(--gold)}
.gd-tip{margin-top:12px;padding:8px 12px}
.gd-ok{font-size:12px}
@media(max-width:760px){.gd{grid-template-columns:1fr}.gd-toc{position:static}.gd-list li{grid-template-columns:1fr;gap:2px}}
</style>"""


def register(S):
    S.register(KEY, "guide/", "quests", L["th"]["title"], L["en"]["title"], L["th"]["sub"], L["en"]["sub"], nav="world")


def build(lang, S):
    e = S.e
    t = L[lang]
    try:
        with open(os.path.join(S.ROOT, "data", "levels.json"), encoding="utf-8") as f:
            bonus = json.load(f).get("party_bonus", 1.38)
    except (OSError, ValueError):
        bonus = 1.38
    secs = _sections(lang, bonus)
    toc = "".join(f'<li><a href="#{s["id"]}">{S.icon(s["ico"], 2, 24)}{e(s["t"])}</a></li>' for s in secs)
    body_secs = ""
    for s in secs:
        art = (f'<img class="gd-art" src="../../assets/img/{s["art"]}-sm.webp" alt="" width="384" height="216" loading="lazy">'
               if s.get("art") and os.path.exists(os.path.join(S.ROOT, "assets", "img", s["art"] + "-sm.webp")) else "")
        items = "".join(f'<li><b>{e(a)}</b><span>{e(b)}</span></li>' for a, b in s["items"])
        tip = f'<div class="tip-frame gd-tip"><b>{e(t["tips"])}:</b> {e(s["tips"])}</div>' if s.get("tips") else ""
        links = ("<div class=\"tags\" style=\"margin-top:12px\">" + "".join(f'<a class="tag gold" href="{h}">{e(lb)}</a>' for lb, h in s["links"]) + "</div>") if s.get("links") else ""
        body_secs += (f'<section class="gd-sec card" id="{s["id"]}"><div class="hd">{S.icon(s["ico"], 2, 40)}<h2>{e(s["t"])}</h2>'
                      f'<span class="tag gd-ok">✔ {e(t["verified"])}</span></div>{art}<ul class="gd-list">{items}</ul>{tip}{links}</section>')
        S.SEARCH[lang].append([s["t"], t["title"], f'guide/#{s["id"]}', s["ico"]])
    S.SEARCH[lang].append([t["title"], t["sub"], "guide/", "quests"])
    body = (S.phead(lang, KEY, t["title"], e(t["intro"]), 2, "art-glider", ico="quests")
            + f'<div class="wrap page"><div class="gd"><nav class="gd-toc win" aria-label="{e(t["toc"])}"><h2 style="margin:0 0 8px">{e(t["toc"])}</h2><ol>{toc}</ol></nav>'
            + f'<div>{body_secs}</div></div></div>')
    S.write(lang, KEY, S.layout(lang, KEY, t["title"], t["desc"], body, 2, crumbs=S.crumbs(lang, (t["title"], S.url(lang, KEY))), head_extra=CSS))
