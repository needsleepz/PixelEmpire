/* UI strings. Game data keeps its English names; Thai names are added in data files as *_th when known. */
window.I18N = {
  th: {
    search_ph: 'ค้นหา โหนด เผ่า สกิล…  ( / )',
    nav_home: 'หน้าแรก', nav_tree: 'Passive Tree', nav_asc: 'Ascendancy', nav_races: 'เผ่า', nav_classes: 'อาชีพ',
    nav_stats: 'สเตตัส & สูตร', nav_sim: 'ตัวจำลอง Build', nav_ach: 'ความสำเร็จ', nav_maps: 'แผนที่ & มอนสเตอร์',
    nav_runes: 'รูน', nav_items: 'ไอเทม & ร้านค้า', nav_pets: 'สัตว์เลี้ยง', nav_levels: 'เลเวล & EXP', nav_quests: 'เควสต์', nav_about: 'เกี่ยวกับโปรเจกต์',
    sec_reference: 'ข้อมูลเกม', sec_tools: 'เครื่องมือ', sec_world: 'โลก',
    hero_title: 'วิกิ & เครื่องมือวางแผน Build', hero_sub: 'ข้อมูลทุกอย่างของ Pixel Empire ในที่เดียว — Passive Tree แบบโต้ตอบได้, Ascendancy, เผ่า, ตัวจำลองสเตตัส และอีกมาก',
    open_tree: 'เปิด Passive Tree', open_sim: 'ลองจำลอง Build',
    points_used: 'แต้มที่ใช้', reset: 'รีเซ็ต', share: 'คัดลอกลิงก์', copied: 'คัดลอกแล้ว!', fit: 'พอดีจอ',
    summary: 'สรุปค่าที่ได้', none_yet: 'ยังไม่ได้เลือกโหนด — คลิกโหนดที่ต่อจากจุดกลางเพื่อเริ่ม',
    legend_small: 'โหนดเล็ก', legend_notable: 'Notable', legend_keystone: 'Keystone', legend_master: 'Master', legend_socket: 'ช่องรูน', legend_gate: 'Gate',
    must_connect: 'ต้องต่อจากโหนดที่เรียนแล้ว', click_learn: 'คลิกเพื่อเรียน', click_unlearn: 'คลิกเพื่อยกเลิก (ต้องไม่ตัดเส้นทาง)',
    filter: 'กรอง', all: 'ทั้งหมด', rarity: 'ความหายาก', odds: 'โอกาสสุ่ม', passive: 'พาสซีฟ', race_skill: 'สกิลเผ่า',
    data_note: 'ข้อมูลเก็บจากในเกมโดยตรง (เวอร์ชันปัจจุบัน) หากพบข้อผิดพลาด แจ้งได้ที่ GitHub',
    level: 'เลเวล', reward: 'รางวัล', requirement: 'เงื่อนไข', found: 'ค้นพบแล้ว', locked: 'ยังไม่ปลดล็อก',
    nodes: 'โหนด', search_none: 'ไม่พบผลลัพธ์', coming: 'กำลังเก็บข้อมูล — จะอัปเดตเร็วๆ นี้',
  },
  en: {
    search_ph: 'Search nodes, races, skills…  ( / )',
    nav_home: 'Home', nav_tree: 'Passive Tree', nav_asc: 'Ascendancy', nav_races: 'Races', nav_classes: 'Classes',
    nav_stats: 'Stats & Formulas', nav_sim: 'Build Simulator', nav_ach: 'Achievements', nav_maps: 'Maps & Monsters',
    nav_runes: 'Runes', nav_items: 'Items & Shops', nav_pets: 'Pets', nav_levels: 'Levels & EXP', nav_quests: 'Quests', nav_about: 'About',
    sec_reference: 'Reference', sec_tools: 'Tools', sec_world: 'World',
    hero_title: 'Wiki & Build Planner', hero_sub: 'Everything about Pixel Empire in one place — interactive Passive Tree, Ascendancy, races, a stat simulator and more.',
    open_tree: 'Open Passive Tree', open_sim: 'Try the Build Simulator',
    points_used: 'Points used', reset: 'Reset', share: 'Copy link', copied: 'Copied!', fit: 'Fit',
    summary: 'Totals', none_yet: 'No nodes allocated — click a node next to the centre to start.',
    legend_small: 'Small', legend_notable: 'Notable', legend_keystone: 'Keystone', legend_master: 'Master', legend_socket: 'Rune socket', legend_gate: 'Gate',
    must_connect: 'Must connect to a learned node', click_learn: 'Click to learn', click_unlearn: 'Click to unlearn (must not break a path)',
    filter: 'Filter', all: 'All', rarity: 'Rarity', odds: 'Roll odds', passive: 'Passive', race_skill: 'Race skill',
    data_note: 'Data captured directly from the game (current version). Found a mistake? Report it on GitHub.',
    level: 'Level', reward: 'Reward', requirement: 'Requirement', found: 'Found', locked: 'Locked',
    nodes: 'nodes', search_none: 'No results', coming: 'Data collection in progress — coming soon',
  },
};
window.t = (k) => (window.I18N[window.LANG] || window.I18N.en)[k] || window.I18N.en[k] || k;

