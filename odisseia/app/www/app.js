/* OdisseIA · a tela (JavaScript puro, sem build). Os filmes, as séries e os jogos da casa: Agora (o que a casa está
   vendo, os episódios e os jogos que vão sair e o que quer ver ou jogar), Mídias (o telaBuscar, na rota /buscar), o + (procura no TMDB e no IGDB),
   Vistos e Mais (Categorias, Configurações e Sobre).
   Ações por data-a; tudo vem de /api/estado e as mudanças voltam pelo /api/titulo. */
(function () {
  'use strict';
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);
  const IC = {
  activity: '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>',
  blocks: '<path d="M10 22V7a1 1 0 0 0-1-1H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-5a1 1 0 0 0-1-1H2"/><rect x="14" y="2" width="8" height="8" rx="1"/>',
  relatorio: '<rect width="8" height="4" x="8" y="2" rx="1" ry="1"/><path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/><path d="M12 11h4"/><path d="M12 16h4"/><path d="M8 11h.01"/><path d="M8 16h.01"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    // 0.61.0: a Ordem dos cartões (os desenhos do ResolvIA)
    'grip-vertical': '<circle cx="9" cy="12" r="1"/><circle cx="9" cy="5" r="1"/><circle cx="9" cy="19" r="1"/><circle cx="15" cy="12" r="1"/><circle cx="15" cy="5" r="1"/><circle cx="15" cy="19" r="1"/>',
    'sliders-horizontal': '<line x1="21" x2="14" y1="4" y2="4"/><line x1="10" x2="3" y1="4" y2="4"/><line x1="21" x2="12" y1="12" y2="12"/><line x1="8" x2="3" y1="12" y2="12"/><line x1="21" x2="16" y1="20" y2="20"/><line x1="12" x2="3" y1="20" y2="20"/><line x1="14" x2="14" y1="2" y2="6"/><line x1="8" x2="8" y1="10" y2="14"/><line x1="16" x2="16" y1="18" y2="22"/>',
    'rotate-ccw': '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
    // 0.87.0: o Novidades da versão (o Sobre) e o Criar backup sozinho (Dados)
    megaphone: '<path d="m3 11 18-5v12L3 14v-3z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/>',
    'calendar-clock': '<path d="M16 14v2.2l1.6 1"/><path d="M16 2v3"/><path d="M21 7.338V5a2 2 0 00-2-2H5a2 2 0 00-2 2v14a2 2 0 002 2h2.338"/><path d="M3 9h5.859"/><path d="M8 2v3"/><circle cx="16" cy="16" r="6"/>',
    archive: '<rect width="20" height="5" x="2" y="3" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8"/><path d="M10 12h4"/>',
    flag: '<path d="M4 22V4a1 1 0 0 1 .4-.8A6 6 0 0 1 8 2c3 0 5 2 7.333 2q2 0 3.067-.8A1 1 0 0 1 20 4v10a1 1 0 0 1-.4.8A6 6 0 0 1 16 16c-3 0-5-2-8-2a6 6 0 0 0-4 1.528"/>',
    'archive-restore': '<rect width="20" height="5" x="2" y="3" rx="1"/><path d="M4 8v11a2 2 0 0 0 2 2h2"/><path d="M20 8v11a2 2 0 0 1-2 2h-2"/><path d="m9 15 3-3 3 3"/><path d="M12 12v9"/>',
    gauge: '<path d="m12 14 4-4"/><path d="M3.34 19a10 10 0 1 1 17.32 0"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    tabela: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M3 15h18M9 9v12M15 9v12"/>',
    ordenar: '<path d="m21 16-4 4-4-4"/><path d="M17 20V4"/><path d="m3 8 4-4 4 4"/><path d="M7 4v16"/>',
    'arrow-up': '<path d="m5 12 7-7 7 7"/><path d="M12 19V5"/>',
    'arrow-down': '<path d="M12 5v14"/><path d="m19 12-7 7-7-7"/>',
    mais: '<circle cx="12" cy="12" r="1.6" fill="currentColor"/><circle cx="19" cy="12" r="1.6" fill="currentColor"/><circle cx="5" cy="12" r="1.6" fill="currentColor"/>',
    film: '<rect x="3" y="3" width="18" height="18" rx="2"/><path d="M7 3v18M17 3v18M3 7.5h4M3 12h18M3 16.5h4M17 7.5h4M17 16.5h4"/>',
    tv: '<rect x="2" y="7" width="20" height="15" rx="2"/><path d="m17 2-5 5-5-5"/>',
    play: '<path d="M7 4.5v15a1 1 0 0 0 1.5.9l12-7.5a1 1 0 0 0 0-1.8l-12-7.5A1 1 0 0 0 7 4.5z"/>',
    skip: '<path d="M5 4.5v15l11-7.5z"/><path d="M19 5v14"/>',
    bookmark: '<path d="M19 21l-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/>',
    visto: '<circle cx="12" cy="12" r="9"/><path d="m8 12 3 3 5-6"/>',
    ban: '<circle cx="12" cy="12" r="9"/><path d="m5.6 5.6 12.8 12.8"/>',
    calendar: '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18"/>',
    star: '<path d="M12 2.5l2.9 6 6.6.9-4.8 4.6 1.2 6.5L12 17.4l-5.9 3.1 1.2-6.5L2.5 9.4l6.6-.9z"/>',
    user: '<path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/>',
    camera: '<path d="M14.5 4h-5L7 7H4a2 2 0 0 0-2 2v9a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V9a2 2 0 0 0-2-2h-3z"/><circle cx="12" cy="13" r="3"/>',
    baby: '<path d="M10 16c.5.3 1.2.5 2 .5s1.5-.2 2-.5"/><path d="M15 12h.01"/><path d="M19.38 6.813A9 9 0 0 1 20.8 10.2a2 2 0 0 1 0 3.6 9 9 0 0 1-17.6 0 2 2 0 0 1 0-3.6A9 9 0 0 1 12 3c2 0 3.5 1.1 3.5 2.5s-.9 2.5-2 2.5c-.8 0-1.5-.4-1.5-1"/><path d="M9 12h.01"/>',
    users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/>',
    check: '<path d="M20 6 9 17l-5-5"/>',
    x: '<path d="M18 6 6 18M6 6l12 12"/>',
    trash: '<path d="M3 6h18M8 6V4h8v2M19 6l-1 14H6L5 6"/>',
    refresh: '<path d="M21 12a9 9 0 0 1-15.5 6.2L3 16M3 12A9 9 0 0 1 18.5 5.8L21 8"/><path d="M21 3v5h-5M3 21v-5h5"/>',
    gear: '<path d="M12.22 2h-.44a2 2 0 0 0-2 2v.18a2 2 0 0 1-1 1.73l-.43.25a2 2 0 0 1-2 0l-.15-.08a2 2 0 0 0-2.73.73l-.22.38a2 2 0 0 0 .73 2.73l.15.1a2 2 0 0 1 1 1.72v.51a2 2 0 0 1-1 1.74l-.15.09a2 2 0 0 0-.73 2.73l.22.38a2 2 0 0 0 2.73.73l.15-.08a2 2 0 0 1 2 0l.43.25a2 2 0 0 1 1 1.73V20a2 2 0 0 0 2 2h.44a2 2 0 0 0 2-2v-.18a2 2 0 0 1 1-1.73l.43-.25a2 2 0 0 1 2 0l.15.08a2 2 0 0 0 2.73-.73l.22-.39a2 2 0 0 0-.73-2.73l-.15-.08a2 2 0 0 1-1-1.74v-.5a2 2 0 0 1 1-1.74l.15-.09a2 2 0 0 0 .73-2.73l-.22-.38a2 2 0 0 0-2.73-.73l-.15.08a2 2 0 0 1-2 0l-.43-.25a2 2 0 0 1-1-1.73V4a2 2 0 0 0-2-2z"/><circle cx="12" cy="12" r="3"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 16v-4M12 8h.01"/>',
    layers: '<path d="m12 2 10 5-10 5L2 7l10-5Z"/><path d="m2 17 10 5 10-5M2 12l10 5 10-5"/>',
    key: '<circle cx="7.5" cy="15.5" r="4.5"/><path d="m10.7 12.3 9.8-9.8M17 6l3 3M14.5 8.5l2 2"/>',
    database: '<ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M3 5V19A9 3 0 0 0 21 19V5"/><path d="M3 12A9 3 0 0 0 21 12"/>',
    baixar: '<path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/>',
    subir: '<path d="M12 3v12"/><path d="m17 8-5-5-5 5"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>',
    arquivo: '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>',
    palette: '<circle cx="13.5" cy="6.5" r=".5" fill="currentColor"/><circle cx="17.5" cy="10.5" r=".5" fill="currentColor"/><circle cx="8.5" cy="7.5" r=".5" fill="currentColor"/><circle cx="6.5" cy="12.5" r=".5" fill="currentColor"/><path d="M12 2C6.5 2 2 6.5 2 12s4.5 10 10 10c.926 0 1.648-.746 1.648-1.688 0-.437-.18-.835-.437-1.125-.29-.289-.438-.652-.438-1.125a1.64 1.64 0 0 1 1.668-1.668h1.996c3.051 0 5.555-2.503 5.555-5.554C21.965 6.012 17.461 2 12 2z"/>',
    contrast: '<circle cx="12" cy="12" r="10"/><path d="M12 18a6 6 0 0 0 0-12v12z"/>',
    sun: '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.93 4.93l1.41 1.41M17.66 17.66l1.41 1.41M2 12h2M20 12h2M6.34 17.66l-1.41 1.41M19.07 4.93l-1.41 1.41"/>',
    moon: '<path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/>',
    phone: '<rect width="14" height="20" x="5" y="2" rx="2"/><path d="M12 18h.01"/>',
    toggle: '<rect x="2" y="6" width="20" height="12" rx="6"/><circle cx="16" cy="12" r="3"/>',
    chev: '<path d="m9 18 6-6-6-6"/>',
    sparkles: '<path d="M11.017 2.814a1 1 0 0 1 1.966 0l1.051 5.558a2 2 0 0 0 1.594 1.594l5.558 1.051a1 1 0 0 1 0 1.966l-5.558 1.051a2 2 0 0 0-1.594 1.594l-1.051 5.558a1 1 0 0 1-1.966 0l-1.051-5.558a2 2 0 0 0-1.594-1.594l-5.558-1.051a1 1 0 0 1 0-1.966l5.558-1.051a2 2 0 0 0 1.594-1.594z"/><path d="M20 2v4"/><path d="M22 4h-4"/><circle cx="4" cy="20" r="2"/>',
    back: '<path d="m15 18-6-6 6-6"/>',
    'external-link': '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
    zap: '<path d="M13 2 3 14h9l-1 8 10-12h-9l1-8z"/>',
    gift: '<rect x="3" y="8" width="18" height="4" rx="1"/><path d="M12 8v13"/><path d="M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"/><path d="M7.5 8a2.5 2.5 0 0 1 0-5C9.5 3 11 5 12 8c1-3 2.5-5 4.5-5a2.5 2.5 0 0 1 0 5"/>',
    midias: '<path d="M10 7.75a.75.75 0 0 1 1.142-.638l3.664 2.249a.75.75 0 0 1 0 1.278l-3.664 2.25a.75.75 0 0 1-1.142-.64z"/><path d="M12 17v4"/><path d="M8 21h8"/><rect x="2" y="3" width="20" height="14" rx="2"/>',
    library: '<path d="m16 6 4 14"/><path d="M12 6v14"/><path d="M8 8v12"/><path d="M4 4v16"/>',
    percent: '<path d="M19 5 5 19"/><circle cx="6.5" cy="6.5" r="2.5"/><circle cx="17.5" cy="17.5" r="2.5"/>',
    chat: '<path d="M2.992 16.342a2 2 0 0 1 .094 1.167l-1.065 3.29a1 1 0 0 0 1.236 1.168l3.413-.998a2 2 0 0 1 1.099.092 10 10 0 1 0-4.777-4.719"/>',
    mic: '<rect x="9" y="2.5" width="6" height="12" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3.5"/>',
    send: '<path d="m21.5 2.5-9 19-2.5-8.5L1.5 10z"/><path d="m21.5 2.5-11.5 10.5"/>',
    chart: '<path d="M3 3v16a2 2 0 0 0 2 2h16"/><path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>',
    hourglass: '<path d="M5 22h14M5 2h14"/><path d="M17 22v-4.2a2 2 0 0 0-.6-1.4L12 12l-4.4 4.4a2 2 0 0 0-.6 1.4V22"/><path d="M7 2v4.2a2 2 0 0 0 .6 1.4L12 12l4.4-4.4a2 2 0 0 0 .6-1.4V2"/>',
    'calendar-days': '<rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18M8 14h.01M12 14h.01M16 14h.01M8 18h.01M12 18h.01"/>',
    'list-checks': '<path d="M13 5h8M13 12h8M13 19h8"/><path d="m3 17 2 2 4-4M3 7l2 2 4-4"/>',
    wallet: '<path d="M4 7h14a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H5a1 1 0 0 1-1-1V7Z"/><path d="M4 7V6a2 2 0 0 1 2-2h10"/><circle cx="16" cy="13.5" r="1.3"/>',
    package: '<path d="M11 21.7a2 2 0 0 0 2 0l7-4A2 2 0 0 0 21 16V8a2 2 0 0 0-1-1.7l-7-4a2 2 0 0 0-2 0l-7 4A2 2 0 0 0 3 8v8a2 2 0 0 0 1 1.7z"/><path d="M12 22V12M3.3 7 12 12l8.7-5"/>',
    receipt: '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/><path d="M8 8h8M8 12h8M8 16h5"/>',
    'book-open': '<path d="M12 7v14"/><path d="M3 18a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1h5a4 4 0 0 1 4 4 4 4 0 0 1 4-4h5a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1h-6a3 3 0 0 0-3 3 3 3 0 0 0-3-3z"/>',
    'panel-left-close': '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/><path d="m16 15-3-3 3-3"/>',
    'panel-left-open': '<rect width="18" height="18" x="3" y="3" rx="2"/><path d="M9 3v18"/><path d="m14 9 3 3-3 3"/>',
    sliders: '<path d="M10 5H3"/><path d="M12 19H3"/><path d="M14 3v4"/><path d="M16 17v4"/><path d="M21 12h-9"/><path d="M21 19h-5"/><path d="M21 5h-7"/><path d="M8 10v4"/><path d="M8 12H3"/>',
    ajustes: '<path d="M4 7h10M18 7h2M4 17h4M12 17h8"/><circle cx="16" cy="7" r="2"/><circle cx="10" cy="17" r="2"/>',
    nota: '<path d="M12 20h9"/><path d="M16.4 3.6a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
    texto: '<path d="M4 6h16M4 12h16M4 18h10"/>',
    list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    tag: '<path d="M12.6 2.6A2 2 0 0 0 11.2 2H4a2 2 0 0 0-2 2v7.2a2 2 0 0 0 .6 1.4l8.7 8.7a2.4 2.4 0 0 0 3.4 0l6.6-6.6a2.4 2.4 0 0 0 0-3.4z"/><circle cx="7.5" cy="7.5" r=".5" fill="currentColor"/>',
    globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    image: '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    'clipboard-paste': '<path d="M11 14h10"/><path d="M16 4h2a2 2 0 0 1 2 2v1.344"/><path d="m17 18 4-4-4-4"/><path d="M8 4H6a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h12a2 2 0 0 0 1.793-1.113"/><rect x="8" y="2" width="8" height="4" rx="1"/>',
    'scan-text': '<path d="M3 7V5a2 2 0 0 1 2-2h2"/><path d="M17 3h2a2 2 0 0 1 2 2v2"/><path d="M21 17v2a2 2 0 0 1-2 2h-2"/><path d="M7 21H5a2 2 0 0 1-2-2v-2"/><path d="M7 8h8"/><path d="M7 12h10"/><path d="M7 16h6"/>',
    igual: '<path d="M5 9h14M5 15h14"/>',
    hand: '<path d="M18 11V6a2 2 0 0 0-4 0M14 10V4a2 2 0 0 0-4 0v2M10 10.5V6a2 2 0 0 0-4 0v8"/><path d="M18 8a2 2 0 1 1 4 0v6a8 8 0 0 1-8 8h-2c-2.8 0-4.5-.86-5.99-2.34l-3.6-3.6a2 2 0 0 1 2.83-2.82L7 15"/>',
    clip: '<path d="m21.4 11.1-9.2 9.2a6 6 0 0 1-8.5-8.5l8.6-8.6a4 4 0 1 1 5.7 5.7l-8.6 8.6a2 2 0 0 1-2.8-2.8l8-8"/>',
    ticket: '<path d="M2 9a3 3 0 0 1 0 6v2a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2v-2a3 3 0 0 1 0-6V7a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2Z"/><path d="M13 5v2M13 17v2M13 11v2"/>',
    dices: '<rect width="12" height="12" x="2" y="10" rx="2" ry="2"/><path d="m17.92 14 3.5-3.5a2.24 2.24 0 0 0 0-3l-5-4.92a2.24 2.24 0 0 0-3 0L10 6"/><path d="M6 18h.01M10 14h.01M15 6h.01M18 9h.01"/>',
    alert: '<path d="M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z"/><path d="M12 9v4M12 17h.01"/>',
    gamepad: '<path d="M6 11h4M8 9v4M15 12h.01M18 10h.01"/><path d="M17.32 5H6.68a4 4 0 0 0-3.98 3.59C2.6 9.42 2 14.46 2 16a3 3 0 0 0 3 3c1 0 1.5-.5 2-1l1.41-1.41A2 2 0 0 1 9.83 16h4.34a2 2 0 0 1 1.41.59L17 18c.5.5 1 1 2 1a3 3 0 0 0 3-3c0-1.55-.6-6.58-.7-7.26A4 4 0 0 0 17.32 5z"/>',
  };
  const ic = (n, cls = 'ic') => `<svg class="${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${IC[n] || ''}</svg>`;
  const guardada = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
  const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* sem armazenamento: só nesta vez */ } };
  // 0.74.0: na primeira vez, o Filtros, o Agrupar por e o Ver como começam abertos no computador e fechados no celular, com o
  // escolhido ao lado do nome (a lista já aparece na primeira tela); depois, vale o que o aparelho lembra
  // os filtros, só de 1200 px para cima: no notebook estreito eles tomam quatro fileiras, e nenhum título aparecia
  const telaLarga = () => matchMedia('(min-width: 1200px)').matches;
  const filtrosAbertos = k => { const v = guardada(k); return v === 'aberto' || (v !== 'fechado' && telaLarga()); };
  const dobraFechada = k => { const v = guardada(k); return v === '1' || (v == null && !(k === 'odisseia-ordenar-fechado' ? telaLarga() : comLado())); };
  const lerJSON = (k, padrao) => { try { return JSON.parse(guardada(k) || '') || padrao; } catch (e) { return padrao; } };

  /* 0.31.0 (o contrato «Adicionar pelo CorrerIA»; o dono, no CorrerIA: "não queria escrever as telas do zero no correria
     para inserir, ele deveria abrir a tela do próprio app"): com ?novo=<tipo>&janela=1, a página é só a janela do + (o
     Adicionar, já no tipo), dentro de um quadro do CorrerIA, que põe a moldura e cuida do Voltar. Os avisos vão para a
     página em volta ({novo: pronto | salvo | fechou, tipo}); a ordem {novo: fechar} é o X. */
  const PARAMS = new URLSearchParams(location.search);
  const JANELA = PARAMS.get('janela') === '1' && PARAMS.has('novo') ? { tipo: PARAMS.get('novo'), aberta: false, fim: false, criado: null } : null;
  // Nesse modo, nenhuma entrada no histórico do navegador (quem cuida do Voltar é o CorrerIA): as do app e as das caixas
  // de seleção (o selectsheet.js) vão para uma pilha na memória, e o voltar delas (o X, o Esc, o código lido) chega como o
  // popstate de sempre, depois, como no navegador
  if (JANELA) {
    const H = window.history, pilha = [H.state], at = { i: 0 };
    const andar = n => setTimeout(() => {
      const j = Math.max(0, Math.min(pilha.length - 1, at.i + n));
      if (j === at.i) return;
      at.i = j;
      window.dispatchEvent(new PopStateEvent('popstate', { state: pilha[j] }));
    }, 0);
    Object.defineProperty(H, 'state', { configurable: true, get: () => pilha[at.i] });
    H.pushState = s => { pilha.splice(at.i + 1, pilha.length, s); at.i++; };
    H.replaceState = s => { pilha[at.i] = s; };
    H.back = () => andar(-1);
    H.forward = () => andar(1);
    H.go = n => andar(n);  // o app sempre diz o passo
    document.documentElement.classList.add('janela');
  }
  // os avisos só para a página em volta, na mesma origem
  function avisar(novo, extra) {
    if (window.parent !== window) window.parent.postMessage(Object.assign({ novo, tipo: JANELA.tipo }, extra), location.origin);
  }

  // 0.3.0 (o dono: "pode tirar a opção de vendo, só vou controlar visto e quero ver")
  const SIT = { quero: ['Quero ver', 'bookmark'], visto: ['Visto', 'visto'] };
  const TIPO = { filme: ['Filme', 'film'], serie: ['Série', 'tv'], jogo: ['Jogo', 'gamepad'], livro: ['Livro', 'book-open'], colecao: ['Coleção de filmes', 'layers'], colecao_jogos: ['Coleção de jogos', 'layers'] };
  const NOMES = { filme: 'Filmes', serie: 'Séries', jogo: 'Jogos', livro: 'Livros' };
  const IC_TIPO = { filme: 'film', serie: 'tv', jogo: 'gamepad', livro: 'book-open' };
  const ehTV = k => k === 'filme' || k === 'serie';
  // 0.4.0 (o dono: "cadê os jogos?"): num jogo, as mesmas duas situações com os nomes de jogo
  const ehJogo = r => r.tipo === 'jogo' || r.tipo === 'colecao_jogos';
  // 0.50.0: um livro vem da Open Library (ol), do Google Books (gb) ou só do ISBN (a BrasilAPI)
  const ref = r => ehJogo(r) ? r.igdb : r.tipo === 'livro' ? r.ol || (r.gb ? 'gb:' + r.gb : r.isbn ? 'isbn:' + r.isbn : 0) : r.tmdb;
  // 0.16.0 (o dono: "Ótima ideia controlar os livros também"): num livro, Quero ler e Lido
  const sitN = (tipo, k) => tipo === 'jogo' || tipo === 'colecao_jogos' ? { quero: 'Quero jogar', visto: 'Jogado' }[k] : tipo === 'livro' ? { quero: 'Quero ler', visto: 'Lido' }[k] : SIT[k][0];
  // 0.74.0: a situação de vários tipos juntos (o Filtros e a barra lateral): o nome que serve para todos (Quero ver, Vistos)
  // ou, com tipos de nomes diferentes, Quero e Concluídos
  const VARIOS = { jogo: 'Jogados', livro: 'Lidos' };
  const nomeSit = (k, tipos) => { const n = [...new Set(tipos.map(t => k === 'quero' ? sitN(t, k) : VARIOS[t] || 'Vistos'))]; return n.length === 1 ? n[0] : k === 'quero' ? 'Quero' : 'Concluídos'; };
  const ABAS = [['integracoes', 'Integrações', 'blocks'], ['dados', 'Dados', 'archive'], ['aparencia', 'Aparência', 'palette'], ['opcoes', 'Opções', 'toggle']];
  // 0.49.0: o período dos Gráficos e do Relatório (o aparelho lembra; 0.75.0: no Outro, também o De e o Até)
  function G_PER0() {
    const v = guardada('odisseia-g-periodo'), d = lerJSON('odisseia-g-datas', {}), boa = x => /^\d{4}-\d{2}-\d{2}$/.test(x || '');
    if (v === 'outro' && boa(d.de) && boa(d.ate)) return { periodo: v, de: d.de, ate: d.ate };
    return { periodo: ['mes', 'mes-passado', '90d', 'ano', '12m'].includes(v) ? v : 'tudo', de: '', ate: '' };
  }
  const S = {
    e: null, tela: 'agora', aba: guardada('odisseia-aba') || 'integracoes', tema: guardada('odisseia-tema') || 'auto',
    folha: null, folhas: [], col: null, hist: guardada('odisseia-vistos') || 'filme', vcat: lerJSON('odisseia-vistos-cat', {}), sel: null, lote: null, catf: null, busca: Object.assign({ texto: '', tipo: '', situacao: '', quem: '', categoria: '', agora: '', ate: '' }, lerJSON('odisseia-busca', {})),
    vtexto: '', abertos: new Set(),  // 0.74.0: o Procurar dos Concluídos e os cartões abertos no Ver mais
    add: { q: '', tipo: '', res: null, erro: '', buscando: false, lista: 'alta', listas: {} }, aband: false, tempEsc: {}, conf: '', dados: null, trocarChave: false,
    gr: Object.assign(G_PER0(), { cal: null, tipo: '', dados: null, qs: '', rev: -1, lendo: false, erro: '' }),  // 0.49.0: os Gráficos e o Relatório; cal: o mês aberto do De ou do Até
    nov: null, novErro: '', novPedindo: false, novBusca: null, novSujo: false, novP: null, novPPedindo: false, novTimer: 0,  // 0.52.0: as Novidades dos jogos
    novas: {}, novLidas: new Set(),  // 0.75.0: as novidades por ler de cada jogo e as da ficha que acabou de abrir
    bib: null, bibErro: '', bibPedindo: false, bibLoja: '', bibMovendo: false, pre: null, prePedindo: false, lojaTimer: 0, trocarITAD: false,  // 0.54.0
    cada: {},  // 0.75.0: o Outro aberto do Conferir a cada (nov_cada, pre_cada), com o que a pessoa escreveu
    ass: { r: null, id: '', fonte: 'netflix', texto: '', quem: [], lendo: false, erro: '', aba: '', g: {}, certos: true, marcas: {}, timer: 0, pedindo: false },  // 0.90.0: Importar o que já vi
    ia: null, conv: null, ch: { texto: '', anexos: [], enviando: false, fala: '', rolar: false, rapidas: false, editando: null }, mem: null, uso: null,
  };
  // 0.74.0: sem rede, o navegador responde em inglês («Failed to fetch»); a frase da família, num lugar só. 0.75.2: o app
  // reiniciando e a sessão que acabou chegam numa página do Home Assistant, e não em JSON: cada um diz o que houve (antes,
  // «Erro 502», ou a tela quebrava com a página no lugar dos dados)
  const FORA_DO_AR = { rede: 'Sem conexão com o Home Assistant. Tente de novo.', app: 'O OdisseIA não respondeu. Espere um pouco e tente de novo.',
    sessao: 'A sessão do Home Assistant expirou. Recarregue a página.' };
  const foraDoAr = k => Object.assign(new Error(FORA_DO_AR[k]), { semRede: true });
  const daRede = txt => Object.values(FORA_DO_AR).includes(txt);
  const pedir = (rota, op) => fetch('api/' + rota, op).catch(() => { throw foraDoAr('rede'); }).then(ok);
  const api = {
    get: rota => pedir(rota, { cache: 'no-store' }),
    post: (rota, corpo) => pedir(rota, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(corpo || {}) }),
  };
  async function ok(r) {
    let j = null;
    try { j = await r.json(); } catch (e) { /* uma página, e não os dados */ }
    if (!j) throw foraDoAr(r.status === 401 || r.status === 403 ? 'sessao' : 'app');
    if (!r.ok) throw new Error(j.erro || `Erro ${r.status}`);
    return j;
  }
  // acao: {rotulo, fazer} (o Desfazer, como nos outros apps)
  function toast(t, acao) {
    const el = $('#toast');
    el.innerHTML = `<span class="toast-t">${esc(t)}</span>${acao ? `<button type="button" class="toast-a">${ic('back', 'ic-s')}${esc(acao.rotulo)}</button>` : ''}`;
    el.classList.toggle('com-acao', !!acao);
    el.classList.add('on');
    clearTimeout(toast.t);
    const fechar = () => el.classList.remove('on', 'com-acao');
    if (acao) el.querySelector('.toast-a').onclick = () => { clearTimeout(toast.t); fechar(); acao.fazer(); };
    toast.t = setTimeout(fechar, acao ? 6000 : Math.min(9000, Math.max(2600, String(t).length * 55)));
  }

  /* ---------- tema e cor (como nos outros apps) */
  function temaHA() {
    try {
      const w = JANELA ? window.top : window.parent;  // 0.31.0: na janela do CorrerIA, o Home Assistant é a página do alto
      if (w && w !== window) {
        const ha = w.document.querySelector('home-assistant');
        const dm = ha && ha.hass && ha.hass.themes && ha.hass.themes.darkMode;
        if (typeof dm === 'boolean') return dm ? 'dark' : 'light';
      }
    } catch (e) { /* fora do Home Assistant */ }
    return window.matchMedia && matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark';
  }
  /* 0.77.0 (o combinado dos 8 apps; o dono: "sim para todos"): importar, restaurar e começar do zero são de quem administra o
     Home Assistant. Para os outros, esses cartões e botões não aparecem; sem saber quem é, aparecem, e o servidor decide */
  function administra() {
    try {
      const w = JANELA ? window.top : window.parent;
      const ha = w && w !== window && w.document.querySelector('home-assistant');
      return !(ha && ha.hass && ha.hass.user && ha.hass.user.is_admin === false);
    } catch (e) { return true; }  // fora do Home Assistant
  }
  function aplicarTema() {
    const t = S.tema === 'claro' ? 'light' : S.tema === 'escuro' ? 'dark' : temaHA();
    if (document.documentElement.dataset.theme !== t) document.documentElement.dataset.theme = t;
  }
  // a paleta da família: as 12 cores, nesta ordem e com estes nomes, em todos os apps
  const PALETA = [['vermelho', 'Vermelho', '#FF5A4F', '#C42A1F'], ['coral', 'Coral', '#FF8A65', '#B23909'], ['laranja', 'Laranja', '#FFA23E', '#A34A07'],
    ['ouro', 'Ouro', '#F2C14E', '#8A6100'], ['verde', 'Verde', '#8BD45F', '#3F7A17'], ['menta', 'Menta', '#4ED3A6', '#0E7A57'],
    ['turquesa', 'Turquesa', '#3CCBDA', '#0B7285'], ['azul', 'Azul', '#62B5FF', '#0B67A8'], ['indigo', 'Índigo', '#8F9BFF', '#3D4BC2'],
    ['lilas', 'Lilás', '#B99BFF', '#6D3FD6'], ['rosa', 'Rosa', '#FF77A9', '#BE185D'], ['grafite', 'Grafite', '#B5B9C2', '#4E5560']]
    .map(([id, nome, fill, ink]) => ({ id, nome, fill, ink }));
  // a Cor do dia: as 11 sem o Grafite, pelo número do dia na data local (a mesma em todos os apps no mesmo dia)
  function corDoDia(d = new Date()) {
    const L = PALETA.filter(c => c.id !== 'grafite'), n = Math.floor(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()) / 864e5);
    return L[((n % L.length) + L.length) % L.length].id;
  }
  // a cor de uma categoria (0.4.0, o dono: "colocar cor, fazer no mesmo padrão dos outros apps"): a paleta da família
  const corDe = id => PALETA.find(c => c.id === id) || PALETA[PALETA.length - 1];
  const estiloCor = id => { const c = corDe(id); return `--c:${c.fill};--ci:${c.ink}`; };
  const corLivre = lista => { const u = new Set(lista.map(c => c.cor)), L = PALETA.slice(0, -1); return (L.find(c => !u.has(c.id)) || L[lista.length % L.length]).id; };
  // 0.4.0 (o dono: "a seleção de categorias nas opções de adicionar e alterar deve ser igual a outros apps"): a escolha de
  // uma categoria é como a das listas do ResolvIA e a das categorias do MemorIA: a bolinha na cor dela e, escolhida, o
  // fundo na cor dela
  const pickCat = (a, c, on, extra = '') => `<button class="escolha cor${on ? ' on' : ''}" style="${estiloCor(c.cor)}" data-a="${a}" data-v="${c.id}" aria-pressed="${on}"${extra}><span class="dot"></span>${esc(c.nome)}</button>`;
  const tagCat = c => `<span class="cat-tag" style="${estiloCor(c.cor)}">${esc(c.nome)}</span>`;
  // a mesma etiqueta, para tocar (dentro do botão da linha, o toque nela vai para ela); sem categoria, Sem categoria
  // 0.50.0 (o dono: "padroniza os botões"): sem categoria, nada (o «+ Categoria» tracejado saiu; escolhe-se na janela do título)
  // 0.74.0: a área do toque vai até embaixo da etiqueta (o .cat-toque), sem mudar o desenho nem tomar o meio da linha, que abre o título
  const tagCatToque = (c, id) => c ? `<span class="cat-toque" role="button" data-a="cat-rapida" data-id="${id}"><span class="cat-tag toque" style="${estiloCor(c.cor)}">${esc(c.nome)}</span></span>` : '';
  function corAtual() {
    const a = (S.e && S.e.ajustes) || lerJSON('odisseia-cor', {});
    return a.cor_dia !== false ? corDoDia() : (PALETA.some(c => c.id === a.cor) ? a.cor : 'lilas');
  }
  function aplicarCor() {
    const c = PALETA.find(x => x.id === corAtual()), r = document.documentElement.style;
    r.setProperty('--accent', c.fill);
    r.setProperty('--accent-ink', c.ink);
    r.setProperty('--accent-claro', c.id === 'vermelho' ? '#FF7268' : c.fill); // a letra no tema escuro: a do vermelho, mais clara, se lê sobre o fundo clarinho dele
    if (S.e) guardar('odisseia-cor', JSON.stringify({ cor: S.e.ajustes.cor, cor_dia: S.e.ajustes.cor_dia }));
  }
  aplicarTema();
  aplicarCor();
  setInterval(aplicarTema, 2000);
  setInterval(aplicarCor, 60000);
  window.__selectSheet && (window.__selectSheet.icon = sel => sel.dataset.ic ? ic(sel.dataset.ic) : '');

  /* ---------- datas e textos */
  const hojeISO = () => (S.e && S.e.hoje) || new Date().toISOString().slice(0, 10);
  function dia(iso) {
    if (!iso) return '';
    const d = new Date(iso + 'T12:00:00'), h = new Date(hojeISO() + 'T12:00:00'), n = Math.round((d - h) / 864e5);
    if (n === 0) return 'hoje';
    if (n === 1) return 'amanhã';
    if (n === -1) return 'ontem';
    return d.toLocaleDateString('pt-BR', { weekday: 'short', day: '2-digit', month: '2-digit' }).replace('.', '');
  }
  const ep = (t, e) => `T${t} E${e}`;
  const saiEm = iso => /^(hoje|amanhã)$/.test(dia(iso)) ? dia(iso) : 'em ' + new Date(iso + 'T12:00:00').toLocaleDateString('pt-BR');
  const duracao = m => m ? (m >= 60 ? `${Math.floor(m / 60)}h${m % 60 ? ' ' + String(m % 60).padStart(2, '0') : ''}` : `${m} min`) : '';
  const semAcento = s => String(s || '').normalize('NFKD').replace(/[̀-ͯ]/g, '').toLowerCase();
  // 0.77.1: as palavras em qualquer ordem («chave casa» acha «Chave da casa»), como nos outros apps; txt e q já sem acento nem maiúscula
  const temTudo = (txt, q) => q.split(/\s+/).every(p => txt.includes(p));
  const nomeTem = (t, q) => temTudo(semAcento(t.nome), q) || temTudo(semAcento(t.original), q);
  const plural = (n, um, varios) => `${n} ${n === 1 ? um : varios}`;
  const juntos = (xs, e = 'e') => xs.length > 1 ? `${xs.slice(0, -1).join(', ')} ${e} ${xs[xs.length - 1]}` : xs[0] || '';
  const pessoa = id => S.e.pessoas.find(p => p.id === id);
  const inicial = id => { const p = pessoa(id); return (p ? p.nome : id.replace('person.', '')).trim().charAt(0).toUpperCase(); };
  const site = (href, texto) => `<a href="${href}" target="_blank" rel="noopener noreferrer">${texto}</a>`;

  // 0.85.0 (a ideia OD-R42): o que sai, com as contas do regras.py: o episódio (no dia, o TMDB já pode contar o de hoje como o último que
  // saiu), a estreia do filme e o lançamento do jogo que a casa quer
  const epDe = t => t.ultimo && t.ultimo.data === hojeISO() ? t.ultimo : t.proximo;
  function sai(t) {
    const d = t.tipo === 'serie' ? (epDe(t) || {}).data : t.tipo !== 'livro' && t.situacao === 'quero' ? t.data : '';
    return d && d >= hojeISO() ? d : '';
  }
  const queSaem = ts => ts.filter(sai).sort((a, b) => sai(a).localeCompare(sai(b)) || a.nome.localeCompare(b.nome, 'pt-BR'));
  // as mesmas contas do regras.py (o servidor confere de novo)
  function episodiosAte(t, temp, e) {
    let n = 0;
    for (const s of t.temporadas) { if (s.n < temp) n += s.episodios; else if (s.n === temp) n += Math.min(e, s.episodios); }
    return n;
  }
  /* 0.86.0 (a ideia OD-R46: «Quando Ana está no episódio 5 e Beto no 3, cada um vê onde parou»): cadaUm: as pessoas de Quem com o Cada um no
     seu ligado; parou: onde uma delas parou (sem dizer qual, a que está na tela). Sem ele, ou fora de Quem, o da casa: o de quem está mais à frente */
  const cadaUm = t => t.cada && t.quem.length > 1 && S.e.ajustes.quem ? t.quem : [];
  const parou = (t, p = S.e.eu) => cadaUm(t).includes(p) ? t.cada[p] || { temp: 0, ep: 0 } : t;
  function faltam(t, p) {
    if (t.tipo !== 'serie' || !t.ultimo) return null;
    const x = parou(t, p);
    return Math.max(0, episodiosAte(t, t.ultimo.temp, t.ultimo.ep) - (x.temp ? episodiosAte(t, x.temp, x.ep) : 0));
  }
  function seguinte(t, p) {
    const ts = t.temporadas, x = parou(t, p);  // o servidor sempre manda a lista (regras.py)
    if (!ts.length) return null;
    if (!x.temp) return [ts[0].n, 1];
    const i = ts.findIndex(s => s.n === x.temp);
    if (i >= 0) return x.ep < ts[i].episodios ? [ts[i].n, x.ep + 1] : (ts[i + 1] ? [ts[i + 1].n, 1] : null);
    const d = ts.find(s => s.n > x.temp);
    return d ? [d.n, 1] : null;
  }
  const ateEp = (s, e) => s[0] < e.temp || (s[0] === e.temp && s[1] <= e.ep);
  // a revisão: o próximo com a data de hoje (ou de antes) também já saiu (o laço lê o TMDB de novo em até 20 horas)
  const jaSaiu = (t, s) => (!!t.proximo && (t.proximo.data || '9') <= hojeISO() && ateEp(s, t.proximo)) || !t.ultimo || ateEp(s, t.ultimo);
  // os tipos que a casa controla (Opções › O que controlar)
  const ligados = () => Object.keys(NOMES).filter(k => S.e.ajustes.tipos[k]);
  // a fonte do tipo tem a conta posta (o TMDB nos filmes e nas séries, o IGDB nos jogos)? sem tipo: alguma dos ligados
  function temFonte(tipo) {
    const tv = S.e.tmdb.chave, jg = S.e.igdb.chave, l = ligados();
    if (tipo === 'livro') return true;  // os livros vêm da Open Library, sem conta
    if (tipo === 'jogo') return jg;
    if (tipo) return tv;
    return (tv && l.some(ehTV)) || (jg && l.includes('jogo')) || l.includes('livro');
  }
  // «Nome do filme, da série ou do jogo», com os tipos ligados (ou o escolhido)
  function oQue(tipo) {
    const n = { filme: 'do filme', serie: 'da série', jogo: 'do jogo', livro: 'do livro' }, l = (tipo ? [tipo] : ligados()).map(k => n[k]);
    if (l.length === 1 && l[0] === n.livro) return 'Nome do livro, autor ou ISBN';
    return 'Nome ' + (l.length > 1 ? l.slice(0, -1).join(', ') + ' ou ' + l[l.length - 1] : l[0]);
  }
  // 0.29.0 (o PADROES.md, «Toda busca igual»; o dono: "o padrão pode ser sempre procurar, não precisa ser procurar XXXXX"):
  // dentro do campo, só «Procurar»; o que ele acha vai no nome para o leitor de tela («Procurar pelo nome do filme…»)
  const procurarPor = tipo => 'Procurar pelo ' + oQue(tipo).charAt(0).toLowerCase() + oQue(tipo).slice(1);
  // com o Cada um no seu, quem não está em Quem não tem o seu episódio para marcar
  const podeProximo = (t, p = S.e.eu) => { const s = t.tipo === 'serie' && (!cadaUm(t).length || cadaUm(t).includes(p)) && seguinte(t, p); return s && jaSaiu(t, s) ? s : null; };

  /* ---------- pedaços da tela */
  const fechadas = () => new Set(lerJSON('odisseia-fechadas', []));
  // toda seção (cartão) contrai e expande num toque no cabeçalho; o aparelho lembra as fechadas
  // 0.62.0 (o dono, com o print do Relatório do CorrerIA: "Tirar opção de retrair, relatório não deve ter essa opção"): no
  // Relatório (semDobra), o cartão sem a seta e o título não fecha, como no CorrerIA; 0.74.0: também no Sobre, como nos outros
  let semDobra = false;
  const semFechar = tela => { semDobra = true; try { return tela(); } finally { semDobra = false; } };
  const cab = (icone, titulo, chave, extra = '') => semDobra ? `<div class="rot"><span class="rot-ic">${ic(icone)}</span><h2>${titulo}</h2>${extra}</div>` : `<div class="rot" role="button" tabindex="-1" data-dobra="${esc(chave || titulo)}" aria-expanded="${!fechadas().has(chave || titulo)}"><span class="rot-ic">${ic(icone)}</span><h2>${titulo}</h2>${extra}<span class="dobra-ic" aria-hidden="true">${ic('chev', 'ic-s')}</span></div>`;
  const card = (id, icone, titulo, corpo, chave, classe = '') => `<section class="card${classe}${!semDobra && fechadas().has(chave || titulo) ? ' fechada' : ''}" id="${id}">${cab(icone, titulo, chave)}${corpo}</section>`;
  const lbl = (icone, titulo, para) => para ? `<label for="${para}">${ic(icone, 'ic-s')}${titulo}</label>` : `<span class="lbl">${ic(icone, 'ic-s')}${titulo}</span>`;
  const ICONE_TELA = { Agora: 'clock', 'Mídias': 'midias', 'Concluídos': 'visto', Mais: 'mais', Categorias: 'tag', 'Configurações': 'ajustes', Sobre: 'info', 'Gráficos': 'chart', 'Relatório': 'relatorio', 'Pesquisas da IA': 'sparkles', 'Biblioteca de jogos': 'library' };
  // 0.60.0 (o dono: "na verdade em todos os apps o botão de adicionar lá do topo não pode ficar sendo renomeado, deve sempre
  // se chamar Adicionar"): o laranja do alto e o + da barra dizem sempre Adicionar, com a ação da tela (o adicionar das
  // ACOES). Como o botaoAdicionar do CorrerIA: quando cria uma coisa só (a categoria, em Mais › Categorias), o aria-label
  // diz «Adicionar: nova categoria» e o title, «Nova categoria»; nas outras telas (a janela do Adicionar), os dois Adicionar
  function addRotulo() {
    const coisa = S.tela === 'categorias' ? 'Nova categoria' : '';
    return coisa ? `aria-label="Adicionar: ${coisa.toLowerCase()}" title="${coisa}"` : 'aria-label="Adicionar" title="Adicionar"';
  }
  // 0.7.0: no alto de toda tela, como nos outros apps: a marca e o olá, a Conversa e o Falar (com a IA ligada e pronta)
  function barraTopo() {
    const eu = S.e && pessoa(S.e.eu);
    return `<div class="mh-row"><p class="eyebrow"><button type="button" class="brand ir-inicio" data-a="ir" data-v="agora" tabindex="-1" aria-label="Ir para o Agora" title="Agora">${ICONE_APP}Odisse<span>IA</span></button>${eu ? `<span class="ola"><span class="sep"> · </span>olá, ${esc(eu.nome.split(' ')[0])}</span>` : ''}</p><div class="top-acts">
      ${iaOn() ? `<button class="chat-top" data-a="conversa" aria-label="Conversar com a IA" title="Conversar">${ic('chat')}<span class="top-lbl">Conversar</span></button>` : ''}
      ${falaOn() ? `<button class="mic-top" data-a="falar-top" aria-label="Falar: adicionar título falando" title="Falar">${ic('mic')}<span class="top-lbl">Falar</span></button>` : ''}
      ${/* 0.24.0 (o dono, no MemorIA: "No resolvia em tela grande o adicionar fica no lado direito… deixa do lado direito também"): no computador, o Adicionar no alto, à direita, em laranja */ ''}<button class="btn nova add-top" data-a="adicionar" ${addRotulo()}>${ic('plus', 'ic-s')}Adicionar</button></div></div>`;
  }
  // 0.24.0 (o dono: "Em todas as telas de configurações, algum atalho para expandir e retrair TUDO"): o botão do dobrartudo.js
  // (o mesmo em todos os apps), à direita, embaixo da busca
  const DOBRAR_TUDO = '<button type="button" class="dobrar-tudo" data-cabecas=".card > .rot" data-escopo="#app" data-todas hidden></button>';
  // as telas com o Procurar no alto e os cartões que fecham: Categorias, Pesquisas da IA e (0.74.0) Biblioteca de jogos
  const DOBRAR_CARTOES = '<button type="button" class="dobrar-tudo" data-cabecas=".card > .rot" data-escopo="#app" hidden></button>';
  const topo = (titulo, volta) => `<header class="cab-tela">${barraTopo()}${volta ? `<button class="voltar" data-a="voltar">${ic('back', 'ic-s')}${volta}</button>` : ''}<h1><span class="rot-ic tela-ic" aria-hidden="true">${ic(ICONE_TELA[titulo])}</span>${titulo}</h1></header>`;
  // 0.84.0: a capa de um título escrito à mão troca sem mudar de nome: a hora da mudança no endereço
  const capaUrl = t => `api/capa/${esc(t.capa)}${ref(t) ? '' : '?v=' + encodeURIComponent(t.atualizado)}`;
  /* 0.89.0 (a ideia OD-N01): a idade indicada no Brasil, por cima da capa e no alto da ficha. t.idade: '' é o TMDB sem a do Brasil, null é o
     título de antes, que ganha a dele na próxima atualização */
  const IDADES = ['L', '6', '10', '12', '14', '16', '18'], idadeTxt = i => i === 'L' ? 'Livre' : i + ' anos';
  const selo = t => t.idade ? `<span class="idade" data-idade="${t.idade}" role="img" aria-label="Idade indicada: ${idadeTxt(t.idade).toLowerCase()}">${t.idade}</span>` : '';
  const ateIdade = (t, ate) => IDADES.includes(t.idade) && IDADES.indexOf(t.idade) <= IDADES.indexOf(ate);
  // as escolhas do Até, só as com algum filme ou série para mostrar
  const temIdade = () => S.e.titulos.some(t => t.idade);
  const opsIdade = () => IDADES.map(i => [i, i === 'L' ? 'Livre' : 'Até ' + i, `<span class="dot" data-idade="${i}"></span>`]);
  const capa = (t, g) => !g && t.idade ? `<span class="capa-i">${capaSo(t)}${selo(t)}</span>` : capaSo(t, g);
  const capaSo = (t, g) => t.capa ? `<img class="capa${g ? ' g' : ''}" src="${capaUrl(t)}" data-ic="${TIPO[t.tipo][1]}" alt="" width="${g ? 108 : 46}" height="${g ? 162 : 69}" ${g ? 'decoding="async" fetchpriority="high"' : 'loading="lazy" decoding="async"'}>` : `<span class="capa${g ? ' g' : ''}">${ic(TIPO[t.tipo][1])}</span>`;
  // 0.74.0: a capa que não abre (depois de restaurar uma versão, até ela chegar de novo) vira o ícone do tipo
  document.addEventListener('error', ev => {
    const im = ev.target;
    if (!im || im.tagName !== 'IMG' || !im.dataset.ic) return;
    const s = document.createElement('span');
    s.className = im.className || 'cz-sem';
    s.innerHTML = ic(im.dataset.ic);
    im.replaceWith(s);
  }, true);
  // 0.50.0 (o dono: "padroniza os botões"): a bolinha de cada pessoa na cor dela (a ordem da casa; a mesma do placar dos Gráficos)
  const COR_PESSOA = ['azul', 'rosa', 'verde', 'laranja', 'lilas', 'turquesa', 'ouro', 'coral', 'menta', 'indigo', 'vermelho'];
  // 0.70.0 (o dono: "também termos cores para as pessoas e pets e os botões se entenderem nessas cores em todos os apps"):
  // a cor da CronologIA (p.cor, achada pelo nome no servidor) ou, sem ela, a da ordem da casa entre as que ninguém de lá tem
  const corPessoa = id => {
    const P = S.e.pessoas, tem = x => PALETA.some(c => c.id === x.cor), p = P.find(x => x.id === id);
    if (p && tem(p)) return p.cor;
    const usadas = new Set(P.filter(tem).map(x => x.cor)), L = COR_PESSOA.filter(c => !usadas.has(c));
    return L[Math.max(0, P.filter(x => !tem(x)).findIndex(x => x.id === id)) % L.length];
  };
  // o botão de uma pessoa (Quem, Quem recebe, Alterar vários): com a cor da CronologIA, como o da categoria (o pontinho na
  // cor e, marcado, o fundo clarinho nessa cor, .escolha.cor.on); sem ela, neutro como antes (o PADROES.md: «sem achar, o
  // botão fica neutro»); o tema não muda
  const corCron = id => { const p = S.e.pessoas.find(x => x.id === id); return p && PALETA.some(c => c.id === p.cor) ? p.cor : ''; };
  const pickPessoa = (a, p, on, extra = '', fim = '') => corCron(p.id)
    ? `<button class="escolha cor${on ? ' on' : ''}" style="${estiloCor(corCron(p.id))}" data-a="${a}" data-v="${esc(p.id)}"${extra}><span class="dot"></span>${esc(p.nome.split(' ')[0])}${fim}</button>`
    : `<button class="escolha${on ? ' on' : ''}" data-a="${a}" data-v="${esc(p.id)}"${extra}>${ic(on ? 'check' : 'user', 'ic-s')}${esc(p.nome.split(' ')[0])}${fim}</button>`;
  // 0.74.0: com mais gente que o lugar (max), as duas primeiras e «+N» (os nomes no title)
  const nomeDe = i => (pessoa(i) || {}).nome || i;
  const avs = (ids, max = 4) => {
    if (!ids || !ids.length || !S.e.ajustes.quem) return '';
    const v = ids.length > max ? ids.slice(0, 2) : ids, r = ids.slice(v.length);
    return `<span class="pessoas-mini">${v.map(i => `<span class="av" style="${estiloCor(corPessoa(i))}" title="${esc(nomeDe(i))}">${esc(inicial(i))}</span>`).join('')}${r.length ? `<span class="av mais" title="${esc(r.map(nomeDe).join(', '))}">+${r.length}</span>` : ''}</span>`;
  };

  const emAndamento = t => t.tipo === 'serie' && t.situacao === 'quero' && !!parou(t).temp;
  // 0.50.0 (o dono: «Google Books» e «brasilapi ISBN também»): Lendo é um livro em Quero ler com a página posta
  const lendoLivro = t => t.tipo === 'livro' && t.situacao === 'quero' && !!t.pagina;
  const jogandoJogo = t => t.tipo === 'jogo' && t.situacao === 'quero' && !!t.jogando;  // 0.54.0: Jogando (como o Lendo)
  const acompanhandoJogo = t => t.tipo === 'jogo' && t.situacao === 'quero' && !!t.acompanhando;  // 0.67.0: zerado, aguardando atualizações/expansões
  const paginaTxt = t => `página ${t.pagina}` + (t.paginas ? ` de ${t.paginas}` : '');  // só em Lendo (com a página)
  const fonteLivro = t => t.gb ? ['do', 'Google Books'] : t.ol ? ['da', 'Open Library'] : ['da', 'BrasilAPI'];
  const catDe = t => (S.e.categorias[t.tipo] || []).find(c => c.id === t.categoria);
  // semTipo (os Concluídos, uma aba por tipo): sem repetir Filme, Série, Jogo e Livro em toda linha
  function meta(t, semTipo) {
    const p = [];
    if (emAndamento(t)) {
      p.push(`parou em ${ep(parou(t).temp, parou(t).ep)}`);
      const f = faltam(t);
      if (f) p.push(`faltam ${f}`);
    } else if (t.tipo === 'serie') {
      if (!semTipo) p.push('Série');
      if (t.temporadas.length) p.push(plural(t.temporadas.length, 'temporada', 'temporadas'));
      if (t.ano) p.push(t.ano);
    } else if (t.tipo === 'livro') {
      if (lendoLivro(t)) p.push(paginaTxt(t)); else if (!semTipo) p.push('Livro');
      if ((t.autores || []).length) p.push(t.autores[0]);
      if (t.ano) p.push(t.ano);
    } else if (t.tipo === 'jogo') {
      if (jogandoJogo(t) || acompanhandoJogo(t)) p.push(jogandoJogo(t) ? 'Jogando' : 'Acompanhando'); else if (!semTipo) p.push('Jogo');
      if (t.ano) p.push(t.ano);
      if (t.plataforma || (t.plataformas || []).length) p.push(t.plataforma || t.plataformas.slice(0, 2).join(', '));  // 0.50.0: a escolhida, se houver
    } else {
      if (!semTipo) p.push('Filme');
      if (t.duracao) p.push(duracao(t.duracao));
      if (t.ano) p.push(t.ano);
    }
    return p.join(' · ');
  }
  // 0.74.0: quando a casa viu, jogou ou leu, nos Concluídos
  const dataBR = iso => new Date(String(iso).slice(0, 10) + 'T12:00:00').toLocaleDateString('pt-BR');
  const vistoEm = t => t.visto_em ? `${sitN(t.tipo, 'visto').toLowerCase()} em ${dataBR(t.visto_em)}` : '';
  // 0.4.0 (o dono: "o nome ali, D ou T, deixar no final, na direita, na mesma linha de cima, para ganhar uma linha, e
  // adicionar a categoria"): o nome e quem na linha de cima; embaixo, o tipo, a duração, o ano e a categoria na cor dela.
  // sel: o Selecionar (um toque marca); lado: o tipo do que já foi marcado (os outros ficam de fora)
  // 0.74.0: as bolinhas de quem seguem no fim da linha do nome; onde a coluna é estreita (o celular com o botão do episódio, a
  // coluna do computador), descem para o fim da linha de baixo, e o nome fica com a linha inteira (o .t-g do styles.css). Na
  // Lista, a categoria é o pontinho da cor (nenhum no agrupado por categoria). comSit: o que já foi visto diz isso (o Buscar)
  /* 0.78.0 (o dono, com o print do Quero jogar: "atalhos rapidos na linha para Jogando"; "lendo, etc..."): o que está em Quero e já saiu
     começa num toque: Jogando, Lendo ou, num filme, Visto (sem guardar o que foi concluído, não). A série já tem o do próximo episódio */
  function atalhoSit(t) {
    if (!quieto(t) || (t.data && t.data > hojeISO())) return null;
    return t.tipo === 'jogo' ? ['jogando', 'play', 'Jogando'] : t.tipo === 'livro' ? ['lendo', 'book-open', 'Lendo'] : t.tipo === 'filme' && guarda() ? ['visto', 'visto', 'Visto'] : null;
  }
  function linhaTit(t, opts = {}) {
    const sel = opts.sel, marcado = sel && sel.has(t.id), fora = sel && opts.lado && t.tipo !== opts.lado, c = catDe(t);
    const tag = opts.catToque && !sel ? tagCatToque(c, t.id) : c ? tagCat(c) : '';
    const s = !sel && opts.mais1 && podeProximo(t), st = !sel && !s && opts.sits ? sitToque(t) : '', at = !sel && opts.mais1 && !s && !opts.sits && atalhoSit(t);
    const marca = sel ? `<span class="marca${marcado ? ' on' : ''}">${ic('check', 'ic-s')}</span>` : '';
    const acao = `data-a="${sel ? 'sel-marcar' : 'abrir'}" data-id="${t.id}"${fora ? ' disabled' : ''}${sel ? ` aria-pressed="${!!marcado}"` : ''}`;
    const mais = s ? `<button class="mais1" data-a="proximo" data-id="${t.id}" data-t="${s[0]}" data-e="${s[1]}"${espera(t.id)} aria-label="Vi o ${ep(s[0], s[1])}">${ic('check', 'ic-s')}${ep(s[0], s[1])}</button>`
      : st || !at ? st : `<button class="mais1" data-a="sit" data-id="${t.id}" data-v="${at[0]}" aria-label="${at[2]}: ${esc(t.nome)}">${ic(at[1], 'ic-s')}${at[2]}</button>`;
    const feito = opts.comSit && t.situacao === 'visto' ? sitN(t.tipo, 'visto') : '';
    if (opts.curta) {
      return `<li class="linha-tit curta${fora ? ' fora' : ''}"><button class="tit" ${acao}>${marca}<span class="t-txt"><span class="t-l1">${c && !opts.porCat ? `<span class="cat-dot" style="${estiloCor(c.cor)}" title="${esc(c.nome)}"></span><span class="sr-only">${esc(c.nome)}</span>` : ''}<b>${esc(t.nome)}</b>${feito ? `<span class="t-visto" title="${feito}">${ic('visto', 'ic-s')}<span class="sr-only">${feito}</span></span>` : ''}${t.ano ? `<small class="ano">${t.ano}</small>` : ''}${avs(t.quem, 2)}</span></span></button>${mais}</li>`;
    }
    const baixo = opts.sub != null ? opts.sub
      : (feito ? `<span class="t-visto">${ic('visto', 'ic-s')}${feito}</span>` : '') + esc([meta(t, opts.semTipo), opts.comData ? vistoEm(t) : ''].filter(Boolean).join(' · '));
    return `<li class="linha-tit${fora ? ' fora' : ''}"><button class="tit" ${acao}>${marca}${capa(t)}<span class="t-txt"><span class="t-g"><b>${esc(t.nome)}</b>${avs(t.quem)}
      <span class="t-b"><small class="${opts.dest ? 'dest' : ''}">${baixo}</small>${opts.sub != null ? '' : tag}</span></span></span></button>${mais}</li>`;
  }
  // 0.4.0 (o dono: "permitir visualizar modo lista menor, ter opção de alteração em massa de categorias"; "e também o
  // quem, igual a alteração em massa de outros apps"): em cima da lista, Capas ou Lista (o aparelho lembra) e o
  // Selecionar, como no InventarIA (marcar vários e Alterar, com o Desfazer). Uma seleção é de um tipo só.
  // 0.5.0 (o dono: "ter opção de agrupar por categoria do filme, e pelo gênero"): os grupos na ordem das categorias (Sem
  // categoria no fim) ou dos gêneros (o primeiro de cada título, em ordem alfabética; Sem gênero no fim)
  function grupos(ts, ag) {
    const m = new Map();
    for (const t of ts) {
      const c = ag === 'categoria' ? catDe(t) : null, k = ag === 'categoria' ? (c ? c.id : '') : (t.generos[0] || '');
      if (!m.has(k)) m.set(k, { k, c, nome: k ? (c ? c.nome : k) : ag === 'categoria' ? 'Sem categoria' : 'Sem gênero', ts: [] });
      m.get(k).ts.push(t);
    }
    const ordem = ag === 'categoria' ? Object.values(S.e.categorias).flat().map(c => c.id) : [];
    return [...m.values()].sort((a, b) => (!a.k) - (!b.k) || (ag === 'categoria' ? ordem.indexOf(a.k) - ordem.indexOf(b.k) : a.nome.localeCompare(b.nome, 'pt-BR')));
  }
  /* 0.84.0 (a ideia OD-R21, aprovada em 25/12): no computador, o Ver como › Capas é uma parede de capas, a peça do Adicionar
     (.cartazes), com o próximo episódio ou a situação num botão em cima da capa */
  function cartazTit(t, o) {
    const sel = o.sel, marcado = sel && sel.has(t.id), fora = sel && o.lado && t.tipo !== o.lado, s = !sel && o.mais1 && podeProximo(t);
    const bt = s ? `<button class="cz-bt cz-ep" data-a="proximo" data-id="${t.id}" data-t="${s[0]}" data-e="${s[1]}"${espera(t.id)} aria-label="Vi o ${ep(s[0], s[1])} de ${esc(t.nome)}">${ic('check', 'ic-s')}${ep(s[0], s[1])}</button>` : !sel && o.sits ? sitToque(t, true) : '';
    return `<li class="cz${fora ? ' fora' : ''}"><div class="cz-quadro"><button class="cz-capa" data-a="${sel ? 'sel-marcar' : 'abrir'}" data-id="${t.id}"${fora ? ' disabled' : ''}${sel ? ` aria-pressed="${!!marcado}"` : ''} aria-label="${esc(t.nome)}">${t.capa
      ? `<img src="${capaUrl(t)}" data-ic="${TIPO[t.tipo][1]}" alt="" width="120" height="180" loading="lazy" decoding="async">` : `<span class="cz-sem">${ic(TIPO[t.tipo][1])}</span>`}
        ${sel ? `<span class="marca${marcado ? ' on' : ''}">${ic('check', 'ic-s')}</span>` : o.comSit && t.situacao === 'visto' ? `<span class="cz-sit">${ic('visto', 'ic-s')}${sitN(t.tipo, 'visto')}</span>` : ''}${selo(t)}</button>${bt ? `<span class="cz-acoes">${bt}</span>` : ''}</div>
      <b class="cz-nome">${esc(t.nome)}</b><small>${esc([meta(t, o.semTipo), o.comData ? vistoEm(t) : ''].filter(Boolean).join(' · '))}</small>${avs(t.quem)}${sel ? '' : tagCatToque(catDe(t), t.id)}</li>`;
  }
  /* 0.84.0 (a ideia OD-R01): o Ordenar por, embaixo do Agrupar por, em Mídias e nos Concluídos (lá, o primeiro é a data em que viu). O toque
     no escolhido inverte a ordem (a seta diz qual). A Duração só com filmes na lista; o que não tem o dado fica no fim, nas duas ordens */
  const ORDENS = { data: ['', 'clock', 'mais novos primeiro', 'mais antigos primeiro'], nome: ['Nome', 'texto', 'de A a Z', 'de Z a A'],
    ano: ['Ano', 'calendar', 'mais novos primeiro', 'mais antigos primeiro'], duracao: ['Duração', 'hourglass', 'mais curtos primeiro', 'mais longos primeiro'] };
  const COLAR = new Intl.Collator('pt-BR', { numeric: true, sensitivity: 'base' });
  const ordChave = () => S.tela === 'vistos' ? 'odisseia-ordenar-vistos' : 'odisseia-ordenar';
  const ordOps = ts => Object.keys(ORDENS).filter(k => k !== 'duracao' || ts.some(t => t.duracao));
  function ordemAgora(ts) {
    const [k, inv] = (guardada(ordChave()) || 'data').split('-');
    return ordOps(ts).includes(k) ? { k, inv: !!inv } : { k: 'data', inv: false };
  }
  function ordenarPor(ts) {
    const { k, inv } = ordemAgora(ts), campo = k !== 'data' ? k : S.tela === 'vistos' ? 'visto_em' : 'criado';
    const dir = (k === 'data' || k === 'ano' ? -1 : 1) * (inv ? -1 : 1);
    return ts.toSorted((a, b) => !a[campo] - !b[campo] || dir * COLAR.compare(a[campo] || '', b[campo] || '') || COLAR.compare(a.nome, b.nome));
  }
  function ordenarBloco(ts) {
    if (S.sel) return '';
    const { k, inv } = ordemAgora(ts), f = dobraFechada('odisseia-ordenar-fechado'), ops = ordOps(ts), como = ORDENS[k][inv ? 3 : 2];
    const nome = x => ORDENS[x][0] || (S.tela === 'vistos' ? `${sitN((ts[0] || {}).tipo, 'visto')} em` : 'Adicionado');
    return `<div class="agrupar ordenar${f ? ' fechado' : ''}"><button class="agrupar-l" id="ordenar-l" tabindex="-1" data-a="ordenar-dobra" aria-expanded="${!f}">${ic('ordenar', 'ic-s')}<span>Ordenar por</span>${f ? `<span class="agrupar-val">· ${nome(k)}, ${como.replace(' primeiro', '')}</span>` : ''}${ic('chev', 'ic-s seta')}</button>
      <div class="modo agrupar-seg${ops.length === 4 ? ' n2' : ''}" role="group" aria-labelledby="ordenar-l"${f ? ' hidden' : ''}>${ops.map(x => `<button class="${k === x ? 'on' : ''}" data-a="ordenar" data-v="${x}" aria-pressed="${k === x}"${k === x ? ` aria-label="${nome(x)}, ${como}. Inverter a ordem" title="${como[0].toUpperCase() + como.slice(1)}"` : ''}>${ic(k !== x ? ORDENS[x][1] : inv ? 'arrow-up' : 'arrow-down', 'ic-s')}<span>${nome(x)}</span></button>`).join('')}</div></div>`;
  }
  // 0.38.0: o Abrir tudo e o Fechar tudo dos grupos do Agrupar por; com o Procurar, ao lado dele (o Buscar); sem, na linha da
  // contagem, antes do Selecionar (o Concluídos); já com um grupo
  const DOBRAR_GRUPOS = '<button type="button" class="dobrar-tudo" data-cabecas=".card.gcard > .rot" data-escopo="#app" data-min="1" hidden></button>';
  // 0.50.0 (o dono: "Deleta o «Filmes vistos», se tá na aba concluídos claro que é visto, daí os cards de dentro viram os
  // principais"): sem o cartão de fora; cada grupo do Agrupar por é um cartão da tela (o ícone, quantos e a seta, que fecha;
  // o aparelho lembra) e, com o Nenhum, um cartão só com o nome da lista. Em cima, a linha da contagem («7 filmes») com o
  // Selecionar à direita (o PADROES.md, «Espaçamentos»: a linha sem cartão)
  function listaSel(ts, opts = {}) {
    const modo = guardada('odisseia-modo') === 'lista' ? 'lista' : 'capas', sel = S.sel;
    if (sel) { const vis = new Set(ts.map(t => t.id)); for (const id of [...sel]) if (!vis.has(id)) sel.delete(id); }
    const lado = sel && sel.size ? (S.e.titulos.find(t => sel.has(t.id)) || {}).tipo : '';
    const podem = ts.filter(t => t.tipo === (lado || (ts[0] || {}).tipo));
    S.podem = podem.map(t => t.id);
    const n = sel ? sel.size : 0, todos = n > 0 && n === podem.length, un = opts.unidade || ['título', 'títulos'];
    const barra = sel ? `<div class="ssum sel"><button class="fechar" data-a="sel-fim" aria-label="Cancelar seleção">${ic('x', 'ic-s')}</button><span class="sel-n">${n ? plural(n, 'selecionado', 'selecionados') : 'Selecionar'}</span>
        <button class="btn fino" data-a="sel-todos">${ic('list-checks', 'ic-s')}${todos ? 'Nenhum' : 'Todos'}</button></div>`
      : `<div class="ssum"><span class="ssum-n">${plural(ts.length, un[0], un[1])}</span><button class="btn fino" data-a="sel-comecar">${ic('list-checks', 'ic-s')}Selecionar</button></div>`;
    const ag = guardada('odisseia-agrupar') || '';
    const o = { mais1: opts.mais1, sits: opts.sits, sel, lado, curta: modo === 'lista', catToque: true, comSit: opts.comSit, comData: opts.comData, semTipo: opts.semTipo, porCat: ag === 'categoria' };
    const ul = l => modo === 'capas' && comLado() ? `<ul class="cartazes">${l.map(t => cartazTit(t, o)).join('')}</ul>` : `<ul class="titulos${modo === 'lista' ? ' curtas' : ''}">${l.map(t => linhaTit(t, o)).join('')}</ul>`;
    const gs = ag ? grupos(ts, ag) : [{ k: 'todos', c: null, nome: opts.nome || 'Títulos', ts }], F = fechadas();
    // 0.74.0: quantos, à direita do nome do grupo (o PADROES.md); num grupo só, a linha de cima já diz. data-resultados: a seta
    // para baixo no Procurar vai para a lista (o teclas.js)
    return `<div class="lista-g" id="${opts.id}" data-resultados>` + barra + gs.map((g, i) => {
      const k = 'grupo:' + (ag || 'nenhum') + ':' + g.k;
      const rot = cab(ag === 'genero' ? 'texto' : ag ? 'tag' : opts.icone || 'list', esc(g.nome), k, gs.length > 1 ? `<span class="cont">${plural(g.ts.length, un[0], un[1])}</span>` : '')
        .replace('<span class="rot-ic">', g.c ? `<span class="rot-ic cor" style="${estiloCor(g.c.cor)}">` : '<span class="rot-ic">');
      return `<section class="card gcard${F.has(k) ? ' fechada' : ''}" id="grupo-${i}">${rot}${ul(g.ts)}</section>`;
    }).join('')
      // 0.10.0 (o padrão da família): o Apagar ao lado do Alterar, com o Desfazer
      + (sel ? `<div class="selbar dois"><button class="btn perigo" data-a="sel-apagar"${n ? '' : ' disabled'}>${ic('trash', 'ic-s')}Apagar</button><button class="btn pri" data-a="sel-alterar"${n ? '' : ' disabled'}>${ic('nota', 'ic-s')}${n ? 'Alterar ' + plural(n, 'título', 'títulos') : 'Alterar'}</button></div>` : '') + '</div>';
  }
  // 0.50.0 (o dono: "A parte de modo card e modo lista deixa lá abaixo do agrupar por"): o Capas e o Lista numa linha do
  // cartão do alto, embaixo do Agrupar por e como ele (fecha e abre; fechado, o escolhido ao lado, em cinza)
  const VER = [['capas', 'Capas', 'image'], ['lista', 'Lista', 'list']];
  function verComoBloco() {
    if (S.sel) return '';
    const modo = guardada('odisseia-modo') === 'lista' ? 'lista' : 'capas', vf = dobraFechada('odisseia-ver-fechado');
    return `<div class="agrupar vercomo${vf ? ' fechado' : ''}"><button class="agrupar-l" id="vercomo-l" tabindex="-1" data-a="vercomo-dobra" aria-expanded="${!vf}">${ic('image', 'ic-s')}<span>Ver como</span>${vf ? `<span class="agrupar-val">· ${VER.find(([k]) => k === modo)[1]}</span>` : ''}${ic('chev', 'ic-s seta')}</button>
      <div class="modo agrupar-seg n2" role="group" aria-labelledby="vercomo-l"${vf ? ' hidden' : ''}>${VER.map(([k, nome, i]) => `<button class="${modo === k ? 'on' : ''}" data-a="modo" data-v="${k}" aria-pressed="${modo === k}">${ic(i, 'ic-s')}<span>${nome}</span></button>`).join('')}</div></div>`;
  }
  // 0.11.0 (o dono: "deixa tudo bem bonito nesse padrão", o dos Consumíveis do InventarIA): o título fecha o bloco (fechado,
  // o escolhido ao lado), as escolhas numa barra só, do mesmo tamanho, e cada grupo com o ícone, o nome, quantos e a seta.
  // 0.12.0 (PADROES.md, "O alto das listas"): fora do cartão da lista, logo embaixo do Filtros; o Nenhum por último
  // 0.27.0 (o dono: "colocar os filtros e o agrupar por dentro de algum card para ficar com as bordas padrões dos apps"): o
  // Filtros e o Agrupar por, com o que eles mostram abertos, num cartão só (`.alto-card`), embaixo da busca
  const AG = [['categoria', 'Categoria', 'tag'], ['genero', 'Gênero', 'texto'], ['', 'Nenhum', 'list']];
  function agruparBloco() {
    if (S.sel) return '';
    const ag = guardada('odisseia-agrupar') || '', agF = dobraFechada('odisseia-agrupar-fechado');
    return `<div class="agrupar${agF ? ' fechado' : ''}"><button class="agrupar-l" id="agrupar-l" tabindex="-1" data-a="agrupar-dobra" aria-expanded="${!agF}">${ic('layers', 'ic-s')}<span>Agrupar por</span>${agF ? `<span class="agrupar-val">· ${(AG.find(([k]) => k === ag) || AG[2])[1]}</span>` : ''}${ic('chev', 'ic-s seta')}</button>
      <div class="modo agrupar-seg" role="group" aria-labelledby="agrupar-l"${agF ? ' hidden' : ''}>${AG.map(([k, n, i]) => `<button class="${ag === k ? 'on' : ''}" data-a="agrupar" data-v="${k}" aria-pressed="${ag === k}">${ic(i, 'ic-s')}<span>${n}</span></button>`).join('')}</div></div>`;
  }
  // 0.78.0 (o dono, com o print do computador: "agrupar e ver como em linhas separadas"): cada um na sua linha, em qualquer
  // largura; na 0.74.0 os dois dividiam a linha no computador
  const altoLinhas = ts => agruparBloco() + ordenarBloco(ts) + verComoBloco();
  /* 0.74.0 (o PADROES.md, «Abas»): a barra das abas rola com o dedo; quando não cabem todas, a borda daquele lado apaga com uma
     seta (o marcarAbas diz onde há mais), e a aba escolhida fica sempre inteira à vista */
  const barraAbas = (botoes, cls = '', nome = '') => `<div class="abas-wrap${cls ? ' ' + cls : ''}"><div class="abas" role="tablist"${nome ? ` aria-label="${nome}"` : ''}>${botoes}</div><span class="abas-fim esq" aria-hidden="true">${ic('back', 'ic-s')}</span><span class="abas-fim dir" aria-hidden="true">${ic('chev', 'ic-s')}</span></div>`;
  const ABAS_X = {};  // onde a barra de cada tela parou de rolar: a tela desenhada de novo não volta ao começo
  const abasK = a => S.tela + (a.closest('#janela') ? '+' : '');
  function marcarAbas(rolar) {
    document.querySelectorAll('.abas-wrap > .abas').forEach(a => {
      if (rolar) {
        const on = a.querySelector('.on');
        a.scrollLeft = ABAS_X[abasK(a)] || 0;
        if (on) {
          const c = a.getBoundingClientRect(), r = on.getBoundingClientRect(), folga = 44;  // a largura da seta
          if (r.left < c.left + 4) a.scrollLeft -= c.left - r.left + folga;
          else if (r.right > c.right - 4) a.scrollLeft += r.right - c.right + folga;
        }
      }
      a.parentElement.classList.toggle('tem-esq', a.scrollLeft > 2);
      a.parentElement.classList.toggle('tem-dir', a.scrollLeft + a.clientWidth < a.scrollWidth - 2);
    });
  }
  document.addEventListener('scroll', ev => {
    if (!ev.target.classList || !ev.target.classList.contains('abas')) return;
    ABAS_X[abasK(ev.target)] = ev.target.scrollLeft;
    marcarAbas();
  }, true);
  addEventListener('resize', () => marcarAbas());
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => marcarAbas(true));
  // 0.74.0: o que não veio (sem conexão, o servidor reiniciando): a frase e o Tentar de novo no mesmo lugar
  // (com o botão embaixo, a frase não repete o «tente de novo»)
  const curta = txt => String(txt).replace(/ (Espere um pouco e tente|Tente) de novo\.$/, '');
  const deNovo = (txt, a, v) => `<p class="lead">${esc(curta(txt))}</p><div class="acoes"><button class="btn out" data-a="${a}"${v ? ` data-v="${v}"` : ''}>${ic('refresh', 'ic-s')}Tentar de novo</button></div>`;
  /* 0.75.2 (o PADROES.md: «Vazio, espera e erro»): o que um cartão pede sozinho e não chegou fica em FALTA, com a frase: o
     lugar dele a mostra, com o Tentar de novo. Antes, a Memória da IA e o Uso da IA apareciam vazios, e o Quem recebe dizia
     que a conta não era de ninguém da casa. Não pede de novo a cada desenho; sem conexão, vem sozinho na volta (o religar) */
  const FALTA = new Map();  // o nome do pedido → { txt, semRede, pedir }
  const faltou = (nome, err, pedir) => FALTA.set(nome, { txt: err.message, semRede: !!err.semRede, pedir });
  const faltaHtml = nome => deNovo(FALTA.get(nome).txt, 'falta-de-novo', nome);
  function pedirDeNovo(nome) { const x = FALTA.get(nome); FALTA.delete(nome); if (x) x.pedir(); }
  // 0.22.0 (o PADROES.md: o alto das telas): o ícone do app ao lado do nome (o mesmo desenho do ícone do add-on), na cor do app
  const ICONE_APP = '<svg class="app-ic" viewBox="0 0 64 64" aria-hidden="true"><rect x="8" y="8" width="48" height="48" rx="13" transform="rotate(-8 32 32)" fill="var(--accent)"/><path d="M26 21.5v21a2 2 0 0 0 3 1.7l17-10.5a2 2 0 0 0 0-3.4L29 19.8a2 2 0 0 0-3 1.7z" fill="#1a1206"/></svg>';
  const lista = (ts, opts) => `<ul class="titulos">${ts.map(t => linhaTit(t, opts)).join('')}</ul>`;
  const ordem = ts => ts.toSorted((a, b) => String(b.atualizado).localeCompare(String(a.atualizado)));

  /* ---------- Agora */
  /* 0.74.0: o que não cabe num cartão abre nele mesmo, com o Ver mais (N); aberto, fica até recarregar */
  const verMais = (k, n) => n < 1 || S.abertos.has(k) ? '' : `<div class="acoes ver-todos"><button class="btn out" data-a="ver-mais" data-v="${esc(k)}">${ic('chev', 'ic-s abaixo')}Ver mais (${n})</button></div>`;
  // os cartões do Agora, cada um com o id da ordem guardada (agora_ordem), o ícone, o nome e o que mostra (nada, sem títulos);
  // só os dos tipos que a casa controla
  const quieto = t => t.situacao === 'quero' && !emAndamento(t) && !lendoLivro(t) && !jogandoJogo(t) && !acompanhandoJogo(t);
  function listaAgora() {
    const ts = S.e.titulos, l = ligados(), c = [];
    const cartao = (id, icone, nome, html) => c.push({ id, icone, nome, html });
    const deTitulos = (id, icone, nome, quais, opts) => cartao(id, icone, nome, () => { const x = ordem(ts.filter(quais)); return x.length ? card(id, icone, `${nome} <span class="cont">${x.length}</span>`, lista(x, opts), nome) : ''; });
    if (l.includes('serie')) deTitulos('vendo', 'play', 'Continuar vendo', emAndamento, { mais1: true });
    if (l.includes('livro')) deTitulos('lendo', 'book-open', 'Continuar lendo', lendoLivro);
    if (l.includes('jogo')) {
      deTitulos('jogando', 'gamepad', 'Continuar jogando', jogandoJogo);  // 0.54.0: os jogos em Jogando
      deTitulos('acompanhando', 'sparkles', 'Acompanhando', acompanhandoJogo);  // 0.67.0: jogos zerados em acompanhamento de atualizações/expansões
    }
    if (novOn()) cartao('novidades', 'sparkles', 'Novidades para ler', () => {  // 0.75.0: uma linha por jogo; a ficha dele marca como lidas
      const x = ordem(novasLer());
      return x.length ? card('para-ler', 'sparkles', `Novidades para ler <span class="cont">${x.length}</span>`, `<ul class="titulos">${x.map(t => linhaTit(t, { dest: true, sub: plural(S.novas[t.id], 'nova', 'novas') })).join('')}</ul>`, 'Novidades para ler') : '';
    });
    if (l.includes('serie')) cartao('episodios', 'calendar', 'Novos episódios', () => {
      const ate = new Date(hojeISO() + 'T12:00:00'); ate.setDate(ate.getDate() + 30);
      const ateISO = ate.toISOString().slice(0, 10);
      const novos = queSaem(ts.filter(t => t.tipo === 'serie')).filter(t => sai(t) <= ateISO);
      return novos.length ? card('episodios', 'calendar', `Novos episódios <span class="cont">${novos.length}</span>`, `<ul class="titulos">${novos.map(t => linhaTit(t, { dest: true, sub: `${ep(epDe(t).temp, epDe(t).ep)} · ${esc(dia(sai(t)))}` })).join('')}</ul>`, 'Novos episódios') : '';
    });
    if (l.includes('filme') || l.includes('jogo')) cartao('saem', 'ticket', 'Vão sair', () => {  // 0.74.0: o que sai hoje também; 0.85.0: os filmes, com os jogos
      const saem = queSaem(ts.filter(t => t.tipo !== 'serie'));
      const v = S.abertos.has('saem') ? saem : saem.slice(0, 6);
      return saem.length ? card('saem', 'ticket', `Vão sair <span class="cont">${saem.length}</span>`, `<ul class="titulos">${v.map(t => linhaTit(t, { dest: true, sub: 'sai ' + esc(saiEm(t.data)) })).join('')}</ul>${verMais('saem', saem.length - v.length)}`, 'Vão sair') : '';
    });
    if (graOn()) cartao('gratis', 'gift', 'Grátis na Epic', agoraGratis);  // 0.54.0
    if (preOn()) cartao('promo', 'zap', 'Em promoção', agoraPromo);
    // 0.78.0 (o dono, com o print do Quero jogar: "os quero jogar, quero assiostir quero ler em 2 colunas dai"): no computador, estes três na
    // largura toda, com os títulos em duas colunas (o .largo do styles.css)
    for (const [id, dom, nome, icone, so, vt] of [['quero', 'quero', 'Quero ver', 'bookmark', t => ehTV(t.tipo), ''], ['quero_jogar', 'quero-jogar', 'Quero jogar', 'gamepad', t => t.tipo === 'jogo', 'jogo'], ['quero_ler', 'quero-ler', 'Quero ler', 'book-open', t => t.tipo === 'livro', 'livro']]) {
      if (vt ? !l.includes(vt) : !l.some(ehTV)) continue;
      cartao(id, icone, nome, () => {
        const quero = ordem(ts.filter(t => quieto(t) && so(t)));
        const bts = [!vt && quero.filter(estreou).length > 1 && `<button class="btn out" data-a="sorteio">${ic('dices', 'ic-s')}O que ver hoje</button>`,
          quero.length > 6 && `<button class="btn out" data-a="ver-quero" data-v="${vt}">${ic('list', 'ic-s')}Ver todos</button>`].filter(Boolean);
        return quero.length ? card(dom, icone, `${nome} <span class="cont">${quero.length}</span>`, lista(quero.slice(0, 6), { mais1: true }) +
          (bts.length ? `<div class="acoes ver-todos${bts.length > 1 ? ' dois' : ''}">${bts.join('')}</div>` : ''), nome, ' largo') : '';
      });
    }
    return c;
  }
  /* 0.76.0 (o dossiê, OD-A01, aprovado pelo dono em 24/12): o desenho de abertura do Agora, como o caderno do ResolvIA e a
     etiqueta do InventarIA: um ingresso de cinema na cor do app. O número grande é o que sai hoje, os episódios, os filmes e os
     jogos (a mesma conta do sensor sai_hoje); sem nada hoje, o próximo, com o dia; sem nada com data, os títulos da lista. Embaixo,
     quantos estão na lista e em andamento (as contas dos Gráficos). Sem nenhum título, só o convite */
  function ingresso() {
    const ts = S.e.titulos, h = hojeISO();
    if (!ts.length) return '';
    const saem = queSaem(ts), doDia = saem.filter(t => sai(t) === sai(saem[0])), n = doDia.length, anda = ts.filter(t => emAndamento(t) || lendoLivro(t) || jogandoJogo(t)).length;
    const partes = [[ts.length, ts.length === 1 ? 'título na lista' : 'títulos na lista'], [anda, 'em andamento']].filter(p => p[0]);
    let rot, num, un = '', nome = '', dito;
    if (!n) {
      const [q, tit] = partes.shift();
      [rot, num, un, dito] = ['Na lista', q, tit.split(' ')[0], `${q} ${tit}`];
    } else if (sai(saem[0]) === h) {
      const partesH = [['serie', 'episódio', 'episódios'], ['filme', 'filme', 'filmes'], ['jogo', 'jogo', 'jogos']]
        .map(([k, um, varios]) => [doDia.filter(t => t.tipo === k).length, um, varios]).filter(p => p[0]).map(p => plural(...p));
      const tudo = juntos(partesH);
      [rot, num, un] = [n === 1 ? 'Sai hoje' : 'Saem hoje', n, partesH.length > 1 ? tudo : tudo.replace(/^\d+ /, '')];
      dito = `${rot}: ${tudo}`;
    } else {
      const d = new Date(sai(saem[0]) + 'T12:00:00'), outroAno = d.getFullYear() !== Number(h.slice(0, 4));
      const f = o => d.toLocaleDateString('pt-BR', o), semana = f({ weekday: 'long' }).replace('-feira', '');
      rot = 'Próximo a sair';
      [num, un] = dia(sai(saem[0])) === 'amanhã' ? ['Amanhã', ''] : [f({ day: '2-digit', month: '2-digit' }), outroAno ? `de ${d.getFullYear()}` : semana];
      nome = doDia[0].nome + (n > 1 ? ` e mais ${n - 1}` : '');
      dito = `${rot}: ${nome}, ${un === semana ? `${semana}, ${num}` : `${num} ${un}`.trim().toLowerCase()}`;
    }
    return `<div class="ingresso" role="img" aria-label="${esc([dito].concat(partes.map(p => p.join(' '))).join('. '))}."><div class="ing-corpo"><div class="ing-t"><p class="ing-rot">${rot}</p>
      <p class="ing-n">${num}${un ? `<small>${esc(un)}</small>` : ''}</p>${nome ? `<p class="ing-nome">${esc(nome)}</p>` : ''}</div>
      ${partes.length ? `<p class="ing-l">${partes.map(([q, x]) => `<span><b>${q}</b> ${x}</span>`).join('')}</p>` : ''}</div><div class="ing-canhoto"><span class="ing-play">${ic('play')}</span></div></div>`;
  }
  // 0.74.0: o arquivo dos dados não abriu: a casa sabe, em vez de ver uma lista vazia
  const naoAbriu = () => `Não consegui abrir os dados guardados. Nada foi apagado. ${administra() ? 'Restaure um backup ou importe um arquivo.' : 'Quem administra o Home Assistant pode restaurar uma versão.'}`;
  const cardNaoAbriu = () => card('nao-abriu', 'alert', 'Os dados não abriram', `<p class="lead">${naoAbriu()}</p>
      ${administra() ? `<div class="acoes"><button class="btn out" data-a="ver-zips" data-v="backups">${ic('archive-restore', 'ic-s')}Ver backups</button></div>` : ''}`);
  // e quando o app voltou sozinho à última versão boa, até alguém tocar em Entendi
  const cardVoltou = () => S.e.voltou ? card('voltou', 'alert', 'Os dados não abriram', `<p class="lead">O arquivo dos dados estragou. Voltei à versão de ${esc(dataHora(S.e.voltou))}. O que mudou depois dela se perdeu.</p>
      <div class="acoes${administra() ? ' dois' : ''}"><button class="btn out" data-a="entendi">${ic('check', 'ic-s')}Entendi</button>${administra() ? `<button class="btn out" data-a="ver-zips" data-v="versoes">${ic('archive-restore', 'ic-s')}Ver versões</button>` : ''}</div>`) : '';
  // 0.80.0 (o começo igual nos 8 apps): a casa nova. Uma frase, o passo certo (as contas, que sem elas nada é achado; depois, o
  // primeiro título) e até três opções embaixo
  function comeco(faltaTV, faltaJG) {
    const l = ligados(), quer = [l.some(ehTV) && 'ver', l.includes('jogo') && 'jogar', l.includes('livro') && 'ler'].filter(Boolean);
    const casa = quer.length > 1 ? `${quer.slice(0, -1).join(', ')} ou ${quer[quer.length - 1]}` : quer[0] || 'ver';
    const frase = faltaTV && faltaJG ? 'Conecte as contas grátis do TMDB e da Twitch para o app achar os filmes, as séries e os jogos.'
      : faltaTV ? 'Ponha a chave grátis do TMDB para o app achar os filmes e as séries.'
        : faltaJG ? 'Conecte a conta grátis da Twitch para o app achar os jogos.' : `Adicione o que a casa quer ${casa}.`;
    const contas = `<button class="btn pri" data-a="ir-config" data-v="integracoes">${ic('key', 'ic-s')}${faltaTV && faltaJG ? 'Conectar as contas' : faltaTV ? 'Pôr a chave' : 'Conectar a conta'}</button>`;
    const add = classe => `<button class="btn ${classe}" data-a="adicionar">${ic('plus', 'ic-s')}Adicionar</button>`;
    return semFechar(() => card('comeco', 'flag', 'Vamos começar', `<p class="lead">${frase}</p>
      <div class="comeco-acts">${faltaTV || faltaJG ? contas + add('out') : add('nova')}${l.includes('livro') ? '' : `<button class="btn out" data-a="aj-tipo" data-k="livro">${ic('book-open', 'ic-s')}Ligar os livros</button>`}${administra() ? `<button class="btn out" data-a="ir-config" data-v="dados">${ic('subir', 'ic-s')}Importar backup</button>` : ''}</div>`));
  }
  function telaAgora() {
    const e = S.e, ts = e.titulos;
    let h = topo('Agora');
    if (e.nao_abriu) return h + cardNaoAbriu();
    // 0.76.0: no celular, o ingresso logo embaixo do título; no computador, o primeiro do mosaico, com um cartão ao lado
    const ing = ingresso(), lado = comLado();
    h += cardVoltou() + (lado ? '' : ing);
    const l = ligados(), faltaTV = !e.tmdb.chave && l.some(ehTV), faltaJG = !e.igdb.chave && l.includes('jogo');
    if (!ts.length) return h + comeco(faltaTV, faltaJG);
    if (faltaTV || faltaJG) {
      const txt = faltaTV && faltaJG ? `Para procurar filmes e séries, crie a chave grátis no ${site('https://www.themoviedb.org/settings/api', 'TMDB')}. Para os jogos, crie um app grátis no ${site('https://dev.twitch.tv/console', 'Twitch Developers')}. Depois, cole tudo em Configurações.`
        : faltaTV ? `Para procurar os filmes e as séries, crie a sua chave grátis no ${site('https://www.themoviedb.org/settings/api', 'TMDB')} e cole em Configurações.`
          : `Para procurar os jogos, crie um app grátis no ${site('https://dev.twitch.tv/console', 'Twitch Developers')}. Cole o Client ID e o Client Secret em Configurações.`;
      h += card('comeco', 'key', 'Comece aqui', `<p class="lead">${txt}</p><p class="lead">Os livros não pedem conta.</p>
        <div class="acoes${l.includes('livro') ? '' : ' dois'}">${l.includes('livro') ? '' : `<button class="btn out" data-a="aj-tipo" data-k="livro">${ic('book-open', 'ic-s')}Ligar os livros</button>`}<button class="btn pri" data-a="ir-config" data-v="integracoes">${ic('key', 'ic-s')}${faltaTV && faltaJG ? 'Conectar as contas' : faltaTV ? 'Pôr a chave' : 'Conectar a conta'}</button></div>`);
    }
    // 0.30.0 (o InventarIA: "opção para abrir e retrair tudo aqui"; o PADROES.md, nos cartões do Agora já com um): o Abrir tudo
    // e o Fechar tudo dos cartões, sem busca: no fim da linha fina, à direita, antes deles
    // 0.49.0 (o PADROES.md, «Tela grande»: os cartões do Agora em duas colunas, em mosaico): no computador, o mosaicoG()
    // 0.74.0: a Ordem dos cartões, como nos Gráficos e no Agora dos outros apps, no fim da aba
    const cs = cartoesDe('agora'), cartoes = cs.filter(r => !r.off).map(r => r.html()).join(''), corpo = (lado ? ing : '') + cartoes;
    h += '<div class="dobrar-linha agora-dobrar"><button type="button" class="dobrar-tudo" data-cabecas=".card > .rot" data-escopo="#app" data-min="1" hidden></button></div>';
    if (cartoes) h += `<div class="g-mosaico">${corpo}</div>`;
    else if (cs.some(r => r.off && r.html())) h += corpo + '<p class="vazio gr-todos-off">Todos os cartões estão escondidos. Mostre algum em Ordem dos cartões.</p>';
    else h += corpo + card('nada-agora', 'film', 'Nada esperando', `<p class="lead">Tudo o que está na lista já foi concluído.</p>
        <div class="acoes"><button class="btn nova" data-a="adicionar">${ic('plus', 'ic-s')}Adicionar</button></div>`);
    return h + botaoOrdem('agora');
  }

  /* ---------- Buscar */
  // 0.78.0: a Situação dos Filtros separa também o que está em andamento e o Acompanhando, como os cartões do Agora
  const sitDe = t => t.situacao === 'visto' ? 'visto' : acompanhandoJogo(t) ? 'acompanhando' : quieto(t) ? 'quero' : 'andamento';
  const ANDA = { serie: 'Vendo', jogo: 'Jogando', livro: 'Lendo' };
  function opsSit() {
    const l = ligados(), quais = l.includes(S.busca.tipo) ? [S.busca.tipo] : l, anda = quais.map(k => ANDA[k]).filter(Boolean);
    return [['quero', nomeSit('quero', quais), 'bookmark'], anda.length && ['andamento', anda.length > 1 ? 'Em andamento' : anda[0], 'play'],
      quais.includes('jogo') && ['acompanhando', 'Acompanhando', 'sparkles'], guarda() && ['visto', nomeSit('visto', quais), 'visto']].filter(Boolean);
  }
  /* 0.88.0 (a ideia OD-N03): os Streamings da casa, nas Opções: o que a pessoa marcou ou desmarcou manda; no resto, vale o que o GerencIA
     diz. Com algum marcado, O que ver hoje sorteia só o que está neles, e o Filtros das Mídias ganha o Dá para ver agora */
  const streamOn = n => { const a = S.e.ajustes, v = (a.servicos || {})[n]; return typeof v === 'boolean' ? v : (a.servicos_gerencia || []).includes(n); };
  const temStream = () => ligados().some(ehTV) && (S.e.streamings || []).some(streamOn);
  const nosDaCasa = t => ehTV(t.tipo) ? [...new Set(temOnde(t))].filter(streamOn) : [];
  // o livro e o jogo não têm streaming: num filtro só deles, o Dá para ver agora não aparece nem vale
  const soTV = () => !ligados().includes(S.busca.tipo) || ehTV(S.busca.tipo), cabeAgora = () => temStream() && soTV();
  const soAgora = () => S.busca.agora === '1' && cabeAgora();
  // 0.89.0: o Até da Idade: o título sem a idade fica de fora (e o jogo e o livro, que não têm); num filtro só deles, some
  const ateAgora = () => temIdade() && soTV() && IDADES.includes(S.busca.ate) ? S.busca.ate : '';
  function filtrados() {
    const b = S.busca, alvo = semAcento(b.texto.trim()), cat = catDaBusca(), sit = opsSit().some(([k]) => k === b.situacao) ? b.situacao : '', ag = soAgora(), ate = ateAgora();
    return S.e.titulos.filter(t => (!alvo || nomeTem(t, alvo))
      && (!b.tipo || t.tipo === b.tipo || !ligados().includes(b.tipo)) && (!b.quem || t.quem.includes(b.quem))
      && (!sit || sitDe(t) === sit) && (!ag || nosDaCasa(t).length > 0) && (!ate || ateIdade(t, ate)) && (!cat || (cat === 'sem' ? !catDe(t) : t.categoria === cat)));
  }
  // a categoria só vale com um tipo escolhido (ou um tipo só ligado)
  // 0.17.0: com as Categorias únicas, uma lista só vale para todos os tipos
  const unicas = () => !!S.e.ajustes.cat_unicas;
  function catDaBusca() {
    const l = ligados();
    return unicas() || l.length === 1 || l.includes(S.busca.tipo) ? S.busca.categoria : '';
  }
  // 0.3.0 (o dono: "a parte de filtros deixa no mesmo padrão dos outros apps"): a busca, o Filtros que fecha e abre (o
  // aparelho lembra) e as caixas de seleção lado a lado, como no InventarIA e no ResolvIA
  // 0.12.0 (PADROES.md): o Filtros fechado diz o que está escolhido em cada caixa (fora o «todos» do começo)
  function filtrosResumo(grupos) {
    const v = grupos.map(g => g.ativo).filter(Boolean);
    const t = v.length ? v.join(', ') : (grupos[0] ? grupos[0].todos : '');
    return t ? `<span class="filtros-val"> · ${esc(t)}</span>` : '';
  }
  // embaixo (0.75.0): o que o grupo abre depois dos botões (o De e o Até do Período). O id de cada botão é o que devolve o foco
  // a ele quando a tela se redesenha. O Período fica em quatro e três também no computador (o data-sc-grade do semcorte.js): os
  // sete numa linha só quebravam o nome de dois
  function filtroGrupo(k, ic_, rot, opcoes, atual, embaixo = '') {
    return `<div class="fg"><span class="fg-l">${ic(ic_, 'ic-s')}${esc(rot)}</span><div class="fg-ops" role="group" aria-label="${esc(rot)}"${k === 'g-periodo' ? ' data-sc-grade' : ''}>${opcoes.map(([v, n, extra, cor]) => `<button type="button" id="fs-${esc(k)}-${esc(v)}" class="f-chip${cor ? ' cor' : ''}${v === atual ? ' on' : ''}"${cor ? ` style="${estiloCor(cor)}"` : ''} data-a="filtro-set" data-k="${esc(k)}" data-v="${esc(v)}" aria-pressed="${v === atual}">${cor ? '<span class="dot"></span>' : extra || ''}${esc(n)}</button>`).join('')}</div>${embaixo}</div>`;
  }
  const opsTipo = () => [['', 'Todos', ic('layers', 'ic-s')]].concat(ligados().map(k => [k, NOMES[k], ic(IC_TIPO[k], 'ic-s')]));
  function telaBuscar() {
    const b = S.busca, e = S.e, tipos = ligados(), aberto = filtrosAbertos('odisseia-filtros');
    const tipoUm = unicas() ? tipos[0] : tipos.length === 1 ? tipos[0] : tipos.includes(b.tipo) ? b.tipo : '';
    const cats = tipoUm ? e.categorias[tipoUm] || [] : [];
    const grupos = [];
    const todos = tipos.map((k, i) => i ? NOMES[k].toLowerCase() : NOMES[k]), tipo = tipos.includes(b.tipo) ? b.tipo : '';
    // 0.74.0: todos os botões com o ícone da opção (ou o pontinho da cor), em colunas iguais
    const mini = n => ic(n, 'ic-s');
    if (tipos.length > 1) {
      grupos.push({ html: filtroGrupo('tipo', 'film', 'Tipo', opsTipo(), tipo), ativo: tipo ? NOMES[tipo] : '', todos: todos.slice(0, -1).join(', ') + ' e ' + todos[todos.length - 1] });
    }
    const sits = opsSit();
    if (sits.length > 1) {
      const ops = [['', 'Todas', mini('layers')], ...sits.map(([k, n, i]) => [k, n, mini(i)])], on = sits.find(([k]) => k === b.situacao);
      grupos.push({ html: filtroGrupo('situacao', 'bookmark', 'Situação', ops, on ? on[0] : ''), ativo: on ? on[1] : '', todos: 'Todas as situações' });
    }
    if (tipoUm) {
      const ops = [['', 'Todas', mini('layers')]].concat(cats.map(c => [c.id, c.nome, '', c.cor])).concat([['sem', 'Sem categoria', mini('x')]]);
      if (!cats.length) ops.push(['__criar', 'Criar categorias…', mini('plus')]);
      const catNome = b.categoria === 'sem' ? 'Sem categoria' : ((cats.find(c => c.id === b.categoria) || {}).nome || '');
      grupos.push({ html: filtroGrupo('categoria', 'tag', 'Categoria', ops, b.categoria), ativo: catNome, todos: 'Todas as categorias' });
    }
    if (e.ajustes.quem && e.pessoas.length > 1) {
      const ops = [['', 'Todos', mini('layers')]].concat(e.pessoas.map(p => [p.id, p.nome.split(' ')[0], corCron(p.id) ? '' : mini('user'), corCron(p.id)]));
      const pNome = ((e.pessoas.find(p => p.id === b.quem) || {}).nome || '').split(' ')[0];
      grupos.push({ html: filtroGrupo('quem', 'users', 'Quem', ops, b.quem), ativo: pNome, todos: 'Todas as pessoas' });
    }
    if (cabeAgora()) {  // 0.88.0
      const ag = soAgora();
      grupos.push({ html: filtroGrupo('agora', 'tv', 'Onde assistir', [['', 'Todos', mini('layers')], ['1', 'Dá para ver agora', mini('play')]], ag ? '1' : ''), ativo: ag ? 'Dá para ver agora' : '', todos: 'Em todo lugar' });
    }
    if (temIdade() && soTV()) {  // 0.89.0
      const ate = ateAgora();
      grupos.push({ html: filtroGrupo('ate', 'baby', 'Idade', [['', 'Todas', mini('layers')], ...opsIdade()], ate), ativo: ate && (ate === 'L' ? 'Livre' : `Até ${ate} anos`), todos: 'Todas as idades' });
    }
    const ts = ordenarPor(filtrados());
    let h = topo('Mídias');  // 0.78.0 (o dono: "BUscar renomear para Midias")
    if (e.nao_abriu) return h + cardNaoAbriu();
    h += `<section class="sbar"><div class="busca-linha"><label class="busca">${ic('search')}<input id="b-texto" type="search" placeholder="Procurar" aria-label="${procurarPor()}" value="${esc(b.texto)}" enterkeyhint="search" autocomplete="off"><kbd aria-hidden="true">/</kbd>${b.texto ? `<button class="limpar" data-a="b-limpar" aria-label="Limpar">${ic('x', 'ic-s')}</button>` : ''}</label>${DOBRAR_GRUPOS}</div>
      <div class="alto-card"><button class="filtros-h" tabindex="-1" data-a="filtros" aria-expanded="${aberto}">${ic('sliders', 'ic-s')}<span>Filtros${aberto ? '' : filtrosResumo(grupos)}</span>${ic('chev', 'ic-s seta')}</button>
      <div class="sfiltros-chips"${aberto ? '' : ' hidden'}>${grupos.map(g => g.html).join('')}</div>${ts.length ? altoLinhas(ts) : ''}</div></section>`;
    if (ts.length) return h + listaSel(ts, { mais1: true, sits: true, comSit: true, id: 'resultado' });
    // 0.74.0: sem nada para mostrar, o que houve e o próximo passo
    const [frase, bt] = !e.titulos.length ? ['A lista está vazia.', `<button class="btn nova" data-a="adicionar">${ic('plus', 'ic-s')}Adicionar</button>`]
      : grupos.some(g => g.ativo) ? ['Nenhum título com esses filtros.', `<button class="btn out" data-a="b-limpar-filtros">${ic('x', 'ic-s')}Limpar os filtros</button>`]
        : ['Nada com esse nome. Tente outra palavra.', `<button class="btn out" data-a="b-limpar">${ic('x', 'ic-s')}Limpar</button>`];
    return h + card('resultado', 'list', 'Títulos', `<p class="lead">${frase}</p><div class="acoes">${bt}</div>`, 'Títulos');
  }

  /* ---------- Vistos: o que está salvo como visto (jogado), numa aba para cada tipo (0.4.0, o dono: "não precisa ser
     histórico essa aba, pode ser aqui o que está salvo como visto"), com o filtro da categoria; o mais recente primeiro */
  const UNIDADE = { serie: ['série', 'séries'], filme: ['filme', 'filmes'], jogo: ['jogo', 'jogos'], livro: ['livro', 'livros'] };
  // 0.74.0: a mesma ordem dos tipos em toda tela: Filmes, Séries, Jogos e Livros
  const VISTOS = [['filme', 'Filmes', 'film', 'Filmes vistos', 'Nenhum filme visto'], ['serie', 'Séries', 'tv', 'Séries vistas', 'Nenhuma série vista'], ['jogo', 'Jogos', 'gamepad', 'Jogos jogados', 'Nenhum jogo jogado'], ['livro', 'Livros', 'book-open', 'Livros lidos', 'Nenhum livro lido']];
  function telaVistos() {
    if (S.e.nao_abriu) return topo('Concluídos') + cardNaoAbriu();
    const abas = VISTOS.filter(([k]) => ligados().includes(k));
    const [aba, nomeAba, icone, titulo, vazio] = abas.find(([k]) => k === S.hist) || abas[0];
    const cats = S.e.categorias[aba] || [], todos = S.e.titulos.filter(t => t.situacao === 'visto' && t.tipo === aba);
    const semCat = todos.some(t => !catDe(t)), fc = S.vcat[aba] || '', alvo = semAcento(S.vtexto.trim());
    const f = fc === 'sem' ? (semCat ? 'sem' : '') : cats.some(c => c.id === fc) ? fc : '';
    const ts = ordenarPor(todos.filter(t => (!f || (f === 'sem' ? !catDe(t) : t.categoria === f)) && (!alvo || nomeTem(t, alvo))));
    let h = topo('Concluídos') + (abas.length < 2 ? '' : barraAbas(abas.map(([k, n, i]) => `<button role="tab" aria-selected="${aba === k}" class="${aba === k ? 'on' : ''}" data-a="hist" data-v="${k}">${ic(i, 'ic-s')}${n}</button>`).join('')));
    if (!todos.length) return h + card('nada-visto', icone, vazio, `<p class="lead">O que a casa ${aba === 'jogo' ? 'jogou' : aba === 'livro' ? 'leu' : 'viu'} aparece aqui.</p>
      <div class="acoes"><button class="btn nova" data-a="adicionar">${ic('plus', 'ic-s')}Adicionar</button></div>`, 'nada-visto');
    // 0.12.0 (PADROES.md, "O alto das listas"): a categoria dentro do Filtros, que fecha (o aparelho lembra; fechado, a escolhida
    // ao lado), e o Agrupar por logo embaixo. 0.50.0 (o dono: "padroniza os botões"): a categoria numa caixa, como no Buscar e
    // nos Filtros dos outros apps (sem as pílulas com a bolinha). 0.74.0: o Procurar no alto, como em toda lista
    const vf = !filtrosAbertos('odisseia-vistos-filtros'), mini = n => ic(n, 'ic-s');
    const opsCat = [['', 'Todas', mini('layers')]].concat(cats.map(c => [c.id, c.nome, '', c.cor])).concat(cats.length && semCat ? [['sem', 'Sem categoria', mini('x')]] : []).concat(cats.length ? [] : [['__criar', 'Criar categorias…', mini('plus')]]);
    const ativoCat = f === 'sem' ? 'Sem categoria' : ((cats.find(c => c.id === f) || {}).nome || '');
    const grCat = [{ html: filtroGrupo('vcat', 'tag', 'Categoria', opsCat, f), ativo: ativoCat, todos: 'Todas as categorias' }];
    h += `<section class="sbar"><div class="busca-linha"><label class="busca">${ic('search')}<input id="v-texto" type="search" placeholder="Procurar" aria-label="${procurarPor(aba)}" value="${esc(S.vtexto)}" enterkeyhint="search" autocomplete="off"><kbd aria-hidden="true">/</kbd>${S.vtexto ? `<button class="limpar" data-a="v-limpar" aria-label="Limpar">${ic('x', 'ic-s')}</button>` : ''}</label>${DOBRAR_GRUPOS}</div>
      <div class="alto-card"><button class="filtros-h" id="vistos-filtros" tabindex="-1" data-a="vistos-filtros" aria-expanded="${!vf}">${ic('sliders', 'ic-s')}<span>Filtros${vf ? filtrosResumo(grCat) : ''}</span>${ic('chev', 'ic-s seta')}</button>
      <div class="sfiltros-chips"${vf ? ' hidden' : ''}>${grCat[0].html}</div>${ts.length ? altoLinhas(ts) : ''}</div></section>`;
    if (ts.length) return h + listaSel(ts, { unidade: UNIDADE[aba], nome: nomeAba, icone, id: 'vistos', comData: true, semTipo: true });
    const [frase, a, rot] = f ? ['Nenhum com essa categoria.', 'v-limpar-filtros', 'Limpar os filtros'] : ['Nada com esse nome. Tente outra palavra.', 'v-limpar', 'Limpar'];
    return h + card('vistos', icone, titulo, `<p class="lead">${frase}</p><div class="acoes"><button class="btn out" data-a="${a}">${ic('x', 'ic-s')}${rot}</button></div>`, 'vistos-' + aba);
  }

  /* ---------- Mais, Configurações e Sobre */
  // 0.27.0 (o dono: "se as opções aparecem na barra lateral na tela, não faz sentido aparecer no mais, ajustar isto em todos os
  // apps"): no computador, com a barra lateral à vista (`comLado`, o mesmo 1000 px do styles.css), o Mais deixa de fora a linha
  // cuja tela já está na barra (`telasDoLado`); no celular, tudo. Hoje a barra tem Agora, Buscar, Concluídos e Mais (e as
  // situações, que abrem o Buscar): nenhuma linha do Mais se repete, e Categorias, Configurações e Sobre ficam.
  // 0.51.1: no celular também, a linha cuja tela está na barra de baixo (os Gráficos, sem guardar o que foi concluído)
  /* ---------- 0.49.0 (o dono: "No odisseia tem que ter daí aba de gráficos e de relatório"): os Gráficos e o Relatório do
     OdisseIA, no Mais (no computador, na barra lateral, e o Mais não repete). A conta é a do servidor (relatorio.py), a
     mesma do PDF e da ferramenta graficos. Trocar o filtro não pisca: o de antes fica à vista, apagado se a espera passa de
     150 ms, até o novo chegar; o esqueleto só na primeira vez */
  // 0.75.0: as opções na ordem e com os nomes de todos os apps, mais o Outro, no fim (o PADROES.md, «O mesmo Período nos
  // Gráficos e no Relatório»)
  const G_PERIODOS = [['mes', 'Este mês'], ['mes-passado', 'Mês passado'], ['90d', 'Últimos 3 meses'], ['ano', 'Este ano'], ['12m', 'Último ano'], ['tudo', 'Tudo']];
  const REL_ITENS = 'odisseia-rel-itens';  // o Mostrar itens do Relatório (o aparelho lembra; desligado de início)
  const relItens = () => guardada(REL_ITENS) === '1';
  const telaGr = () => S.tela === 'graficos' || S.tela === 'relatorio';
  function grQuery(rel) {
    const q = new URLSearchParams();
    q.set('periodo', S.gr.periodo);
    if (S.gr.periodo === 'outro') { q.set('de', S.gr.de); q.set('ate', S.gr.ate); }
    if (ligados().includes(S.gr.tipo)) q.set('tipo', S.gr.tipo);
    if (rel && relItens()) q.set('itens', '1');
    return q.toString();
  }
  // o PDF na cor do app: a cor (o fundo das barras) e a tinta (a que se lê no branco)
  function pdfQuery() {
    const q = new URLSearchParams(grQuery(true)), st = document.documentElement.style;
    const cor = st.getPropertyValue('--accent').trim(), tinta = st.getPropertyValue('--accent-ink').trim();
    if (/^#[0-9a-f]{6}$/i.test(cor)) q.set('cor', cor);
    if (/^#[0-9a-f]{6}$/i.test(tinta)) q.set('tinta', tinta);
    return q.toString();
  }
  function carregarGr(forcar) {
    const g = S.gr, qs = grQuery(S.tela === 'relatorio'), rev = S.e.rev;
    if (!forcar && g.qs === qs && g.rev === rev && (g.dados || g.lendo || g.erro)) return;  // o erro fica até mudar o filtro ou a lista
    Object.assign(g, { qs, rev, lendo: true, erro: '' });
    api.get('graficos?' + qs).then(r => { if (g.qs === qs) { g.dados = r; g.lendo = false; if (telaGr()) render(); } })
      .catch(err => { if (g.qs === qs) { g.erro = err.message; g.lendo = false; if (telaGr()) render(); } });
  }
  // o Quantos de quantos (o PADROES.md): o anel de 44 px, o feito sobre o total; a parte (37%, 4,5%) vem do servidor, a mesma do PDF
  function anel(n) {
    const c = 2 * Math.PI * 15, v = Math.min(1, n.valor / Math.max(1, n.de));
    return `<span class="anel" role="img" aria-label="${n.valor} de ${n.de}"><svg viewBox="0 0 36 36" aria-hidden="true"><circle class="a-bg" cx="18" cy="18" r="15"/><circle class="a-fg" cx="18" cy="18" r="15" stroke-dasharray="${(v * c).toFixed(1)} ${c.toFixed(1)}" opacity="${Math.ceil(v)}"/></svg><b>${n.parte}</b></span>`;
  }
  // os números do resumo: o ícone num quadrado e o nome em cima, o número embaixo e uma linha curta
  const numG = n => `<div class="g-num${n.de != null ? ' com-anel' : ''}"><span class="g-num-ic" aria-hidden="true">${ic(n.icone)}</span><span class="g-num-n">${esc(n.nome)}</span><b>${n.valor}</b>${n.de != null ? anel(n) : ''}<small${n.sub ? '' : ' aria-hidden="true"'}>${esc(n.sub || '')}</small></div>`;
  // 0.53.0 (o estudo dos gráficos; o dono: «gráficos que realmente importam, que tragam coisas boas ou ruins»): cada gráfico
  // dos Gráficos com a frase do bom ou do ruim (a bolinha na cor do sinal); a fila × concluídos com as duas colunas de cada
  // mês; o que está parado com o Continuar (abre a ficha) e o Largar (tira da lista, depois do Sim), só nos Gráficos
  const grFrase = g => g.frase ? `<p class="g-frase s-${g.sinal}"><i aria-hidden="true"></i><span>${esc(g.frase)}</span></p>` : '';
  /* 0.78.0 (o dono, com o print dos Jogos sem plataforma: "nada de dentro dos gráficos opção de clicar, gráfico é gráfico, igual os outrros apps"): nada
     dentro dos cartões dos Gráficos e do Relatório se toca; os que não couberam, só quantos */
  const restoG = n => n < 1 ? '' : `<p class="g-mais">e mais ${n}</p>`;
  const grParados = g => (g.parados.length ? `<ul class="g-parados">${g.parados.map(x => `<li class="g-parado"><span class="g-parado-t">${ic(x.icone, 'ic-s')}<span><b>${esc(x.nome)}</b><small>${esc(x.onde)} · parado há ${esc(x.ha)}</small></span></span></li>`).join('')}</ul>` : '')
    + restoG(g.n - g.parados.length);
  function grDupla(g) {
    const mx = Math.max(1, ...g.colunas.flatMap(c => [c.n, c.entrou])), alt = v => (v ? Math.max(4, Math.round(v / mx * 100)) : 0);
    const txt = c => `${c.rotulo}/${c.ano}: entraram ${c.entrou}, concluídos ${c.n}`;
    return `<div class="g-cols dupla" role="img" aria-label="${esc(g.colunas.map(txt).join('; '))}">${g.colunas.map(c => `<div class="g-col" title="${esc(txt(c))}"><span class="g-col-t2"><i class="ent" style="height:${alt(c.entrou)}%"></i><i style="height:${alt(c.n)}%"></i></span><span class="g-col-m">${c.rotulo}</span></div>`).join('')}</div>
      <p class="g-legenda"><span><i class="ent"></i>Entraram ${g.entraram}</span><span><i></i>Concluídos ${g.total}</span></p>`;
  }
  // 0.58.0: o gráfico ainda sem dados diz quando aparece, no lugar do desenho
  const grCorpo = g => grFrase(g) + (g.vazio ? `<p class="vazio g-ainda">${esc(g.vazio)}</p>` : g.dupla ? grDupla(g) : g.parados ? grParados(g) : grCorpoAntes(g));
  function grCorpoAntes(g) {
    // 0.50.0 (o dono: "Separar quem vê mais bonito. Quem vê mais série, quem joga mais, etc."; o placar do CronologIA): a
    // bolinha na cor da pessoa com a inicial, o nome, a barra e quantos; o da frente marcado. Uma pessoa só, sem placar
    if (g.placar) {
      const un = n => n === 1 ? g.unidade[0] : g.unidade[1], av = l => `<span class="pav" aria-hidden="true">${esc(l.nome.charAt(0).toUpperCase())}</span>`;
      if (g.linhas.length === 1) { const l = g.linhas[0]; return `<div class="rank-um" style="${estiloCor(l.pcor)}">${av(l)}<b>${esc(l.nome)}</b><span class="rank-pts">${l.n}<small>${un(l.n)}</small></span></div>`; }
      const mx = Math.max(1, ...g.linhas.map(l => l.n));
      return `<div class="ranking">${g.linhas.map((l, i) => `<div class="rank-row${l.lider ? ' frente' : ''}" style="${estiloCor(l.pcor)}"><span class="rank-n">${i + 1}</span>${av(l)}<span class="rank-main"><b><span class="rank-nome">${esc(l.nome)}</span>${l.lider ? '<span class="rank-lead">Na frente</span>' : ''}</b><span class="rank-bar"><i style="width:${Math.max(4, Math.round(l.n / mx * 100))}%"></i></span></span><span class="rank-pts">${l.n}<small>${un(l.n)}</small></span></div>`).join('')}</div>`;
    }
    if (g.colunas) {  // os concluídos por mês, em colunas
      const mx = Math.max(1, ...g.colunas.map(c => c.n));
      return `<div class="g-cols" role="img" aria-label="${esc(g.colunas.map(c => `${c.rotulo} de ${c.ano}: ${c.n}`).join(', '))}">${g.colunas.map(c => `<div class="g-col" title="${esc(`${c.rotulo}/${c.ano}: ${c.n}`)}"><span class="g-col-n">${c.n || ''}</span><span class="g-col-t"><i style="height:${c.n ? Math.max(4, Math.round(c.n / mx * 100)) : 0}%"></i></span><span class="g-col-m">${c.rotulo}</span></div>`).join('')}</div>`;
    }
    const mx = Math.max(1, ...g.linhas.map(l => l.n));
    return `<div class="rel-bars">${g.linhas.map(l => `<div class="rel-bar${l.cor ? ' cor' : l.cor === '' ? ' sem' : ''}${l.n ? '' : ' zero'}"${l.cor ? ` style="${estiloCor(l.cor)}"` : ''}><div class="rel-bar-top"><b>${l.icone ? ic(l.icone, 'ic-s') : ''}${esc(l.nome)}</b><span>${l.n} · ${l.parte}</span></div>
      <div class="rel-track"><i class="rel-fill" style="width:${Math.max(4, Math.round(l.n / mx * 100))}%"></i></div></div>`).join('')}</div>`;
  }
  // 0.53.0: as plataformas e as categorias (o rel) só no Relatório (0.78.0: os gêneros nos dois); o aviso dos jogos sem plataforma nos dois
  // os nomes numa frase («Ana, Beto e mais 3»)
  const nomesG = (l, resto) => new Intl.ListFormat('pt-BR').format(resto > 0 ? [...l, 'mais ' + resto] : l);
  const grAlertas = d => (d.alertas || []).map(a => card('g-' + a.k, a.icone, esc(a.titulo), `<p class="g-frase s-ruim"><i aria-hidden="true"></i><span>${esc(a.texto)}</span></p>
    <p class="lead">${esc(nomesG(a.titulos.map(x => x.nome), a.n - a.titulos.length))}</p>`, 'g-' + a.k)).join('');
  /* 0.75.0 (o dono: "filtros por data também precisam de um Outro"): o Outro do Período abre o De e o Até embaixo dos botões, com
     as datas do que está na tela. Cada um é um botão que abre o mês logo embaixo dele (o campo de data dos outros apps, nunca a
     janela de data do celular); tocar no nome do mês mostra os meses do ano. Nada depois de hoje, e o Até não vem antes do De. */
  const MES_C = ['jan', 'fev', 'mar', 'abr', 'mai', 'jun', 'jul', 'ago', 'set', 'out', 'nov', 'dez'];
  const MES_L = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho', 'agosto', 'setembro', 'outubro', 'novembro', 'dezembro'];
  const DIA_L = ['domingo', 'segunda', 'terça', 'quarta', 'quinta', 'sexta', 'sábado'];
  // «1 a 15 de dez», «23 dez a 5 jan»; um dia só, «15 de dez»; com o ano quando não é o de agora (o datas_texto do relatorio.py)
  function datasTexto(de, ate) {
    const [a, b] = [de, ate].map(x => x.split('-').map(Number)), este = +hojeISO().slice(0, 4), ano = (x, antes) => x[0] === este ? '' : antes + x[0];
    if (a[0] === b[0] && a[1] === b[1]) return `${a[2]}${de === ate ? '' : ` a ${b[2]}`} de ${MES_C[b[1] - 1]}${ano(b, ' de ')}`;
    return [a, b].map(x => `${x[2]} ${MES_C[x[1] - 1]}${ano(x, ' ')}`).join(' a ');
  }
  const anoMes = (a, m) => { const d = new Date(a, m, 1); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`; };
  // 0.84.0: também na janela, para o Visto em (o S.cal, com a data nele)
  const calAgora = () => S.folha ? S.cal : S.gr.cal;
  function mesG(c) {
    const v = c.v || S.gr[c.qual], j = c.v ? '-j' : '', hj = hojeISO(), min = c.qual === 'ate' ? S.gr.de : '', [a, m] = c.mes.split('-').map(Number), marca = (sim, eHoje) => (sim ? ' on' : '') + (eHoje ? ' hoje' : '');
    const cab = (n, antes, depois, temAntes, temDepois, nome, dito) => `<div class="cal-cab"><button type="button" class="icbtn cal-nav" id="cal-antes${j}" data-a="cal-mes" data-v="${-n}" aria-label="${antes}"${temAntes ? '' : ' disabled'}>${ic('back')}</button><button type="button" class="cal-tit" id="cal-tit${j}" data-a="cal-meses" aria-label="${dito}">${nome}</button><button type="button" class="icbtn cal-nav" id="cal-depois${j}" data-a="cal-mes" data-v="${n}" aria-label="${depois}"${temDepois ? '' : ' disabled'}>${ic('chev')}</button></div>`;
    if (c.meses) return `<div class="cal" role="group" aria-label="Escolher o mês">${cab(12, 'Ano anterior', 'Próximo ano', min.slice(0, 4) < c.mes.slice(0, 4), hj.slice(0, 4) > c.mes.slice(0, 4), a, 'Voltar aos dias')}
      <div class="cal-meses">${MES_C.map((t, k) => { const x = anoMes(a, k); return `<button type="button" class="cal-m${marca(x === v.slice(0, 7), x === hj.slice(0, 7))}" data-a="cal-ir" data-v="${x}" aria-pressed="${x === v.slice(0, 7)}"${x > hj.slice(0, 7) || x < min.slice(0, 7) ? ' disabled' : ''}>${t}</button>`; }).join('')}</div></div>`;
    const dias = Array.from({ length: new Date(a, m, 0).getDate() }, (_, i) => {
      const x = `${c.mes}-${String(i + 1).padStart(2, '0')}`;
      return `<button type="button" class="cal-d${marca(x === v, x === hj)}" data-a="cal-dia" data-v="${x}" aria-pressed="${x === v}"${x === hj ? ' aria-current="date"' : ''} aria-label="${DIA_L[new Date(a, m - 1, i + 1).getDay()]}, ${i + 1} de ${MES_L[m - 1]} de ${a}"${x > hj || x < min ? ' disabled' : ''}>${i + 1}</button>`;
    });
    return `<div class="cal" role="group" aria-label="Escolher a data">${cab(1, 'Mês anterior', 'Próximo mês', min.slice(0, 7) < c.mes, hj.slice(0, 7) > c.mes, `${MES_L[m - 1][0].toUpperCase()}${MES_L[m - 1].slice(1)} de ${a}`, `${MES_L[m - 1]} de ${a}: escolher o mês`)}
      <div class="cal-grade">${DIA_L.map(t => `<span class="cal-s" aria-hidden="true">${t[0].toUpperCase()}</span>`).join('')}${'<span></span>'.repeat(new Date(a, m - 1, 1).getDay())}${dias.join('')}</div></div>`;
  }
  const grDatas = () => `<div class="fg-datas">${[['de', 'De'], ['ate', 'Até']].map(([q, t]) => {
    const aberto = !!S.gr.cal && S.gr.cal.qual === q;
    return `<div><button type="button" class="f-chip" id="g-${q}" data-a="g-data" data-v="${q}" aria-expanded="${aberto}">${ic('calendar', 'ic-s')}${t} ${datasTexto(S.gr[q], S.gr[q])}</button>${aberto ? mesG(S.gr.cal) : ''}</div>`;
  }).join('')}</div>`;
  const guardarPer = () => { guardar('odisseia-g-periodo', S.gr.periodo); guardar('odisseia-g-datas', JSON.stringify({ de: S.gr.de, ate: S.gr.ate })); };
  function grFiltro(k, v) {
    const g = S.gr, d = g.dados, hj = hojeISO();
    if (k === 'g-tipo') g.tipo = v;
    else {
      if (v === 'outro' && g.periodo !== v) Object.assign(g, { de: (d && d.de) || hj.slice(0, 8) + '01', ate: (d && d.ate) || hj });
      Object.assign(g, { periodo: v, cal: null });
      guardarPer();
    }
    render();
  }
  const focar = id => { const el = document.getElementById(id); if (el) el.focus({ preventScroll: true }); };
  // o mês redesenhado: o foco continua na seta tocada; quando ela apaga (ou o mês foi escolhido), vai para o nome do mês
  function pintarMes(muda) {
    Object.assign(calAgora(), muda);
    render();
    if (!document.activeElement || !document.activeElement.closest('.cal')) focar(S.folha ? 'cal-tit-j' : 'cal-tit');
  }
  // os filtros: o período e o tipo (com mais de um ligado), em botões (0.75.0); no Relatório, o Mostrar itens ao lado do Baixar PDF
  function grFiltros(rel) {
    const g = S.gr, tipos = ligados(), aberto = filtrosAbertos('odisseia-filtros'), outro = g.periodo === 'outro', tipo = tipos.includes(g.tipo) ? g.tipo : '';
    const ops = G_PERIODOS.map(([k, n]) => [k, n, ic('calendar', 'ic-s')]).concat([['outro', 'Outro', ic('nota', 'ic-s')]]);
    const grupos = [{ html: filtroGrupo('g-periodo', 'calendar', 'Período', ops, g.periodo, outro ? grDatas() : ''), ativo: outro ? datasTexto(g.de, g.ate) : G_PERIODOS.find(([k]) => k === g.periodo)[1] }];
    if (tipos.length > 1) grupos.push({ html: filtroGrupo('g-tipo', 'film', 'Tipo', opsTipo(), tipo), ativo: tipo ? NOMES[tipo] : '' });
    const dobrar = '<div class="dobrar-linha"><button type="button" class="dobrar-tudo" data-cabecas="#app .card > .rot" data-escopo="#app" hidden></button></div>';
    // 0.78.0 (o dono, com o print do Relatório: "cade opção de retrair? só dos filtros no caso dos relatórios"; "e o baixar pdf deve estar fora do retrair"; "igual o gerencia"):
    // o Filtros dos Gráficos, com o Mostrar itens dentro, e só o Baixar PDF fora dele, sempre à vista
    if (rel) grupos.push({ html: `<button type="button" class="btn out rel-sw" data-a="rel-itens" role="switch" aria-checked="${relItens()}"><span class="rel-sw-l">${ic('list', 'ic-s')}<span>Mostrar itens</span></span><span class="sw${relItens() ? ' on' : ''}" aria-hidden="true"></span></button>`, ativo: relItens() ? 'com os itens' : '' });
    const cartao = `<section class="sbar g-filtros"><div class="alto-card"><button class="filtros-h" tabindex="-1" data-a="filtros" aria-expanded="${aberto}">${ic('sliders', 'ic-s')}<span>Filtros${aberto ? '' : filtrosResumo(grupos)}</span>${ic('chev', 'ic-s seta')}</button>
      <div class="sfiltros-chips"${aberto ? '' : ' hidden'}>${grupos.map(x => x.html).join('')}</div></div></section>`;
    if (!rel) return dobrar + cartao;
    // 0.74.0: sem nenhum título no período, o Baixar PDF fica apagado; 0.87.0: com todos os cartões escondidos, também
    const nada = g.dados && !cartoesDe('relatorio').some(r => !r.off), pdf = ic('baixar', 'ic-s') + 'Baixar PDF';
    return `<div class="rep-tools">${cartao}${nada ? `<button type="button" class="btn pri rep-pdf" disabled>${pdf}</button>` : `<a class="btn pri rep-pdf" href="api/relatorio.pdf?${esc(pdfQuery())}" download="relatorio-da-jornada-${esc(hojeISO())}.pdf">${pdf}</a>`}</div>`;
  }
  // o de antes, apagado, enquanto o novo não chega (os blocos do #app ganham o .lendo e o aria-busy)
  const lendo = h => S.gr.lendo ? h.replace(/<(header|section|footer|div) class="(card|rel-cab|rel-marca|g-mosaico)/g, '<$1 aria-busy="true" class="lendo $2') : h;
  // o Resumo antes da primeira resposta (o esqueleto ou o erro) e sem nada no período
  const resumoG = corpo => card('g-resumo', 'layers', 'Resumo', corpo, 'g-resumo');
  function grEsperando() {
    if (S.gr.erro) return resumoG(deNovo(S.gr.erro, 'gr-de-novo'));
    return resumoG('<p class="sr-only">Fazendo as contas…</p><div class="skeleton" aria-busy="true" aria-hidden="true"><div class="skel-bar" style="width:42%"></div><div class="skel-bar" style="width:92%"></div><div class="skel-bar" style="width:70%"></div></div>');
  }
  const grVazio = () => resumoG(S.e.titulos.length ? '<p class="vazio">Nenhum título nesse período.</p>' : `<p class="lead">Os números aparecem com o primeiro título na lista.</p>
      <div class="acoes"><button class="btn nova" data-a="adicionar">${ic('plus', 'ic-s')}Adicionar</button></div>`);
  /* 0.61.0 (o dono: «falei para você fazer a ordem dos cards igual do resolvia que fica direto na aba lá embaixo num botão
     ordem dos cards»; «Tem que ficar na aba no botão lá debaixo»; «No resolvia também opção de inativar um card»; «E em
     todos os apps onde fizemos a ordem dos cards também deve ter o botão voltar ao original, o mesmo do resolvia»): a Ordem dos cartões
     do ResolvIA 2.165.3 no fim da aba. Os cartões (o Resumo, os alertas e os gráficos da aba) vêm na ordem guardada
     (graficos_ordem, a mesma para a casa toda; vazia, a de sempre; um cartão novo entra no lugar de sempre) e sem os
     escondidos (graficos_ocultos). 0.87.0 (o dono: "RELATORIOS DEIXAR TER ORDEM DOS CARTÕES EM TODOS OS APPS"): o Relatório tem
     a dele, com os gráficos que só ele mostra e a lista de cada tipo; o PDF sai igual (o ordenar_cartoes do relatorio.py). */
  function ordenarCartoes(ids, salvo) {
    const pos = new Map(salvo.map((id, i) => [id, i]));
    const out = ids.filter(id => pos.has(id)).sort((a, b) => pos.get(a) - pos.get(b));
    ids.forEach((id, i) => { if (!pos.has(id)) out.splice(Math.min(i, out.length), 0, id); });
    return out;
  }
  function grCotasApis() {
    const t = S.e && S.e.gb;
    if (!(t && t.chave && t.cota && t.cota.limite)) return '';
    const u = Math.max(0, Number(t.cota.usadas) || 0);
    const lim = Math.max(1, Number(t.cota.limite) || 1000);
    const rest = Math.max(0, Number(t.cota.restam != null ? t.cota.restam : lim - u) || 0);
    const pct = Math.min(100, Math.round((u * 100) / lim));
    const tom = pct >= 90 || rest === 0 ? ' erro' : pct >= 70 ? ' aviso' : '';
    const corpo = `<p class="g-frase">${pct >= 90 || rest === 0 ? 'Limite diário perto do fim.' : 'Consumo das integrações com limite diário.'}</p>
      <div class="api-cota${tom}"><div class="api-cota-top"><span class="api-cota-k">Livros (Google Books) · hoje</span><b class="api-cota-v">${u.toLocaleString('pt-BR')} de ${lim.toLocaleString('pt-BR')} buscas</b><span class="api-cota-r">restam ${rest.toLocaleString('pt-BR')}</span></div><div class="api-cota-bar" aria-hidden="true"><i style="width:${pct}%"></i></div></div>`;
    return card('g-cotas', 'gauge', 'Cotas das integrações', corpo, 'g-cotas');
  }
  function listaGr(d, rel) {
    const c = [{ id: 'resumo', icone: 'layers', nome: 'Resumo', largo: true, html: () => resumoG(`<div class="g-nums">${d.numeros.map(numG).join('')}</div>`) }];
    (d.alertas || []).forEach(a => c.push({ id: a.k, icone: a.icone, nome: a.titulo, largo: true, html: () => grAlertas({ alertas: [a] }) }));
    d.graficos.filter(g => rel || !g.rel).forEach(g => c.push({ id: g.k, icone: g.icone, nome: g.titulo, html: () => card('g-' + g.k, g.icone, esc(g.titulo), grCorpo(g), 'g-' + g.k) }));
    if (!rel && S.e && S.e.gb && S.e.gb.chave && S.e.gb.cota && S.e.gb.cota.limite) {
      c.push({ id: 'cotas', icone: 'gauge', nome: 'Cotas das integrações', html: () => grCotasApis() });
    }
    // os títulos vêm só com o Mostrar itens ligado (desligado, os de antes ficam apagados até a resposta)
    if (rel) (d.itens || []).forEach(s => c.push({ id: 'itens_' + s.tipo, icone: s.icone, nome: s.nome, largo: true, html: () => relItensHtml(s) }));
    return c;
  }
  const relItensHtml = s => card('r-' + s.tipo, s.icone, `${esc(s.nome)} <span class="cont">${s.titulos.length}</span>`, `<ul class="rel-list">${s.titulos.map(t => `<li><span class="rel-m"><b>${esc(t.nome)}${t.ano ? ` <span class="ano">${esc(t.ano)}</span>` : ''}</b>${t.categoria ? `<small><span class="cat-dot" style="${estiloCor(t.cor)}"></span>${esc(t.categoria)}</small>` : ''}</span><span class="rel-r${t.visto ? ' visto' : ''}">${esc(t.situacao)}${t.ep ? ` · ${esc(t.ep)}` : ''}<small>${esc(t.data)}</small></span></li>`).join('')}</ul>`, 'r-' + s.tipo);
  // 0.74.0: a mesma Ordem dos cartões nos Gráficos e no Agora (0.87.0: e no Relatório), cada tela com a sua ordem e os seus escondidos
  const cartoesGr = rel => { const d = S.gr.dados; return d && d.numeros[0].valor ? listaGr(d, rel) : []; };
  const ORDEM = {
    graficos: { ordem: 'graficos_ordem', ocultos: 'graficos_ocultos', texto: 'A ordem dos Gráficos e quais cartões aparecem, para todos da casa.', lista: () => cartoesGr(false) },
    relatorio: { ordem: 'relatorio_ordem', ocultos: 'relatorio_ocultos', texto: 'A ordem do Relatório e do PDF e quais cartões aparecem, para todos da casa.', lista: () => cartoesGr(true) },
    agora: { ordem: 'agora_ordem', ocultos: 'agora_ocultos', texto: 'A ordem do Agora e quais cartões aparecem, para todos da casa.', lista: listaAgora },
  };
  function cartoesDe(onde, padrao) {
    const o = ORDEM[onde], c = o.lista(), a = S.e.ajustes, oc = new Set(a[o.ocultos] || []), por = new Map(c.map(x => [x.id, x]));
    return ordenarCartoes(c.map(x => x.id), padrao ? [] : a[o.ordem] || []).map(id => Object.assign(por.get(id), { off: oc.has(id) }));
  }
  const botaoOrdem = onde => `<button type="button" class="ordem-fim" data-a="gr-ordem-abrir" data-v="${onde}">${ic('sliders-horizontal')}Ordem dos cartões</button>`;
  // a aba: o Resumo, os alertas e as listas do Relatório na largura toda, os gráficos em mosaico entre eles
  function grAba(onde) {
    let h = '', mos = '';
    const fecha = () => { if (mos) h += `<div class="g-mosaico">${mos}</div>`; mos = ''; };
    cartoesDe(onde).filter(r => !r.off).forEach(r => { if (r.largo) { fecha(); h += r.html(); } else mos += r.html(); });
    fecha();
    return h || '<p class="vazio gr-todos-off">Todos os cartões estão escondidos. Mostre algum em Ordem dos cartões.</p>';
  }
  // a janela: a frase, uma linha por cartão (o ícone, o nome, a alça e a chave Mostrar; o desligado, apagado) e, no pé, sempre
  // à vista, o Voltar à ordem de sempre (na ordem de sempre, desativado); ele volta só a ordem
  function folhaOrdem(f) {
    const onde = f.onde || 'graficos', rows = cartoesDe(onde), salvo = S.e.ajustes[ORDEM[onde].ordem] || [];
    const linhas = rows.map(r => `<li class="ord-linha${r.off ? ' off' : ''}" data-cartao="${esc(r.id)}"><span class="ord-ic" aria-hidden="true">${ic(r.icone)}</span><b class="ord-nome">${esc(r.nome)}</b>`
      + (rows.length > 1 ? `<button type="button" class="icbtn grip" data-arrasta="gr" tabindex="-1" aria-label="Arrastar ${esc(r.nome)}" title="Arrastar para mudar a ordem">${ic('grip-vertical')}</button>` : '')
      + `<button type="button" class="sw${r.off ? '' : ' on'}" data-a="gr-mostrar" data-v="${esc(r.id)}" role="switch" aria-checked="${!r.off}" aria-label="Mostrar ${esc(r.nome)}"></button></li>`).join('');
    return { titulo: 'Ordem dos cartões', icone: 'grip-vertical', corpo: `<p class="lead ord-nota">${ORDEM[onde].texto}</p><ol class="ord-lista">${linhas}</ol>`,
      pe: `<button type="button" class="btn out ord-voltar" data-a="gr-ordem-voltar"${salvo.length ? '' : ' disabled'}>${ic('rotate-ccw', 'ic-s')}Voltar à ordem de sempre</button>` };
  }
  async function salvarGr(corpo) {
    try { S.e.ajustes = (await api.post('ajustes', corpo)).ajustes; render(); } catch (err) { toast(err.message); }
  }
  // o cartão solto no lugar de outro; os guardados que a aba não tem agora (outro filtro, o Mostrar itens desligado) continuam
  // depois do mesmo cartão de antes (0.87.1: iam para o fim da ordem)
  function soltarCartao(id, para) {
    const onde = (S.folha && S.folha.onde) || 'graficos', chave = ORDEM[onde].ordem;
    const ids = cartoesDe(onde).map(r => r.id), i = ids.indexOf(id), j = ids.indexOf(para);
    if (i < 0 || j < 0 || i === j) return;
    ids.splice(i, 1);
    ids.splice(j, 0, id);
    const salvo = S.e.ajustes[chave] || [], resto = salvo.filter(x => !ids.includes(x));
    const igual = !resto.length && ids.join() === cartoesDe(onde, true).map(r => r.id).join();
    resto.forEach(x => ids.splice(ids.indexOf(salvo[salvo.indexOf(x) - 1]) + 1, 0, x));
    salvarGr({ [chave]: igual ? [] : ids });
  }
  /* O PADROES.md, «Mudar a ordem é arrastar e soltar»: a alça (o .grip com o data-arrasta) leva a linha, as outras abrem
     espaço e o soltar grava a ordem nova. Pelo ponteiro (o dedo e o mouse), como o _cardDragStart do ResolvIA. 0.87.1: perto
     da borda, a janela rola sozinha (com as listas do Relatório na ordem, a última linha não chegava ao alto num gesto só). */
  function arrastarLinha(ev, grip) {
    const linha = grip.closest('[data-cartao]');
    if (!linha || ev.button > 0) return;
    const linhas = [...linha.parentElement.children].filter(x => x.hasAttribute('data-cartao')), de = linhas.indexOf(linha);
    if (linhas.length < 2) return;
    ev.preventDefault();
    const sc = linha.closest('.folha-corpo'), pe = sc.querySelector(':scope > .folha-pe'), sc0 = sc.scrollTop;
    const fundo = sc.scrollHeight - sc.clientHeight;  // medido antes: a linha que passa do pé faria a janela crescer
    const rects = linhas.map(r => r.getBoundingClientRect()), meios = rects.map(r => r.top + r.height / 2), st = { y: ev.clientY, ly: ev.clientY, alvo: de, raf: 0 };
    try { grip.setPointerCapture(ev.pointerId); } catch (e) { /* sem captura */ }
    linha.classList.add('arrastando');
    linhas.forEach((r, i) => i !== de && r.classList.add('abrindo'));
    const pos = () => {
      const dy = st.ly - st.y + sc.scrollTop - sc0;
      linha.style.transform = `translateY(${dy}px)`;
      let t = 0;
      for (let i = 0; i < linhas.length; i++) if (i !== de && meios[i] < meios[de] + dy) t++;
      st.alvo = t;
      linhas.forEach((r, i) => {
        if (i === de) return;
        const vai = de < t && i > de && i <= t ? -1 : t < de && i >= t && i < de ? 1 : 0;
        r.style.transform = vai ? `translateY(${vai * rects[de].height}px)` : '';  // o espaço é o da linha levada
      });
    };
    // a borda é a do título, em cima, e a dos botões presos, embaixo; só para o lado em que a linha foi
    const rolar = () => {
      const c = sc.getBoundingClientRect(), cima = c.top + 48, baixo = Math.min(c.bottom, pe.getBoundingClientRect().top) - 48;
      const falta = st.ly < Math.min(st.y, cima) ? st.ly - cima : st.ly > Math.max(st.y, baixo) ? st.ly - baixo : 0;
      const para = Math.max(0, Math.min(fundo, sc.scrollTop + Math.sign(falta) * Math.min(10, Math.ceil(Math.abs(falta) / 6))));
      if (falta && para !== sc.scrollTop) { sc.scrollTop = para; pos(); }
      st.raf = requestAnimationFrame(rolar);
    };
    st.raf = requestAnimationFrame(rolar);
    const mover = e => { st.ly = e.clientY; pos(); };
    const fim = () => {
      cancelAnimationFrame(st.raf);
      grip.removeEventListener('pointermove', mover); grip.removeEventListener('pointerup', fim); grip.removeEventListener('pointercancel', fim);
      linhas.forEach(r => { r.style.transform = ''; r.classList.remove('arrastando', 'abrindo'); });
      if (st.alvo !== de) soltarCartao(linha.dataset.cartao, linhas[st.alvo].dataset.cartao);
    };
    grip.addEventListener('pointermove', mover);
    grip.addEventListener('pointerup', fim);
    grip.addEventListener('pointercancel', fim);
  }
  document.addEventListener('pointerdown', ev => {
    const g = ev.target.closest && ev.target.closest('.grip[data-arrasta]');
    if (g) arrastarLinha(ev, g);
  });
  function telaGraficos() {
    const alto = topo('Gráficos', comLado() || !guarda() ? '' : 'Mais');  // 0.51.1: na barra, sem o Voltar
    if (S.e.nao_abriu) return alto + cardNaoAbriu();  // 0.75.2: os zeros de uma casa vazia não são verdade
    carregarGr();
    const d = S.gr.dados, h = alto + grFiltros(false);
    if (!d) return h + grEsperando();
    return h + lendo(d.numeros[0].valor ? grAba('graficos') + botaoOrdem('graficos') : grVazio());
  }
  // o Relatório (0.62.2; antes «Relatório da jornada»; o modelo é o #/relatorio do InventarIA): o cabeçalho dos relatórios dos apps, os números, os
  // gráficos, os títulos de cada tipo (o Mostrar itens) e a marca da CorrerIA Code; o PDF sai igual
  const telaRelatorio = () => semFechar(telaRelatorioCorpo);
  function telaRelatorioCorpo() {
    const alto = topo('Relatório', comLado() ? '' : 'Mais');
    if (S.e.nao_abriu) return alto + cardNaoAbriu();
    carregarGr();
    const d = S.gr.dados, h = alto + grFiltros(true);
    if (!d) return h + grEsperando();
    const tem = d.numeros[0].valor;
    return h + lendo(`<header class="rel-cab">${ICONE_APP}<div class="rel-cab-t"><p class="rel-app"><span class="sb-wm">Odisse<span>IA</span></span> · filmes, séries, jogos e livros</p>
        <h2 class="rel-tit">Relatório</h2><p class="rel-meta">${esc(d.contagem)} · ${esc(d.quando)}</p></div></header>
      ${tem ? grAba('relatorio') : grVazio()}
      <footer class="rel-marca"><span class="rel-raio" aria-hidden="true">${ic('zap')}</span><span><b class="sb-wm">Correr<span>IA</span> Code</b><small>desenvolvimento de softwares</small></span></footer>`) + (tem ? botaoOrdem('relatorio') : '');
  }
  // no computador, os gráficos (e os cartões do Agora) em duas colunas, em mosaico (o do GerencIA): cada um na coluna mais
  // curta, sem buraco; as linhas da grade têm 2 px e cada cartão ocupa as da altura dele; no fim, o último de cada coluna
  // estica até o mais comprido
  const MOSAICO_LINHA = 2;
  function mosaicoG() { document.querySelectorAll('#app .g-mosaico').forEach(g => mosaicoGrade(g)); }
  let MOS_T = 0;
  addEventListener('resize', () => { clearTimeout(MOS_T); MOS_T = setTimeout(mosaicoG, 120); });
  // 0.76.0: o ingresso do Agora sozinho na coluna dele cresce até o fim da coluna do lado; se fosse deixar de parecer um
  // ingresso, vai para a largura toda (o inteiro), com os cartões embaixo
  function mosaicoGrade(g, inteiro) {
    const cards = [...g.children].filter(c => !c.hidden), ing = cards.find(c => c.classList.contains('ingresso'));
    // 0.78.0: um .largo (os três Quero) corta o mosaico em trechos, e as duas colunas de cada um terminam juntas; o cartão sozinho no trecho dele e o
    // ingresso sem ninguém ao lado ocupam a largura toda: nada solto no vazio
    const largo = c => c.classList.contains('largo'), trechos = [[]];
    if (ing && cards.length > 1 && largo(cards[cards.indexOf(ing) + 1] || ing)) inteiro = true;
    cards.forEach(c => { if (largo(c) || (inteiro && c === ing)) trechos.push([]); else trechos[trechos.length - 1].push(c); });
    cards.forEach(c => { c.style.removeProperty('--mos'); c.classList.remove('mos-so'); });
    trechos.forEach(x => { if (x.length === 1) x[0].classList.add('mos-so'); });
    g.classList.remove('mos-on');
    g.classList.toggle('mos-um', cards.length - (inteiro ? 1 : 0) < 2);
    if (ing) ing.classList.toggle('inteiro', !!inteiro);
    if (ing && !ing.dataset.nivel) ing.style.removeProperty('min-height');
    if (cards.length < 2 || getComputedStyle(g).gridTemplateColumns.split(' ').length < 2) return;
    g.classList.add('mos-on', 'medindo');
    const vao = parseFloat(getComputedStyle(g).getPropertyValue('--mos-vao')) || 0;
    const span = new Map(cards.map(c => [c, Math.max(1, Math.ceil((c.getBoundingClientRect().height + vao) / MOSAICO_LINHA))]));
    g.classList.remove('medindo');
    span.forEach((n, c) => c.style.setProperty('--mos', n));
    // o último de cada coluna, em cada trecho
    const verFins = () => trechos.filter(x => x.length).map(x => {
      const ult = new Map();
      x.forEach(c => { const r = c.getBoundingClientRect(), k = Math.round(r.left); if (!ult.has(k) || r.bottom > ult.get(k).b) ult.set(k, { c, b: r.bottom }); });
      return { us: [...ult.values()], max: Math.max(...[...ult.values()].map(u => u.b)) };
    });
    let fins = verFins();
    if (ing && !inteiro && fins.some(f => f.us.some(u => u.c === ing && f.max > u.b))) {
      const r = ing.getBoundingClientRect(), f = fins.find(x => x.us.some(u => u.c === ing));
      if (f.max - r.top > Math.min(320, r.width / 1.5)) { mosaicoGrade(g, true); return; }
    }
    /* 0.78.0 (o dono, com o print do Agora fechado: "card desalinahdos, n~so pode acontecer nunca"): o cartão embaixo do ingresso começa na altura de
       um da outra coluna. Com o nome comprido, o ingresso passa dos dois cartões fechados e cresce até o seguinte */
    if (ing && !inteiro && !ing.dataset.nivel) {
      const r = ing.getBoundingClientRect(), fim = r.bottom + vao, topos = cards.map(c => c.getBoundingClientRect()).filter(c => Math.abs(c.left - r.left) > 1).map(c => c.top);
      const n = Math.round((Math.min(...topos.filter(y => y >= fim - 1)) - fim) / MOSAICO_LINHA);
      if (n > 0 && n * MOSAICO_LINHA <= 100) {
        ing.style.minHeight = `${r.height + n * MOSAICO_LINHA}px`; ing.dataset.nivel = '1';
        mosaicoGrade(g); delete ing.dataset.nivel; return;
      }
    }
    // dois cartões lado a lado que terminariam quase juntos terminam juntos, e os de baixo começam na mesma linha
    trechos.forEach(x => x.forEach(c => {
      if (c === ing || c.classList.contains('fechada')) return;
      const r = c.getBoundingClientRect(), falta = x.map(o => o.getBoundingClientRect()).filter(o => Math.abs(o.left - r.left) > 1).map(o => o.bottom - r.bottom).filter(d => d > 1 && d <= 24);
      if (!falta.length) return;
      span.set(c, span.get(c) + Math.round(Math.min(...falta) / MOSAICO_LINHA));
      c.style.setProperty('--mos', span.get(c));
    }));
    fins = verFins();
    fins.forEach(f => f.us.forEach(({ c, b }) => {
      const n = Math.round((f.max - b) / MOSAICO_LINHA);
      if (n > 0 && !c.classList.contains('fechada')) c.style.setProperty('--mos', span.get(c) + n);
    }));
  }
  // 0.74.0 (o PADROES.md, «Mais»): primeiro as telas do app, depois os Gráficos e o Relatório, como nos outros apps
  const MAIS = [['pesquisas', 'ir-pesquisas', 'sparkles', 'Pesquisas da IA', 'Novidades dos jogos, pela internet.'],  // 0.52.0: só com as Novidades dos jogos
    ['biblioteca', 'ir-biblioteca', 'library', 'Biblioteca de jogos', 'Os jogos das lojas, as horas e os preços.'],  // 0.54.0: só com uma loja ligada
    ['categorias', 'ir-categorias', 'tag', 'Categorias', 'Para agrupar os títulos, cada uma com a sua cor.'],
    ['graficos', 'ir-graficos', 'chart', 'Gráficos', 'O que está parado, o que espera há muito tempo e quem vê mais.'],
    ['relatorio', 'ir-relatorio', 'relatorio', 'Relatório', 'Os gráficos, os gêneros, as plataformas e os títulos, em PDF.'],
    ['config', 'ir-config', 'ajustes', 'Configurações', 'Integrações, dados, aparência e opções.'], ['sobre', 'sobre', 'info', 'Sobre', 'CorrerIA Code, os apps e o GitHub.']];
  function telaMais() {
    const linha = ([k, a, icone, titulo, txt]) => `<button class="linha" data-a="${a}" data-tela="${k}"><span class="rot-ic">${ic(icone)}</span><span class="linha-t"><b>${titulo}</b><small>${txt}</small></span>${ic('chev', 'ic-s chev')}</button>`;
    const lado = comLado() ? telasDoLado() : new Set(navItens().map(([k]) => k));
    return topo('Mais') + `<section class="card linha-card">${MAIS.filter(([k]) => !lado.has(k) && (k !== 'pesquisas' || novOn()) && (k !== 'biblioteca' || bibOn())).map(linha).join('')}</section>
      <p class="mais-ver"><b>Odisse<span class="ia">IA</span></b><small>v${esc(S.e.versao)} · ${O_QUE_E}</small></p>`;  // 0.23.2 (o dono: "Coloca a versão e objetivo e não coisas técnicas"): o nome, a versão e o que o app é (a linha dele no Sobre)
  }
  /* ---------- 0.52.0 (o dono, com o print da ficha de um jogo: "Criar opção para novidades para que a IA veja as novidades do
     jogo, ter uma aba de pesquisas com ia e lá vai aparecer lá os jogos com novidades e opção de buscar as novidades, igual o
     pesquisar por ia do inventaria"): Mais › Pesquisas da IA › Novidades, a seção Novidades na ficha do jogo e, em Opções, as
     Novidades dos jogos ("E na tela de config poder definir a cada x tempo receber alerta as novidades e quem recebe"). O
     modelo é o das Novidades do InventarIA: o que a IA achou fica no servidor, e a lista e a ficha leem dali, sem chamar a IA */
  const novOn = () => !!(S.e && S.e.ajustes.ia && S.e.ajustes.novidades && S.e.ajustes.tipos.jogo);
  const NOV_TIPO = { atualizacao: 'Atualização', temporada: 'Temporada', expansao: 'Expansão', evento: 'Evento', servidores: 'Fim dos servidores', anuncio: 'Anúncio', outro: 'Novidade' };
  const NOV_GRANDES = ['temporada', 'expansao', 'servidores'];
  const NOV_HORAS = Array.from({ length: 48 }, (_, k) => `${String(k >> 1).padStart(2, '0')}:${k % 2 ? '30' : '00'}`);
  const MES = ['jan.', 'fev.', 'mar.', 'abr.', 'maio', 'jun.', 'jul.', 'ago.', 'set.', 'out.', 'nov.', 'dez.'];
  const novData = d => { const [y, m, dd] = String(d).split('-'); return dd ? `${+dd} ${MES[+m - 1]} ${y}` : m ? `${MES[+m - 1]} ${y}` : y; };
  const novDe = id => (S.nov && S.nov.jogos.find(j => j.id === id)) || null;
  const novNovas = r => ((r && r.novidades) || []).filter(x => x.nova).length;
  const novTotal = r => ((r && r.novidades) || []).length;
  const quandoNov = iso => (iso ? dia(iso.slice(0, 10)) : '');
  /* 0.75.0 (o dono, do número do Agora: "tudo que eu preciso tomar alguma ação"; "tem que mostrar no agora também as novidades
     pendentes de leitura lá das pesquisas por IA"): as novidades por ler dos jogos acompanhados ({id: quantas}, que o servidor
     manda no estado, no /api/rev e nas rotas das novidades) são as linhas do cartão Novidades para ler, e quantas linhas ele
     tem é o número ao lado do Agora (nada mais do Agora daqui pede uma ação). O cartão escondido na Ordem dos cartões não conta.
     porNovas: devolve se mudou; as da ficha que acabou de abrir já não contam, com o servidor ainda gravando */
  function porNovas(m) {
    const n = Object.fromEntries(Object.entries(m || {}).filter(([id]) => !S.novLidas.has(id))), mudou = JSON.stringify(n) !== JSON.stringify(S.novas);
    S.novas = n;
    return mudou;
  }
  const porNov = r => { S.nov = r; porNovas(r.novas); };
  const novasLer = () => (novOn() ? S.e.titulos.filter(t => S.novas[t.id]) : []);
  const numeroAgora = () => (S.e.nao_abriu || (S.e.ajustes.agora_ocultos || []).includes('novidades') ? 0 : novasLer().length);
  const SKEL = '<p class="sr-only">Carregando…</p><div class="skeleton" aria-busy="true" aria-hidden="true"><div class="skel-bar" style="width:52%"></div><div class="skel-bar" style="width:86%"></div></div>';
  function carregarNov(forcar) {
    // deu erro: fica o erro (sem pedir de novo a cada desenho); abrir as Pesquisas da IA de novo tenta outra vez
    if (!novOn() || S.novPedindo || ((S.nov || S.novErro) && !forcar)) return S.novPedindo;
    S.novPedindo = api.get('novidades').then(r => { porNov(r); S.novErro = ''; return true; }, err => { S.novErro = err.message; return false; })
      .finally(() => { S.novPedindo = false; vigiarNov(); render(); });
    return S.novPedindo;  // 0.75.0: quem espera por ele sabe se veio
  }
  // a conferência de todos roda no servidor: a tela pergunta como vai, de 2 em 2 segundos, até acabar
  function vigiarNov() {
    clearTimeout(S.novTimer);
    if (S.nov && S.nov.job.ativo) S.novTimer = setTimeout(() => carregarNov(true), 2000);
  }
  // abriu um jogo com novidade nova: ela deixa de ser nova (a ficha aberta ainda mostra o Novo desta vez; a lista, ao fechar).
  // 0.75.0: a linha do Agora e o número caem na hora; se o que este aparelho tem não é o de agora, ele lê antes de marcar, para
  // a ficha mostrar o que é novo. Não gravou: a próxima conferida da revisão traz a linha de volta
  async function novVisto(id) {
    const j = novDe(id), n = S.novas[id] || 0, daqui = j ? novNovas(j.res) : 0;
    if (!novOn() || (!n && !daqui)) return;
    S.novLidas.add(id);
    delete S.novas[id];
    if ((j && daqui === n) || await carregarNov(true)) await api.post('novidades', { acao: 'visto', id }).then(() => { S.novSujo = true; }).catch(() => {});
    S.novLidas.delete(id);
  }
  /* 0.78.0 (o dono: "no agora do odisseia tem que mostrar as novidades de jogos pendentes de leitura"): a novidade conta como
     lida quando aparece na tela. Antes, abrir a ficha já contava, também com a seção Novidades fechada ou lá embaixo, e ela
     saía do Agora sem ninguém ver. Pelo Agora e pelas Pesquisas da IA, a ficha abre direto na seção */
  let NOV_OLHO = null;
  function olharNov(f, corpo) {
    if (NOV_OLHO) NOV_OLHO.disconnect();
    const c = f.tipo === 'titulo' && corpo.querySelector('.nov-campo'), n = c ? S.novas[f.id] || 0 : 0, daqui = c ? novNovas((novDe(f.id) || {}).res) : 0;
    const li = c && c.querySelector('.nov-lista > li');
    // rola até a seção; se a lista ainda está chegando, de novo com ela na tela (a seção curta não chegava ao alto)
    if (c && f.nov && !f.novRolou) { f.novRolou = !!(li || S.novErro || (S.nov && (!n || f.novConta === n))); c.scrollIntoView({ block: 'start' }); }
    // o que este aparelho tem não é o de agora: lê de novo, uma vez para cada conta, para a lista ter o que é novo
    if (n && S.nov && !S.novErro && f.novConta !== n && daqui !== n) { f.novConta = n; carregarNov(true); }
    if (!li || !(n || (daqui && !f.novLeu))) return;  // a conta do estado ou, sem ela, a da lista (uma vez por janela)
    const olho = NOV_OLHO = new IntersectionObserver(xs => {
      if (!xs.some(x => x.intersectionRatio >= .5)) return;
      olho.disconnect();
      f.novLeu = true;
      novVisto(f.id);
      render();  // a linha do Agora e o número saem na hora
    }, { threshold: .5 });
    olho.observe(li);
  }
  function listaNov(r) {
    const l = r.novidades || [];
    return (l.length ? `<ul class="nov-lista">${l.map(x => `<li><div class="nov-meta">${x.nova ? '<span class="tag novo">Novo</span>' : ''}<span class="tag${NOV_GRANDES.includes(x.tipo) ? ' grande' : ''}">${esc(NOV_TIPO[x.tipo] || 'Novidade')}</span>${x.data ? `<span class="nov-data">${esc(novData(x.data))}</span>` : ''}</div>
        <b>${esc(x.titulo)}</b>${x.resumo ? `<p>${esc(x.resumo)}</p>` : ''}${site(esc(x.fonte_url), `${ic('globe', 'ic-s')}${esc(x.site)}`)}</li>`).join('')}</ul>`
      : '<p class="vazio">Nada novo nos últimos 6 meses.</p>') + `<p class="credito">Buscado ${esc(quandoNov(r.at))}, pela IA na internet.</p>`;
  }
  // na ficha do jogo: o que já foi achado aparece direto; Buscar novidades (ou Buscar de novo) procura ali mesmo, e o
  // Acompanhar ou o Deixar de fora diz se a conferência de todos olha para ele
  function campoNovidades(t) {
    if (t.tipo !== 'jogo' || !novOn()) return '';
    carregarNov();
    const j = novDe(t.id), r = j && j.res, busy = S.novBusca === t.id;
    const corpo = busy ? `<p class="vazio">Procurando novidades na internet…</p>${SKEL}` : !S.nov ? (S.novErro ? deNovo(S.novErro, 'nov-de-novo') : SKEL)
      : r ? listaNov(r) : `<p class="vazio">${j && j.acompanhado ? 'Ainda não conferido.' : 'Fora das novidades. Marque Acompanhando para conferir este jogo.'}</p>`;
    const apagarBt = !S.nov ? '' : `<button class="btn perigo" data-a="nov-apagar" data-id="${t.id}"${busy || !r ? ' disabled' : ''}>${ic('trash', 'ic-s')}Apagar</button>`;
    const nv = novNovas(r), tt = novTotal(r);
    return `<div class="campo nov-campo" data-resumo="${!r ? '' : nv ? plural(nv, 'nova', 'novas') : tt ? plural(tt, 'novidade', 'novidades') : 'nada novo'}">${lbl('sparkles', 'Novidades')}${corpo}
      <div class="acoes dois"><button class="btn out" data-a="nov-buscar" data-id="${t.id}"${busy || !S.nov ? ' disabled' : ''}>${ic('refresh', 'ic-s')}${r ? 'Buscar de novo' : 'Buscar novidades'}</button>${apagarBt}</div></div>`;
  }
  // Mais › Pesquisas da IA: a aba Novidades (a única por enquanto: sem a barra das abas, como no InventarIA com uma só).
  // 0.68.0 (o dono, com o print do Conferir novidades: "igual pesquisas da IA, ter a opção só os que faltam a opção de deletar
  // as novidades, campo de pesquisar, campo de fechar tudo e abrir tudo, tirar o conferir tudo de verde"): como no InventarIA,
  // o Procurar no alto com o Abrir tudo e o Fechar tudo à direita; no Conferir novidades, o Todos e o Os que faltam, os dois
  // de contorno; e o cartão Limpar. Procurando, só as listas (sem o Conferir e o Limpar)
  function telaPesquisas() {
    carregarNov();
    const h = topo('Pesquisas da IA', 'Mais') + campoBusca('pesq', 'Procurar nas pesquisas', DOBRAR_CARTOES), N = S.nov;
    if (!N) return h + card('nov-jogos', 'gamepad', 'Novidades dos jogos', S.novErro ? deNovo(S.novErro, 'nov-de-novo') : SKEL);
    const porId = new Map(S.e.titulos.map(t => [t.id, t]));
    const rank = j => (novNovas(j.res) ? 0 : novTotal(j.res) ? 1 : !j.res ? 2 : 3);
    const ordem = (a, b) => rank(a) - rank(b) || novNovas(b.res) - novNovas(a.res) || porId.get(a.id).nome.localeCompare(porId.get(b.id).nome, 'pt-BR');
    const seg = N.jogos.filter(j => j.acompanhado && porId.has(j.id)).sort(ordem);
    const fora = N.jogos.filter(j => !j.acompanhado && j.escolha === false && porId.has(j.id)).sort(ordem);
    const sub = j => {
      const r = j.res, k = novNovas(r), n = novTotal(r);
      return esc(`${!r ? 'Ainda não conferido' : k ? `${plural(k, 'nova', 'novas')} de ${n}` : n ? plural(n, 'novidade', 'novidades') : 'Nada novo'}${r ? ` · ${quandoNov(r.at)}` : ''}`);
    };
    const linha = j => linhaTit(porId.get(j.id), { sub: sub(j), dest: novNovas(j.res) > 0 });
    const lista = (seg.length ? `<ul class="titulos">${seg.map(linha).join('')}</ul>` : '<p class="vazio">Nenhum jogo acompanhado. Os jogos em Quero jogar entram sozinhos. Para outro, marque Acompanhando na ficha do jogo.</p>')
      + (fora.length ? `<details class="nov-fora"${S.novForaAberto ? ' open' : ''}><summary>${ic('chev', 'ic-s')}${ic('archive', 'ic-s')}Deixados de fora (${fora.length})</summary><ul class="titulos">${fora.map(linha).join('')}</ul></details>` : '');
    const job = N.job, u = N.ultima;
    const status = job.ativo ? `<p class="status manual" role="status">Conferindo… ${job.feitos} de ${job.total || '…'}</p>`
      : job.erro ? `<p class="status erro" role="status">${esc(job.erro)}</p>`
      : u ? `<p class="status" role="status">${esc(`Última conferência ${quandoNov(u.at)}: ${plural(u.jogos, 'jogo', 'jogos')}, ${u.com ? plural(u.com, 'com novidade nova', 'com novidade nova') : 'nada novo'}.`)}</p>` : '';
    const dis = job.ativo || !seg.length ? ' disabled' : '', achou = N.jogos.some(j => j.res);
    const limpar = S.conf === 'nov-limpar' ? confirma('Apagar as novidades achadas de todos os jogos?', 'nov-limpar', 'trash', 'Limpar novidades', '', 'perigo')
      : `<div class="acoes"><button class="btn perigo" data-a="conf" data-v="nov-limpar"${job.ativo || !achou ? ' disabled' : ''}>${ic('trash', 'ic-s')}Limpar novidades</button></div>`;
    return h + card('nov-jogos', 'gamepad', `Novidades dos jogos <span class="cont">${seg.length}</span>`, lista, 'Novidades dos jogos')
      + card('nov-conferir', 'sparkles', 'Conferir novidades', `<p class="lead">A IA acha as atualizações, temporadas, expansões, eventos e o fim dos servidores dos jogos acompanhados, até ${N.limite} por vez.</p>${status}
        <div class="acoes dois"><button class="btn out" data-a="nov-conferir" data-todos="1"${dis}>${ic('list-checks', 'ic-s')}Todos</button><button class="btn out" data-a="nov-conferir"${dis}>${ic('sparkles', 'ic-s')}Os que faltam</button></div>`)
      + card('nov-limpar', 'trash', 'Limpar', `<p class="lead">Apaga as novidades achadas. Os jogos acompanhados continuam na lista.</p>${limpar}`);
  }
  // 0.68.0: procurando, as linhas dos jogos que casam (o nome ou o «N novidades»); o Deixados de fora sem nenhum sai, e o
  // Conferir novidades e o Limpar saem
  function buscaPesquisas() {
    const q = semAcento(bq('pesq'));
    let algum = false;
    document.querySelectorAll('#nov-jogos .titulos > li').forEach(l => { const v = !q || temTudo(semAcento(l.textContent), q); l.hidden = !v; if (v) algum = true; });
    const fora = document.querySelector('#nov-jogos details.nov-fora');
    if (fora) fora.hidden = !!q && !fora.querySelector('.titulos > li:not([hidden])');
    ['nov-conferir', 'nov-limpar'].forEach(id => { const c = document.getElementById(id); if (c) c.hidden = !!q; });
    document.querySelectorAll('[data-bq-vazio="pesq"]').forEach(v => { v.hidden = !q || algum; });
    document.querySelectorAll('[data-a="bq-limpar"][data-v="pesq"]').forEach(x => { x.hidden = !bq('pesq'); });
  }
  // Opções › Novidades dos jogos: a chave (só com o Usar IA e os Jogos ligados) e, embaixo dela, o Conferir a cada e o
  // Horário, lado a lado, e o Avisar no celular, com o Avisar de, o Quem recebe (um botão por pessoa) e o Testar no meu
  // celular (o componente dos avisos da família, o PADROES.md, «Pessoas, não aparelhos»)
  /* 0.75.0 (o dono: "todos esses casos deve ter uma opção 'Outros' para que a pessoa tenha a libverdade total de indicar a
     cada quantos dias ela quer fazer"; o PADROES.md, «O Outro em toda escolha de tempo»): o Conferir a cada (das Novidades dos
     jogos e do Menor preço) em botões, com o Outro no fim. Marcado, o número de dias abre logo embaixo; o guardado só muda com
     um número que vale (ao sair do campo, no Enter ou um instante depois da última tecla) ou com o toque numa das prontas. O
     que está guardado e não é uma delas abre com o Outro marcado */
  const CADA = {
    nov_cada: [[0, 'Só quando eu pedir'], [1, 'Todo dia'], [3, 'A cada 3 dias'], [7, 'Toda semana'], [15, 'A cada 15 dias'], [30, 'Todo mês']],
    pre_cada: [[0, 'Só quando eu pedir'], [1, 'Todo dia'], [3, 'A cada 3 dias'], [7, 'Toda semana']],
  };
  const CADA_MAX = 365, cadaT = {};
  const cadaNome = (k, n) => (CADA[k].find(x => x[0] === n) || [n, `A cada ${n} dias`])[1];
  const cadaVale = t => (/^\d{1,3}$/.test(t) && +t >= 1 && +t <= CADA_MAX ? +t : 0);
  function campoCada(k) {
    const n = S.e.ajustes[k], ab = S.cada[k], outro = !!ab || !CADA[k].some(x => x[0] === n), txt = ab ? ab.txt : String(n), erro = !!(ab && ab.erro);
    const bt = (v, nome, i, on) => `<button type="button" class="escolha${on ? ' on' : ''}" data-a="cada" data-k="${k}" data-v="${v}" aria-pressed="${on}">${ic(i, 'ic-s')}${nome}</button>`;
    return `<div class="campo">${lbl('refresh', 'Conferir a cada')}<div class="escolhas cada${CADA[k].length > 5 ? ' c4' : ''}" role="group" aria-label="Conferir a cada">${CADA[k].map(([v, nome]) => bt(v, nome, v ? 'refresh' : 'hand', !outro && v === n)).join('')}${bt('outro', 'Outro', 'nota', outro)}</div>${!outro ? '' : `
      <div class="pag-sel"><span aria-hidden="true">A cada</span><input class="inp" id="cada-${k}" data-cada="${k}" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="3" autocomplete="off" enterkeyhint="done" value="${esc(txt)}" placeholder="10" aria-label="A cada quantos dias" aria-describedby="cada-${k}-erro"${erro ? ' aria-invalid="true"' : ''}><span aria-hidden="true">${txt === '1' ? 'dia' : 'dias'}</span></div>
      <p class="status erro" id="cada-${k}-erro" role="alert"${erro ? '' : ' hidden'}>De 1 a ${CADA_MAX} dias.</p>`}</div>`;
  }
  // escrevendo: só os números entram, e fora da faixa a frase aparece na hora (sem desenhar a tela, que tiraria o campo da mão)
  function cadaEscreveu(c) {
    const k = c.dataset.cada, so = c.value.replace(/\D/g, '');
    if (c.value !== so) c.value = so;
    S.cada[k] = { txt: so, escreveu: true };
    cadaErro(k, !!so && !cadaVale(so));
    c.nextElementSibling.textContent = so === '1' ? 'dia' : 'dias';
    clearTimeout(cadaT[k]);
    if (cadaVale(so)) cadaT[k] = setTimeout(() => cadaGravar(k), 800);
  }
  function cadaErro(k, erro) {
    const c = $('#cada-' + k);
    S.cada[k].erro = erro;
    if (!c) return;
    if (erro) c.setAttribute('aria-invalid', 'true'); else c.removeAttribute('aria-invalid');
    $(`#cada-${k}-erro`).hidden = !erro;
  }
  // fim: a pessoa saiu do campo; um número que é uma das prontas fecha o Outro e marca a pronta. Sem escrever nada, o Outro
  // continua aberto (até ela sair da tela)
  async function cadaGravar(k, fim) {
    const ab = S.cada[k], n = ab ? cadaVale(ab.txt) : 0;
    clearTimeout(cadaT[k]);
    if (!ab) return;
    if (!n || !ab.escreveu) { if (!$('#cada-' + k)) delete S.cada[k]; else if (ab.escreveu) cadaErro(k, true); return; }
    try {
      if (n !== S.e.ajustes[k]) { S.e.ajustes = (await api.post('ajustes', { [k]: n })).ajustes; toast(`Conferir ${cadaNome(k, n).toLowerCase()}.`); }
      if (fim && S.cada[k] === ab) delete S.cada[k];
      render();
    } catch (err) { toast(err.message); }
  }
  // 0.85.0 (a ideia OD-R43): o aviso no dia em que sai algo da lista, com o Horário e o Quem recebe dos outros avisos
  function cardSai() {
    const a = S.e.ajustes, um = [['serie', 'um episódio'], ['filme', 'um filme'], ['jogo', 'um jogo']].filter(([k]) => a.tipos[k]).map(x => x[1]);
    return !um.length ? '' : card('sai', 'ticket', 'O que sai', `<div class="linha-sw"><div><b>${ic('send', 'ic-s')}Avisar no celular</b><span>Um aviso no dia em que sai ${juntos(um, 'ou')} da lista.</span></div>
      <button class="sw${a.sai_aviso ? ' on' : ''}" data-a="aj" data-k="sai_aviso" role="switch" aria-checked="${!!a.sai_aviso}" aria-label="Avisar no celular"></button></div>${!a.sai_aviso ? '' : `
      <div class="sub-box"><div class="campo">${lbl('clock', 'Horário', 'sai-hora')}<select class="inp select" id="sai-hora" data-ic="clock">${NOV_HORAS.map(x => `<option value="${x}"${x === a.sai_hora ? ' selected' : ''}>${x}</option>`).join('')}</select></div>${quemRecebe('sai')}</div>`}`);
  }
  /* 0.88.0 (a ideia OD-N03, aprovada pelo dono em 26/12): os Streamings da casa. Os que o GerencIA diz que a casa assina já vêm marcados,
     com o nome dele no botão; os conhecidos do Brasil e os dos títulos da casa ficam todos à vista */
  function cardStreamings() {
    if (!ligados().some(ehTV)) return '';
    const a = S.e.ajustes, ger = a.servicos_gerencia || [];
    const bt = n => { const on = streamOn(n); return `<button class="escolha${on ? ' on' : ''}" data-a="streaming" data-v="${esc(n)}" aria-pressed="${on}">${ic(on ? 'check' : 'tv', 'ic-s')}${esc(n)}${ger.includes(n) ? ' <small>GerencIA</small>' : ''}</button>`; };
    return card('streamings', 'tv', 'Streamings da casa', `<p class="lead">Marque os que a casa assina: O que ver hoje sorteia só o que está neles.</p>
      <div class="escolhas c4" role="group" aria-label="Streamings da casa">${(S.e.streamings || []).map(bt).join('')}</div>${!temStream() ? '' : `
      <div class="linha-sw"><div><b>${ic('send', 'ic-s')}Avisar no celular</b><span>Um aviso quando um título do Quero ver entra num dos marcados.</span></div>
      <button class="sw${a.ser_aviso ? ' on' : ''}" data-a="aj" data-k="ser_aviso" role="switch" aria-checked="${!!a.ser_aviso}" aria-label="Avisar no celular"></button></div>${!a.ser_aviso ? '' : `
      <div class="sub-box"><div class="campo">${lbl('clock', 'Horário', 'ser-hora')}<select class="inp select" id="ser-hora" data-ic="clock">${NOV_HORAS.map(x => `<option value="${x}"${x === a.ser_hora ? ' selected' : ''}>${x}</option>`).join('')}</select></div>${quemRecebe('ser')}</div>`}`}`);
  }
  function cardNovidades() {
    const a = S.e.ajustes;
    if (!a.ia || !a.tipos.jogo) return '';
    const opt = (v, n, atual) => `<option value="${esc(v)}"${String(v) === String(atual) ? ' selected' : ''}>${esc(n)}</option>`;
    const sw = (k, nome, txt, icone) => `<div class="linha-sw"><div><b>${ic(icone, 'ic-s')}${nome}</b><span>${txt}</span></div>
      <button class="sw${a[k] ? ' on' : ''}" data-a="aj" data-k="${k}" role="switch" aria-checked="${!!a[k]}" aria-label="${nome}"></button></div>`;
    let h = sw('novidades', 'Novidades dos jogos', 'A IA acha as atualizações, temporadas, expansões, eventos e o fim dos servidores dos jogos que vocês acompanham.', 'sparkles');
    if (a.novidades) {
      h += `<div class="sub-box">${campoCada('nov_cada')}
        ${a.nov_cada ? `<div class="campo">${lbl('clock', 'Horário', 'nov-hora')}<select class="inp select" id="nov-hora" data-ic="clock">${NOV_HORAS.map(x => opt(x, x, a.nov_hora)).join('')}</select></div>` : ''}
        ${a.nov_cada ? sw('nov_aviso', 'Avisar no celular', 'Um aviso com os jogos que tiveram novidade, depois de cada conferência.', 'send') : ''}
        ${a.nov_cada && a.nov_aviso ? `<div class="sub-box">${quemRecebe()}</div>` : ''}</div>`;
    }
    return card('novidades', 'sparkles', 'Novidades dos jogos', h);
  }
  // 0.54.0: o mesmo Quem recebe no Menor preço (pre) e no Grátis na Epic (gra); o Avisar de é só das Novidades
  // 0.60.1 (o PADROES.md, «O texto de cima diz para que serve»: num campo de escolhas, a frase em cima e nada embaixo):
  // o que são as grandes, em cima dos botões
  function carregarPessoas() {
    S.novPPedindo = true;
    api.get('novidades/pessoas').then(r => { S.novP = r.pessoas; }).catch(err => faltou('pessoas', err, carregarPessoas)).finally(() => { S.novPPedindo = false; render(); });
  }
  function quemRecebe(q = 'nov') {
    const a = S.e.ajustes, P = S.novP;
    if (!P && !S.novPPedindo && !FALTA.has('pessoas')) carregarPessoas();
    const para = new Set(a[q + '_para']), eu = (P || []).find(p => p.eu);
    const sem = (P || []).filter(p => para.has(p.id) && !p.celular).map(p => p.nome);
    const por = !P ? '' : !eu ? 'Sua conta não está ligada a uma pessoa no Home Assistant (Configurações › Pessoas).' : eu.celular ? '' : 'Nenhum celular ligado a você no Home Assistant.';
    return `${q !== 'nov' ? '' : `<div class="campo">${lbl('send', 'Avisar de')}<p class="nota campo-cima">As grandes são temporada nova, expansão e fim dos servidores.</p><div class="escolhas">${[[true, 'Grandes', 'star'], [false, 'Todas', 'list']].map(([v, n, i]) => `<button class="escolha${a.nov_grandes === v ? ' on' : ''}" data-a="nov-grandes" data-v="${v ? 1 : 0}">${ic(i, 'ic-s')}${n}</button>`).join('')}</div></div>`}
      <div class="campo">${lbl('users', 'Quem recebe')}${!P ? FALTA.has('pessoas') ? faltaHtml('pessoas') : '<p class="vazio">Procurando as pessoas da casa…</p>' : !P.length ? '<p class="vazio">Nenhuma pessoa da casa no Home Assistant.</p>'
        : `<div class="escolhas" role="group" aria-label="Quem recebe">${P.map(p => pickPessoa('nov-pessoa', p, para.has(p.id), ` data-p="${q}" aria-pressed="${para.has(p.id)}"`, p.celular ? '' : ' <small>sem celular</small>')).join('')}</div>`}
        ${sem.length ? `<p class="nota">Sem celular para ${esc(sem.join(', '))}: ligue o celular à pessoa no Home Assistant (Configurações › Pessoas).</p>` : !para.size && P && P.length ? `<p class="nota">${q === 'sai' || q === 'ser' ? 'Escolha quem recebe o aviso.' : 'Ninguém escolhido: o app confere, mas ninguém recebe o aviso.'}</p>` : (q === 'sai' || q === 'ser') && a.quem && para.size ? '<p class="nota">Cada pessoa recebe o que está marcado para ela.</p>' : ''}</div>
      <div class="acoes larga"><button class="btn out" data-a="nov-testar" data-p="${q}"${por || !P ? ' disabled' : ''}>${ic('send', 'ic-s')}Testar no meu celular</button></div>${por ? `<p class="nota">${esc(por)}</p>` : ''}`;
  }
  /* ---------- 0.54.0 (o dono: «E no odisseia fazer integrações já conhecidos, ea play, Ubisoft, steam, Xbox, etc»; «puxar os
     jogos das bibliotecas da Steam, Epic, Xbox, GOG, Amazon Games, EA e Ubisoft»; «o menor preço e o aviso de promoção dos
     jogos, e os jogos grátis da Epic»): em Integrações, uma chave por loja (desligada de início; ligada, conectar), os Preços
     dos jogos e o Grátis na Epic; Mais › Biblioteca de jogos, onde nada entra sozinho na lista (a pessoa escolhe o Quero jogar
     ou o Jogando); o Menor preço na ficha; o Continuar jogando, o Em promoção e o Grátis na Epic no Agora */
  const LOJA_TRAZ = { steam: 'A biblioteca, as horas, as conquistas e a lista de desejos.', epic: 'A biblioteca e as horas.', gog: 'A biblioteca e as horas.',
    xbox: 'Os jogos que você jogou, quando jogou, as conquistas e as horas.', amazon: 'A biblioteca, também os jogos do Prime Gaming.',
    ea: 'A biblioteca e as horas.', ubisoft: 'A biblioteca.' };
  const LOJA_FORM = {
    steam: { txt: `Crie a chave grátis na ${site('https://steamcommunity.com/dev/apikey', 'Steam')}, com <code>localhost</code> em Domínio. Cole aqui a chave e o endereço do seu perfil. O perfil precisa mostrar os jogos: em Privacidade, deixe os Detalhes do jogo como Público.`,
      campos: [['chave', 'Chave da Steam Web API', 'key', 'password', 'Cole aqui'], ['perfil', 'Seu perfil', 'user', 'text', 'steamcommunity.com/id/…']] },
    // 0.55.0: a Epic e a GOG pelo site delas (a senha fica lá): a pessoa entra e cola o código ou o endereço do fim
    epic: { entrar: 'Entrar na Epic', txt: 'Toque em <b>Entrar na Epic</b> e entre com a sua conta, no site da Epic. Depois, copie tudo o que aparecer na página e cole aqui. O texto vale poucos minutos.',
      campos: [['codigo', 'O texto da Epic', 'key', 'text', 'Cole aqui']] },
    gog: { entrar: 'Entrar na GOG', txt: 'Toque em <b>Entrar na GOG</b> e entre com a sua conta, no site da GOG. No fim, a página fica em branco. Copie o endereço da página, que começa com <code>embed.gog.com/on_login_success</code>, e cole aqui.',
      campos: [['codigo', 'Endereço copiado', 'globe', 'text', 'https://embed.gog.com/on_login_success…']] },
    // 0.56.0: o Xbox (a conta da Microsoft) e a Amazon, também pelo endereço do fim
    xbox: { entrar: 'Entrar na Microsoft', txt: 'Toque em <b>Entrar na Microsoft</b> e entre com a conta do Xbox, no site da Microsoft. No fim, a página fica em branco. Copie o endereço da página, que começa com <code>login.live.com/oauth20_desktop.srf</code>, e cole aqui.',
      campos: [['codigo', 'Endereço copiado', 'globe', 'text', 'https://login.live.com/oauth20_desktop.srf?code=…']] },
    amazon: { entrar: 'Entrar na Amazon', txt: 'Toque em <b>Entrar na Amazon</b> e entre com a sua conta, no site da Amazon. No fim, a Amazon abre a página inicial. Copie o endereço da página, que tem <code>openid.oa2.authorization_code</code>, e cole aqui.',
      campos: [['codigo', 'Endereço copiado', 'globe', 'text', 'https://www.amazon.com/?openid.oa2.authorization_code=…']] },
    // 0.57.0: a EA (o texto do acesso, que vale poucas horas) e a Ubisoft (o e-mail e a senha só neste pedido)
    ea: { entrar: 'Pegar o acesso da EA', txt: 'Entre primeiro no site da EA, <b>ea.com</b>, neste navegador. Depois, toque em <b>Pegar o acesso da EA</b>, copie tudo o que aparecer na página e cole aqui. O acesso vale poucas horas: para ler de novo, repita.',
      campos: [['codigo', 'O texto da EA', 'key', 'text', 'Cole aqui']] },
    ubisoft: { txt: 'O e-mail e a senha vão direto para a Ubisoft, só neste pedido, e não ficam guardados. Se a conta pedir o código de 2 etapas, ponha o código e toque em <b>Conectar</b> de novo.',
      campos: [['email', 'E-mail da conta Ubisoft', 'user', 'email', 'voce@exemplo.com'], ['senha', 'Senha', 'key', 'password', ''], ['codigo2', 'Código de 2 etapas', 'phone', 'text', '123456']] },
  };
  const NOME_LOJA = { steam: 'Steam', epic: 'Epic', gog: 'GOG', xbox: 'Xbox', amazon: 'Amazon', ea: 'EA', ubisoft: 'Ubisoft' };
  const BIB_SIT = { quero: 'Quero jogar', jogando: 'Jogando', acompanhando: 'Acompanhando', visto: 'Jogado' };
  const lojasL = () => S.e.lojas.lojas;
  const bibOn = () => !!(S.e && S.e.ajustes.tipos.jogo && lojasL().some(x => x.ligada));
  const preOn = () => !!(S.e && S.e.ajustes.tipos.jogo && S.e.ajustes.precos);
  const graOn = () => !!(S.e && S.e.ajustes.tipos.jogo && S.e.ajustes.gratis);
  const horasTxt = m => m == null ? '' : m < 60 ? (m ? `${m} min` : 'não jogou') : m >= 600 ? `${Math.round(m / 60)} h` : `${(m / 60).toFixed(1).replace('.', ',')} h`;
  const dinheiro = (v, moeda) => new Intl.NumberFormat('pt-BR', { style: 'currency', currency: moeda }).format(v);
  const naLoja = x => (x.loja ? ` na ${x.loja}` : '');
  const corteTxt = x => (x.corte ? ` (−${x.corte}%)` : '');
  const ateTxt = iso => 'até ' + new Date(iso + ':00Z').toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
  const mesAno = iso => new Date(iso.slice(0, 10) + 'T12:00:00').toLocaleDateString('pt-BR', { month: 'short', year: 'numeric' }).replace('.', '').replace(' de ', ' ');
  const swAj = (k, nome, txt, icone) => `<div class="linha-sw"><div><b>${ic(icone, 'ic-s')}${nome}</b><span>${txt}</span></div>
      <button class="sw${S.e.ajustes[k] ? ' on' : ''}" data-a="aj" data-k="${k}" role="switch" aria-checked="${!!S.e.ajustes[k]}" aria-label="${nome}"></button></div>`;
  // 0.74.0: um cartão só, com uma chave por loja; ligada, o quadro dela abre logo abaixo (eram sete cartões, cada um com o nome
  // repetido na chave)
  function blocoLoja(x) {
    const k = 'loja_' + x.id;
    let h = swAj(k, x.nome, LOJA_TRAZ[x.id], 'library');
    if (S.e.ajustes[k]) {
      const st = x.atualizando ? `Lendo a biblioteca da ${x.nome}…` : x.erro ? x.erro
        : x.em ? `${plural(x.jogos, 'jogo', 'jogos')}${x.desejos ? ` e ${x.desejos} na lista de desejos` : ''}, lidos ${quandoNov(x.em)}.` : 'Lendo a biblioteca…';
      h += `<div class="sub-box">${x.conectada ? `<p class="lead">Conectada como <b>${esc(x.conta)}</b>${x.fim ? ` · ${esc(x.fim)}` : ''}</p>
        <p class="status${x.atualizando ? ' manual' : x.erro ? ' erro' : ''}" role="status">${esc(st)}</p>
        <div class="acoes dois"><button class="btn perigo" data-a="loja-sair" data-v="${x.id}">${ic('trash', 'ic-s')}Desconectar</button><button class="btn out" data-a="loja-atualizar" data-v="${x.id}"${x.atualizando ? ' disabled' : ''}>${ic('refresh', 'ic-s')}Ler de novo</button></div>`
        : `${x.erro ? `<p class="status erro" role="status">${esc(x.erro)}</p>` : ''}${formLoja(x)}`}</div>`;
    }
    return `<div class="loja" id="loja-${x.id}">${h}</div>`;
  }
  function formLoja(x) {
    const f = LOJA_FORM[x.id];
    return `<p class="lead">${f.txt}</p>${f.entrar ? `<div class="acoes"><button class="btn out" data-a="loja-entrar" data-v="${x.id}">${ic('external-link', 'ic-s')}${f.entrar}</button></div>` : ''}
      ${f.campos.map(([k, n, i, tp, ph]) => `<div class="campo">${lbl(i, n, `f-${x.id}-${k}`)}<input class="inp" id="f-${x.id}-${k}" data-loja="${x.id}" type="${tp}" autocomplete="${tp === 'password' ? 'new-password' : 'off'}" spellcheck="false" autocapitalize="off" placeholder="${ph}"></div>`).join('')}
      <div class="acoes"><button class="btn pri" data-a="loja-conectar" data-v="${x.id}">${ic('check', 'ic-s')}Conectar</button></div>`;
  }
  function cardPrecos() {
    const a = S.e.ajustes, it = S.e.lojas.itad, mostrar = !it.chave || S.trocarITAD;
    let h = swAj('precos', 'Menor preço', 'O menor preço de agora e o de todos os tempos dos jogos em Quero jogar e na lista de desejos da Steam.', 'percent');
    if (a.precos) {
      carregarPre();
      const P = S.pre, opt = (v, n, atual) => `<option value="${esc(v)}"${String(v) === String(atual) ? ' selected' : ''}>${esc(n)}</option>`;
      const st = !P ? FALTA.has('precos') ? faltaHtml('precos') : '' : P.ativo ? '<p class="status manual" role="status">Conferindo os preços…</p>' : P.erro ? `<p class="status erro" role="status">${esc(P.erro)}</p>`
        : P.ultima.at ? `<p class="status" role="status">${esc(`Última conferência ${quandoNov(P.ultima.at)}: ${plural(P.ultima.jogos, 'jogo', 'jogos')}, ${P.ultima.promo ? plural(P.ultima.promo, 'em promoção', 'em promoção') : 'nenhum em promoção'}.`)}</p>` : '';
      h += `<div class="sub-box"><p class="lead">Com a chave grátis do ${site('https://isthereanydeal.com/apps/my/', 'IsThereAnyDeal')}, os preços vêm das lojas do Brasil, em reais. Sem a chave, vêm em dólar.</p>
        ${mostrar ? `<div class="campo">${lbl('key', 'Chave do IsThereAnyDeal', 'f-itad')}<input class="inp" id="f-itad" type="password" autocomplete="new-password" spellcheck="false" placeholder="Cole aqui (se quiser)"></div>
          <div class="acoes${it.chave ? ' dois' : ''}">${it.chave ? `<button class="btn out" data-a="itad-cancelar">${ic('x', 'ic-s')}Cancelar</button>` : ''}<button class="btn pri" data-a="itad-salvar">${ic('check', 'ic-s')}Salvar a chave</button></div>`
        : `<p class="lead">Chave do IsThereAnyDeal ${esc(it.fim)}</p><div class="acoes dois"><button class="btn perigo" data-a="itad-apagar">${ic('trash', 'ic-s')}Apagar</button><button class="btn out" data-a="itad-trocar">${ic('key', 'ic-s')}Trocar</button></div>`}
        ${campoCada('pre_cada')}
        ${a.pre_cada ? `<div class="campo">${lbl('clock', 'Horário', 'pre-hora')}<select class="inp select" id="pre-hora" data-ic="clock">${NOV_HORAS.map(x => opt(x, x, a.pre_hora)).join('')}</select></div>` : ''}
        ${st}<div class="acoes"><button class="btn out" data-a="pre-conferir"${P && P.ativo ? ' disabled' : ''}>${ic('refresh', 'ic-s')}Conferir agora</button></div>
        ${a.pre_cada ? swAj('pre_aviso', 'Avisar no celular', 'Quando um jogo que vocês querem chega perto do menor preço de todos.', 'send') : ''}
        ${a.pre_cada && a.pre_aviso ? `<div class="sub-box">${quemRecebe('pre')}</div>` : ''}</div>`;
    }
    return card('precos', 'percent', 'Preços dos jogos', h);
  }
  function cardGratis() {
    const a = S.e.ajustes;
    let h = swAj('gratis', 'Grátis na Epic', 'Os jogos grátis da semana na Epic aparecem no Agora, com a data de fim.', 'gift');
    if (a.gratis) h += `<div class="sub-box">${swAj('gra_aviso', 'Avisar no celular', 'Quando aparece um jogo grátis novo.', 'send')}${a.gra_aviso ? `<div class="sub-box">${quemRecebe('gra')}</div>` : ''}</div>`;
    return card('gratis', 'gift', 'Grátis na Epic', h);
  }
  // as lojas, os preços e o grátis, só com os jogos ligados (o Opção desligada some de tudo)
  const cardLojas = () => card('lojas', 'library', 'Lojas de jogos', `<p class="lead">Ligue as lojas que a casa usa. Os jogos aparecem em Mais › Biblioteca de jogos.</p>${lojasL().map(blocoLoja).join('')}`);
  const cardsLojas = () => (S.e.ajustes.tipos.jogo ? cardLojas() + cardPrecos() + cardGratis() : '');
  function carregarPre(forcar) {
    if (!(preOn() || graOn()) || S.prePedindo || ((S.pre || FALTA.has('precos')) && !forcar)) return;
    S.prePedindo = true;
    FALTA.delete('precos');
    api.get('precos').then(r => { S.pre = r; }).catch(err => faltou('precos', err, () => carregarPre(true))).finally(() => { S.prePedindo = false; render(); vigiarLojas(); });
  }
  function carregarBib(forcar) {
    if (!bibOn() || S.bibPedindo || ((S.bib || S.bibErro) && !forcar)) return;  // 0.74.0: sem conexão, pedia de novo sem parar
    S.bibPedindo = true;
    api.get('biblioteca').then(r => { S.bib = r; S.bibErro = ''; }).catch(err => { S.bibErro = err.message; }).finally(() => { S.bibPedindo = false; render(); });
  }
  // lendo uma loja ou conferindo os preços: a tela pergunta de 2 em 2 s
  function vigiarLojas() {
    if (S.lojaTimer || !(lojasL().some(x => x.atualizando) || (S.pre && S.pre.ativo))) return;
    S.lojaTimer = setTimeout(async () => {
      S.lojaTimer = 0;
      const antes = lojasL().some(x => x.atualizando), preAntes = S.pre && S.pre.ativo;
      try {
        S.e.lojas = await api.get('lojas');
        if (preAntes) S.pre = await api.get('precos');
        if (antes && !lojasL().some(x => x.atualizando)) { S.bib = null; S.pre = null; }
      } catch (e) { /* a próxima volta tenta de novo */ }
      render();
      vigiarLojas();
    }, 2000);
  }
  const precoDe = k => (preOn() && S.pre && S.pre.jogos[k]) || null;
  const precoCurto = p => (p.atual ? dinheiro(p.atual.valor, p.atual.moeda) + naLoja(p.atual) + corteTxt(p.atual) : 'Sem oferta agora');
  function precoHtml(p) {
    const a = p.atual, m = p.menor;
    return `<dl class="onde"><div><dt>Agora</dt><dd>${a ? `${a.link ? site(esc(a.link), esc(dinheiro(a.valor, a.moeda))) : esc(dinheiro(a.valor, a.moeda))}${esc(naLoja(a) + corteTxt(a))}` : 'Sem oferta'}</dd></div>
      ${m ? `<div><dt>Menor de todos</dt><dd>${esc(dinheiro(m.valor, m.moeda) + naLoja(m))}${m.em ? `, ${esc(mesAno(m.em))}` : ''}</dd></div>` : ''}</dl>
      ${p.promo ? `<p class="pre-promo">${ic('zap', 'ic-s')}Em promoção: perto do menor preço de todos.</p>` : ''}`;
  }
  const creditoPre = () => (S.pre.fonte === 'itad' ? `Preços do ${site('https://isthereanydeal.com', 'IsThereAnyDeal')}, no Brasil` : `Preços da ${site('https://www.cheapshark.com', 'CheapShark')}, em dólar`);
  // a ficha de um jogo em Quero jogar: o melhor preço de agora e o menor de todos (os que a casa já tem numa loja ficam de fora)
  function campoPreco(t) {
    if (!preOn() || t.tipo !== 'jogo') return '';
    carregarPre();
    const p = precoDe(t.id);
    if (!p && !(S.pre && S.pre.alvos.includes(t.id))) return '';
    return `<div class="campo" data-resumo="${p ? esc(precoCurto(p)) : 'sem preço'}">${lbl('percent', 'Menor preço')}${p ? precoHtml(p) : '<p class="vazio">Sem preço. Vem na próxima conferência.</p>'}
      <p class="credito">${creditoPre()}${p && p.em ? `, de ${esc(dia(p.em.slice(0, 10)))}` : ''}.</p></div>`;
  }
  const subBib = j => [j.lojas.map(k => NOME_LOJA[k]).join(', '), horasTxt(j.min), j.ult ? 'jogou ' + dia(j.ult) : '', j.conq ? `${j.conq[0]} de ${j.conq[1]} conquistas` : ''].filter(Boolean).join(' · ');
  const subDesejo = j => { const p = precoDe(j.k); return p ? precoCurto(p) : j.preco ? dinheiro(j.preco.valor, j.preco.moeda) + ' na Steam' + corteTxt(j.preco) : j.gratis ? 'Grátis' : 'Sem preço'; };
  function telaBiblioteca() {
    carregarBib();
    if (preOn()) carregarPre();
    const h = topo('Biblioteca de jogos', 'Mais'), B = S.bib, lojas = lojasL().filter(x => x.ligada);
    const status = lojas.map(x => (x.atualizando ? `<p class="status manual" role="status">Lendo a ${esc(x.nome)}…</p>` : x.erro ? `<p class="status erro" role="status">${esc(x.nome)}: ${esc(x.erro)}</p>` : '')).join('');
    if (!lojas.some(x => x.conectada || x.jogos)) {
      return h + status + card('bib-vazia', 'library', 'Biblioteca de jogos', `<p class="lead">Os jogos das lojas conectadas aparecem aqui. Você escolhe o que vai para Quero jogar ou Jogando.</p>
        <div class="acoes"><button class="btn pri" data-a="ir-config" data-v="integracoes">${ic('key', 'ic-s')}Conectar uma loja</button></div>`);
    }
    if (!B) return h + status + card('bib-jogos', 'library', 'Na biblioteca', S.bibErro ? deNovo(S.bibErro, 'bib-de-novo') : SKEL);
    const com = [...new Set(B.jogos.flatMap(j => j.lojas))], filtro = com.includes(S.bibLoja) ? S.bibLoja : '';
    const chips = com.length > 1 ? `<div class="escolhas bib-lojas" role="group" aria-label="Loja">${[['', 'Todas'], ...com.map(k => [k, NOME_LOJA[k]])].map(([k, n]) => `<button class="escolha${filtro === k ? ' on' : ''}" data-a="bib-loja" data-v="${k}" aria-pressed="${filtro === k}">${ic(k ? 'gamepad' : 'library', 'ic-s')}${n}</button>`).join('')}</div>` : '';
    const js = B.jogos.filter(j => !filtro || j.lojas.includes(filtro));
    const linha = (j, sub) => `<li class="linha-tit"><button class="tit" data-a="bib-abrir" data-v="${esc(j.k)}"><span class="t-txt"><span class="t-l1"><b>${esc(j.nome)}</b>${j.sit ? `<span class="bib-sit">${BIB_SIT[j.sit]}</span>` : ''}</span><small>${esc(sub(j))}</small></span></button></li>`;
    return h + status + campoBusca('bib', 'Procurar na biblioteca', DOBRAR_CARTOES) + chips
      + card('bib-jogos', 'library', `Na biblioteca <span class="cont">${js.length}</span>`, js.length ? `<ul class="titulos bib-lista">${js.map(j => linha(j, subBib)).join('')}</ul>` : '<p class="vazio">Nenhum jogo nas lojas conectadas.</p>', 'Na biblioteca')
      + (B.desejos.length ? card('bib-desejos', 'star', `Lista de desejos da Steam <span class="cont">${B.desejos.length}</span>`, `<ul class="titulos bib-lista">${B.desejos.map(j => linha(j, subDesejo)).join('')}</ul>`, 'Lista de desejos da Steam') : '');
  }
  // um jogo da Biblioteca: as lojas (as horas, quando jogou, as conquistas), o preço e Pôr na lista (ou o que já está nela)
  function folhaBib(f) {
    const B = S.bib, j = B && [...B.jogos, ...B.desejos].find(x => x.k === f.id);
    if (!j) return null;
    let h = '';
    if (j.por) {
      h += `<div class="campo" data-resumo="${esc(j.lojas.map(k => NOME_LOJA[k]).join(', '))}">${lbl('library', 'Nas lojas')}<dl class="onde">${j.lojas.map(k => { const p = j.por[k]; return `<div><dt>${NOME_LOJA[k]}</dt><dd>${esc([horasTxt(p.min), p.ult ? 'jogou ' + dia(p.ult) : '', p.conq ? `${p.conq[0]} de ${p.conq[1]} conquistas` : ''].filter(Boolean).join(' · ') || 'Sem as horas')}</dd></div>`; }).join('')}</dl></div>`;
    } else {
      const p = precoDe(j.k);
      h += `<div class="campo" data-resumo="${esc(p ? precoCurto(p) : subDesejo(j))}">${lbl('percent', 'Preço')}${p ? precoHtml(p) + `<p class="credito">${creditoPre()}.</p>` : `<p class="sinopse">${esc(subDesejo(j))}</p>`}</div>`;
    }
    if (j.tid) {
      h += `<div class="campo" data-resumo="${BIB_SIT[j.sit]}">${lbl('layers', 'Na lista')}<p class="sinopse">${BIB_SIT[j.sit]}</p><div class="acoes"><button class="btn out" data-a="abrir" data-id="${j.tid}">${ic('external-link', 'ic-s')}Abrir na lista</button></div></div>`;
    } else {
      const sits = [['quero', 'Quero jogar', 'bookmark'], ['jogando', 'Jogando', 'play'], ['visto', 'Jogado', 'visto']].filter(([k]) => k !== 'visto' || guarda());
      h += `<div class="campo" data-resumo="">${lbl('plus', 'Pôr na lista')}<div class="escolhas">${sits.map(([k, n, i]) => `<button class="escolha" data-a="bib-mover" data-k="${esc(j.k)}" data-v="${k}"${S.bibMovendo ? ' disabled' : ''}>${ic(i, 'ic-s')}${n}</button>`).join('')}</div></div>`;
    }
    return { titulo: j.nome, icone: 'gamepad', corpo: h };
  }
  // no Agora: o Grátis na Epic (o link abre a página da loja) e o Em promoção (os que a casa quer, perto do menor de todos)
  function agoraGratis() {
    carregarPre();
    const g = S.pre ? S.pre.gratis.itens : [];
    return !g.length ? '' : card('gratis-epic', 'gift', `Grátis na Epic <span class="cont">${g.length}</span>`, `<ul class="titulos">${g.map(x => `<li class="linha-tit"><a class="tit" href="${esc(x.link)}" target="_blank" rel="noopener noreferrer"><span class="t-txt"><span class="t-l1"><b>${esc(x.nome)}</b></span><small class="dest">${esc(ateTxt(x.ate))}</small></span>${ic('external-link', 'ic-s')}</a></li>`).join('')}</ul>`, 'Grátis na Epic');
  }
  function agoraPromo() {
    carregarPre();
    const promo = S.pre ? Object.entries(S.pre.jogos).filter(([, p]) => p.promo) : [];
    if (!promo.length) return '';
    const porId = new Map(S.e.titulos.map(t => [t.id, t]));
    return card('promocao', 'zap', `Em promoção <span class="cont">${promo.length}</span>`, `<ul class="titulos">${promo.map(([k, p]) => (porId.has(k) ? linhaTit(porId.get(k), { dest: true, sub: esc(precoCurto(p)) })
      : `<li class="linha-tit"><a class="tit" href="${esc(p.atual.link)}" target="_blank" rel="noopener noreferrer"><span class="t-txt"><span class="t-l1"><b>${esc(p.nome)}</b></span><small class="dest">${esc(precoCurto(p))}</small></span>${ic('external-link', 'ic-s')}</a></li>`)).join('')}</ul>`, 'Em promoção');
  }
  // 0.3.0 (o dono: "tirar a opção de nota e colocar um campo de categoria... vou poder definir categorias para filme, outra
  // para séries e outra para jogos"); 0.4.0 (o dono: "colocar cor, fazer no mesmo padrão dos outros apps"): uma lista por
  // tipo ligado, como no MemorIA: cada categoria com o ícone na cor dela; o toque abre o nome e a cor
  const EXEMPLO_CAT = { filme: 'Ex.: Para ver em família', serie: 'Ex.: Para ver a dois', jogo: 'Ex.: Para jogar junto', livro: 'Ex.: Para ler nas férias' };
  // 0.37.0 (o dono: "dentro da tela de config, opção de procurar e de abrir tudo e fechar tudo, dentro da tela categorias
  // tbm"): o Procurar no alto, com o Abrir tudo e o Fechar tudo dos cartões de cada tipo à direita do campo
  // 0.37.0 (o dono: "odisseia, botão de apagar no mesmo padrão dos outros"): no pé de uma janela, o Apagar é só a lixeira
  // (vermelha, o nome no aria-label), um botão pequeno; o Salvar (ou o Atualizar) fica com o resto da largura
  const apagarPe = v => `<button class="btn perigo so-ic" data-a="conf" data-v="${esc(v)}" aria-label="Apagar" title="Apagar">${ic('trash', 'ic-s')}</button>`;
  function telaCategorias() {
    let h = topo('Categorias', 'Mais') + campoBusca('cat', 'Procurar nas categorias', DOBRAR_CARTOES);
    // 0.23.1 (o dono: "O + da barra também cria nessas telas. Tiro de todas?" "Sim"): a Nova categoria só com a lista vazia
    if (unicas()) {  // uma lista só, de todos os tipos
      const k = ligados()[0], cs = S.e.categorias[k] || [];
      const linhas = cs.map(c => {
        const n = S.e.titulos.filter(t => t.categoria === c.id).length;
        return `<button class="linha cat-linha" data-a="cat-abrir" data-k="${k}" data-id="${c.id}"><span class="rot-ic cat-tile" style="${estiloCor(c.cor)}">${ic('tag')}</span>
          <span class="linha-t"><b>${esc(c.nome)}</b><small>${n ? plural(n, 'título', 'títulos') : 'Nenhum título'}</small></span>${ic('chev', 'ic-s chev')}</button>`;
      }).join('');
      return h + card('cat-todas', 'tag', `Todos os tipos <span class="cont">${cs.length}</span>`, `<div class="cats-lista">${linhas}
</div>
        ${cs.length ? '' : `<div class="nova-fim"><button class="btn nova" data-a="cat-abrir" data-k="${k}">${ic('plus', 'ic-s')}Nova categoria</button></div>`}`, 'Categorias de todos os tipos');
    }
    for (const [k, nome, icone] of [['filme', 'Filmes', 'film'], ['serie', 'Séries', 'tv'], ['jogo', 'Jogos', 'gamepad'], ['livro', 'Livros', 'book-open']].filter(([k]) => ligados().includes(k))) {
      const cs = S.e.categorias[k] || [];
      const linhas = cs.map(c => {
        const n = S.e.titulos.filter(t => t.tipo === k && t.categoria === c.id).length;
        return `<button class="linha cat-linha" data-a="cat-abrir" data-k="${k}" data-id="${c.id}"><span class="rot-ic cat-tile" style="${estiloCor(c.cor)}">${ic('tag')}</span>
          <span class="linha-t"><b>${esc(c.nome)}</b><small>${n ? plural(n, 'título', 'títulos') : 'Nenhum título'}</small></span>${ic('chev', 'ic-s chev')}</button>`;
      }).join('');
      h += card('cat-' + k, icone, `${nome} <span class="cont">${cs.length}</span>`, `<div class="cats-lista">${linhas}
</div>
        ${cs.length ? '' : `<div class="nova-fim"><button class="btn nova" data-a="cat-abrir" data-k="${k}">${ic('plus', 'ic-s')}Nova categoria</button></div>`}`, 'Categorias de ' + nome);
    }
    return h;
  }
  const ICONE_TIPO = { serie: 'tv', filme: 'film', jogo: 'gamepad', livro: 'book-open' };
  /* 0.78.0: o título escrito pela casa, sem TMDB, IGDB nem fonte de livros: só o Nome é obrigatório. O Editar da ficha dele abre esta janela
     de novo. S.mao guarda o que está escrito (o input do teclado põe pelo data-mao) */
  function folhaMao(f) {
    const m = S.mao, l = ligados();
    const um = (k, i, n, ph = '', extra = '') => `<div class="campo">${lbl(i, n, 'mao-' + k)}<textarea class="inp umalinha" rows="1" id="mao-${k}" data-mao="${k}" maxlength="160" placeholder="${ph}" ${extra}>${esc(m[k])}</textarea></div>`;
    const num = (k, i, n, max) => `<div class="campo">${lbl(i, n, 'mao-' + k)}<input class="inp" id="mao-${k}" data-mao="${k}" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="${max}" autocomplete="off" value="${esc(m[k])}"></div>`;
    const tipo = !f.id && l.length > 1 ? `<div class="campo">${lbl('film', 'Tipo')}<div class="escolhas">${l.map(k => `<button class="escolha${m.tipo === k ? ' on' : ''}" data-a="mao-tipo" data-v="${k}">${ic(TIPO[k][1], 'ic-s')}${TIPO[k][0]}</button>`).join('')}</div></div>` : '';
    const dele = { filme: () => num('duracao', 'clock', 'Duração em minutos', 4), serie: () => num('temporadas', 'tv', 'Temporadas', 2) + num('episodios', 'list', 'Episódios em cada temporada', 3),
      jogo: () => um('plataformas', 'gamepad', 'Plataformas', 'Ex.: PC, PlayStation 5'), livro: () => um('autores', 'user', 'Autor') + num('paginas', 'book-open', 'Páginas', 5) }[m.tipo]();
    const corpo = um('nome', 'nota', 'Nome', '', 'aria-required="true" enterkeyhint="done"') + tipo + num('ano', 'calendar', 'Ano', 4) + dele + um('generos', 'tag', 'Gêneros', 'Ex.: Aventura, Comédia')
      + `<div class="campo">${lbl('texto', 'Sinopse', 'mao-sinopse')}<textarea class="inp" rows="3" id="mao-sinopse" data-mao="sinopse" maxlength="1200">${esc(m.sinopse)}</textarea></div>`;
    // 0.84.0 (a ideia OD-R04): a foto da capa, que não é obrigatória
    const foto = m.foto ? 'data:image/jpeg;base64,' + m.foto : m.sem_foto ? '' : m.capa;
    const capaMao = `<div class="campo" data-resumo="${foto ? 'com a foto' : 'sem a foto'}">${lbl('image', 'Foto da capa')}${foto ? `<div class="mao-capa"><img class="capa g" src="${foto}" alt="A foto da capa" width="108" height="162"></div>` : ''}<div class="acoes${foto ? ' dois' : ''}">${foto ? `<button class="btn perigo" data-a="mao-sem-foto">${ic('trash', 'ic-s')}Tirar a foto</button>` : ''}<button class="btn out" data-a="mao-foto">${ic('image', 'ic-s')}${foto ? 'Trocar a foto' : 'Escolher a foto'}</button></div></div>`;
    return { titulo: f.id ? 'Editar' : 'Escrever à mão', icone: 'nota', corpo: corpo + capaMao, pe: `<button class="btn pri" data-a="mao-salvar">${ic(f.id ? 'check' : 'plus', 'ic-s')}${f.id ? 'Salvar' : 'Adicionar'}</button>` };
  }
  function folhaCategoria(f) {
    const c = f.id ? (S.e.categorias[f.k] || []).find(x => x.id === f.id) : null, F = S.catf;
    const n = c ? S.e.titulos.filter(t => t.categoria === c.id).length : 0;
    // 0.21.0: pelo + da tela Categorias, com mais de um tipo (sem as categorias únicas), o tipo da categoria nova
    const tipo = f.escolher ? `<div class="campo">${lbl('film', 'Tipo')}<div class="escolhas">${ligados()
      .map(k => `<button class="escolha${F.k === k ? ' on' : ''}" data-a="cat-tipo" data-v="${k}">${ic(F.k === k ? 'check' : ICONE_TIPO[k], 'ic-s')}${NOMES[k]}</button>`).join('')}</div></div>` : '';
    // 0.75.0: o Nome é o primeiro campo e não fecha (o NOME_CAMPO, no pintarJanela)
    const corpo = `<div class="campo">${lbl('nota', 'Nome', 'cat-nome')}<textarea class="inp umalinha" rows="1" id="cat-nome" maxlength="40" aria-required="true" placeholder="${unicas() ? 'Ex.: Favoritos' : EXEMPLO_CAT[F.k || f.k]}" enterkeyhint="done">${esc(F.nome)}</textarea></div>${tipo}
      <div class="campo">${lbl('palette', 'Cor')}<div class="cores" role="radiogroup" aria-label="Cor da categoria">${PALETA.map(x => `<button class="tsw${x.id === F.cor ? ' on' : ''}" role="radio" aria-checked="${x.id === F.cor}" style="--a:${x.fill}" data-a="cat-cor" data-v="${x.id}">
        <svg viewBox="-5 -5 40 30" aria-hidden="true"><path class="sw-ring" d="${TAG}"/><path class="sw-gap" d="${TAG}"/><path class="sw-fill" d="${TAG + FURO}"/><path class="sw-check" d="m14.6 10.3 3.2 3.2 6.5-6.9"/></svg><span>${x.nome}</span></button>`).join('')}</div></div>`;
    const pe = c && S.conf === 'cat:' + c.id ? `<p class="conf">Apagar «${esc(c.nome)}»?${n ? ` ${n === 1 ? 'O título dela fica' : `Os ${n} títulos dela ficam`} sem categoria.` : ''}</p><button class="btn out" data-a="conf-nao">${ic('x', 'ic-s')}Cancelar</button><button class="btn perigo" data-a="cat-apagar" data-id="${c.id}">${ic('trash', 'ic-s')}Apagar</button>`
      : c ? `${apagarPe('cat:' + c.id)}<button class="btn pri" data-a="cat-salvar">${ic('check', 'ic-s')}Salvar</button>`
        : `<button class="btn out outro" data-a="cat-outro">${ic('plus', 'ic-s')}Adicionar e abrir outro</button><button class="btn pri" data-a="cat-salvar">${ic('plus', 'ic-s')}Adicionar</button>`;
    return { titulo: c ? 'Categoria' : 'Nova categoria', icone: 'tag', corpo, pe };
  }
  // Alterar N títulos (o Selecionar): cada campo começa em Manter, como no InventarIA e no ResolvIA
  const MANTER = '__manter__';
  function folhaLote() {
    const ts = S.e.titulos.filter(t => S.sel && S.sel.has(t.id)), L = S.lote, e = S.e;
    if (!ts.length || !L) return null;
    const cats = e.categorias[ts[0].tipo] || [];
    const esc_ = (a, v, nome, icone, on) => `<button class="escolha${on ? ' on' : ''}" data-a="${a}" data-v="${esc(v)}">${on ? ic('check', 'ic-s') : icone}${esc(nome)}</button>`;
    // 0.84.0 (a ideia OD-R02): a Situação de todos; no Visto, a data (a de hoje, enquanto ninguém escolhe outra)
    const tipo = ts[0].tipo;
    let h = !guarda() ? '' : `<div class="campo">${lbl('bookmark', 'Situação')}<div class="escolhas">${esc_('lote-sit', MANTER, 'Manter', ic('igual', 'ic-s'), L.sit === MANTER)}${['quero', 'visto'].map(k => esc_('lote-sit', k, sitN(tipo, k), ic(SIT[k][1], 'ic-s'), L.sit === k)).join('')}</div></div>${L.sit === 'visto' ? campoVisto(tipo, L.data || hojeISO()) : ''}`;
    h += `<div class="campo">${lbl('tag', 'Categoria')}<div class="escolhas">${esc_('lote-cat', MANTER, 'Manter', ic('igual', 'ic-s'), L.cat === MANTER)}
      ${cats.map(c => pickCat('lote-cat', c, L.cat === c.id)).join('')}${esc_('lote-cat', '', 'Sem categoria', ic('x', 'ic-s'), L.cat === '')}</div></div>`;
    if (e.ajustes.quem && e.pessoas.length) {
      const q = L.quem, todos = q && e.pessoas.every(p => q.includes(p.id));
      h += `<div class="campo">${lbl('users', 'Quem')}<div class="escolhas">${esc_('lote-quem', MANTER, 'Manter', ic('igual', 'ic-s'), !q)}${esc_('lote-quem', '__ninguem__', 'Ninguém', ic('x', 'ic-s'), !!q && !q.length)}
        ${e.pessoas.length > 1 ? esc_('lote-quem', '__todos__', 'Todos', ic('users', 'ic-s'), todos) : ''}${e.pessoas.map(p => pickPessoa('lote-quem', p, !!q && q.includes(p.id))).join('')}</div></div>`;
    }
    const muda = L.cat !== MANTER || L.quem || L.sit !== MANTER;
    const pe = `<button class="btn pri" data-a="lote-aplicar"${muda ? '' : ' disabled'}>${ic('check', 'ic-s')}Aplicar</button>`;
    return { titulo: 'Alterar ' + plural(ts.length, 'título', 'títulos'), icone: 'nota', corpo: h, pe };
  }
  async function categorias(corpo) {
    try { const r = await api.post('categorias', corpo); S.e.categorias = r.categorias; novaRev(r.rev); S.conf = ''; render(); return true; } catch (err) { toast(err.message); return false; }
  }
  function cardTMDB() {
    const t = S.e.tmdb, mostrar = !t.chave || S.trocarChave;
    return card('tmdb', 'film', 'Filmes e séries (TMDB)', `<p class="lead">Com a chave grátis do ${site('https://www.themoviedb.org/signup', 'TMDB')}, o app acha os filmes e as séries, as capas e onde assistir. Peça a chave de uso pessoal em ${site('https://www.themoviedb.org/settings/api', 'Configurações › API')}, no site do TMDB.</p>
      <p class="credito">Este app usa a API do TMDB, mas não é endossado nem certificado pelo TMDB. Onde assistir: dados da ${site('https://www.justwatch.com/br', 'JustWatch')}.</p>
      ${t.chave ? `<p class="status${t.erro ? ' erro' : ''}">${t.erro ? esc(t.erro) : `Chave ${esc(t.fim)} · funcionando`}</p>` : ''}
      ${mostrar ? `<div class="campo">${lbl('key', 'Chave da API ou token de leitura', 'f-chave')}<input class="inp" id="f-chave" type="password" autocomplete="off" spellcheck="false" placeholder="Cole aqui"></div>
        <div class="acoes${t.chave ? ' dois' : ''}">${t.chave ? `<button class="btn out" data-a="chave-cancelar">${ic('x', 'ic-s')}Cancelar</button>` : ''}<button class="btn pri" data-a="chave-salvar">${ic('check', 'ic-s')}Salvar e testar</button></div>`
        : `<div class="acoes dois"><button class="btn perigo" data-a="chave-apagar">${ic('trash', 'ic-s')}Apagar</button><button class="btn pri" data-a="chave-trocar">${ic('key', 'ic-s')}Trocar</button></div>`}`);
  }
  // 0.4.0: os jogos vêm do IGDB (da Twitch), com o Client ID e o Client Secret de um app grátis no Twitch Developers
  function cardIGDB() {
    const t = S.e.igdb, mostrar = !t.chave || S.trocarIGDB;
    return card('igdb', 'gamepad', 'Jogos (IGDB)', `<p class="lead">Com um app grátis da Twitch, o OdisseIA acha os jogos e as capas.</p>
      ${t.chave ? `<p class="status${t.erro ? ' erro' : ''}">${t.erro ? esc(t.erro) : `Client ID ${esc(t.fim)} · funcionando`}</p>` : ''}
      ${mostrar ? `<div class="passos-box"><b>Como configurar</b><ol class="passos">
          <li>Ligue a verificação em duas etapas na conta da Twitch.</li>
          <li>No ${site('https://dev.twitch.tv/console/apps/create', 'Twitch Developers')}, crie um app com o endereço <code>http://localhost</code> e a categoria Application Integration.</li>
          <li>Cole aqui o Client ID e um Client Secret novo.</li></ol></div>
        <div class="campo">${lbl('key', 'Client ID', 'f-igdb-id')}<input class="inp" id="f-igdb-id" type="text" autocomplete="off" spellcheck="false" autocapitalize="off" placeholder="Cole aqui"></div>
        <div class="campo">${lbl('key', 'Client Secret', 'f-igdb-segredo')}<input class="inp" id="f-igdb-segredo" type="password" autocomplete="off" spellcheck="false" placeholder="Cole aqui"></div>
        <div class="acoes${t.chave ? ' dois' : ''}">${t.chave ? `<button class="btn out" data-a="igdb-cancelar">${ic('x', 'ic-s')}Cancelar</button>` : ''}<button class="btn pri" data-a="igdb-salvar">${ic('check', 'ic-s')}Salvar e testar</button></div>`
        : `<div class="acoes dois"><button class="btn perigo" data-a="igdb-apagar">${ic('trash', 'ic-s')}Apagar</button><button class="btn pri" data-a="igdb-trocar">${ic('key', 'ic-s')}Trocar</button></div>`}`);
  }
  // 0.50.0: os livros vêm do Google Books (a chave é opcional: sem ela, a cota grátis dividida com todo mundo) e da BrasilAPI
  function cardGB() {
    const t = S.e.gb, mostrar = !t.chave || S.trocarGB;
    let cotaHtml = '';
    if (t.chave && t.cota && t.cota.limite) {
      const u = Math.max(0, Number(t.cota.usadas) || 0);
      const lim = Math.max(1, Number(t.cota.limite) || 1000);
      const rest = Math.max(0, Number(t.cota.restam != null ? t.cota.restam : lim - u) || 0);
      const pct = Math.min(100, Math.round((u * 100) / lim));
      const tom = pct >= 90 || rest === 0 ? ' erro' : pct >= 70 ? ' aviso' : '';
      cotaHtml = `<div class="api-cota${tom}"><div class="api-cota-top"><span class="api-cota-k">Usado hoje</span><b class="api-cota-v">${u.toLocaleString('pt-BR')} de ${lim.toLocaleString('pt-BR')} buscas</b><span class="api-cota-r">restam ${rest.toLocaleString('pt-BR')}</span></div><div class="api-cota-bar" aria-hidden="true"><i style="width:${pct}%"></i></div></div>`;
    }
    return card('gb', 'book-open', 'Livros (Google Books)', `<p class="lead">O app acha os livros pelo nome e pelo código de barras. A chave do ${site('https://console.cloud.google.com/apis/library/books.googleapis.com', 'Google Cloud')} é grátis e opcional. Sem a chave, o limite grátis é dividido com todo mundo e acaba cedo.</p>
      ${t.chave || t.erro ? `<p class="status${t.erro ? ' erro' : ''}">${t.erro ? esc(t.erro) : `Chave ${esc(t.fim)} · funcionando`}</p>` : ''}
      ${cotaHtml}
      ${mostrar ? `<div class="campo">${lbl('key', 'Chave de API', 'f-gb')}<input class="inp" id="f-gb" type="password" autocomplete="off" spellcheck="false" placeholder="Cole aqui"></div>
        <div class="acoes${t.chave ? ' dois' : ''}">${t.chave ? `<button class="btn out" data-a="gb-cancelar">${ic('x', 'ic-s')}Cancelar</button>` : ''}<button class="btn pri" data-a="gb-salvar">${ic('check', 'ic-s')}Salvar e testar</button></div>`
        : `<div class="acoes dois"><button class="btn perigo" data-a="gb-apagar">${ic('trash', 'ic-s')}Apagar</button><button class="btn pri" data-a="gb-trocar">${ic('key', 'ic-s')}Trocar</button></div>`}`);
  }
  function cardCorrerIA() {
    const c = S.e.correria, u = c.ultimo;
    return card('correria', 'chat', 'CorrerIA', `<div class="linha-sw"><div><b>${ic('zap', 'ic-s')}Usar com o CorrerIA</b><span>Veja e mude a lista da casa pela Conversa do CorrerIA, pelo WhatsApp ou por outra IA.</span></div>
      <button class="sw${c.ligado ? ' on' : ''}" data-a="aj" data-k="correria" role="switch" aria-checked="${c.ligado}" aria-label="Usar com o CorrerIA"></button></div>
      ${/* 0.60.0 (os textos da família, «sim, pode seguir»): ligado e sem uso, o que fazer, como nos outros apps */ ''}${c.ligado ? `<p class="lead correria-uso">${u ? `Último uso: ${esc(u.app)}, ${esc(dia(u.em.slice(0, 10)))} às ${esc(u.em.slice(11, 16))}.` : 'Nenhum pedido. Faça um pedido na Conversa do CorrerIA.'}</p>` : ''}`);
  }
  // 0.9.0 (o dono: "no OdisseIA criar também sensores do Home Assistant"): o cartão dos outros apps
  function cardSensores() {
    const on = !!S.e.ajustes.sensores, l = ligados();
    const lista = [
      ['sensor.odisseia_quero_ver', 'quantos em Quero ver, por tipo'],
      l.includes('serie') && ['sensor.odisseia_em_andamento', 'as séries em andamento e onde cada uma parou'],
      l.includes('serie') && ['sensor.odisseia_proximo_episodio', 'a data do próximo episódio, com a série'],
      l.includes('jogo') && ['sensor.odisseia_proximo_jogo', 'a data do próximo jogo que vai sair'],
      guarda() && ['sensor.odisseia_concluidos_no_mes', 'quantos foram vistos ou jogados neste mês'],
      // 0.63.0 (a revisão dos sensores, SE-OD1 e SE-OD2)
      ['serie', 'filme', 'jogo'].some(k => l.includes(k)) && ['sensor.odisseia_sai_hoje', `${juntos([['serie', 'os episódios'], ['filme', 'os filmes'], ['jogo', 'os jogos']].filter(([k]) => l.includes(k)).map(x => x[1]))} que saem hoje`],
      preOn() && ['binary_sensor.odisseia_promocao', 'ligado com um jogo da lista em promoção'],
    ].filter(Boolean);
    return card('sensores', 'activity', 'Sensores no Home Assistant', `<div class="linha-sw"><div><b>${ic('activity', 'ic-s')}Criar sensores</b><span>O que a casa quer ver e já viu aparece no Home Assistant, para usar em painéis e automações.</span></div>
        <button class="sw${on ? ' on' : ''}" data-a="aj" data-k="sensores" role="switch" aria-checked="${on}" aria-label="Criar sensores"></button></div>
      ${on ? `<div class="sub-box sensor-list">${lista.map(([id, o]) => `<div class="sensor-row"><code>${id}</code><span>${o}</span></div>`).join('')}</div>` : ''}`);
  }
  const tamanho = n => n >= 1048576 ? (n / 1048576).toFixed(1).replace('.', ',') + ' MB' : Math.max(1, Math.round(n / 1024)) + ' KB';
  // a data «às» a hora, como nos outros apps («28/11/2026 às 15:37»)
  const quando = iso => `${iso.slice(8, 10)}/${iso.slice(5, 7)}/${iso.slice(0, 4)} às ${iso.slice(11, 16)}`;
  const dataHora = iso => quando(iso).replace(' às ', ', ');  // 0.74.0: no meio de uma frase
  const confirma = (texto, a, icone, rotulo, extra = '', classe = 'pri') => `<div class="conf-box"><p>${esc(texto)}</p><div class="acoes dois"><button class="btn out" data-a="conf-nao">${ic('x', 'ic-s')}Cancelar</button><button class="btn ${classe}" data-a="${a}" ${extra}>${ic(icone, 'ic-s')}${rotulo}</button></div></div>`;
  function zips(origem, l) {
    return `<ul class="zips">${l.map(x => {
      const k = `${origem}:${x.nome}`;
      return `<li><span><b>${esc(quando(x.em))}</b><small>${origem === 'backup' ? `${esc(tamanho(x.tamanho))} · ${esc(x.nome)}` : esc(x.motivo || 'automática')}</small></span>
        ${S.conf === k ? confirma(origem === 'backup' ? 'Restaurar este backup?' : 'Restaurar esta versão?', 'restaurar', 'refresh', 'Restaurar', `data-origem="${origem}" data-nome="${esc(x.nome)}"`)
          : `<button class="btn out" data-a="conf" data-v="${esc(k)}">${ic('refresh', 'ic-s')}Restaurar</button>`}</li>`;
    }).join('')}</ul>`;
  }
  // 0.74.0: sem conexão, a janela dizia Carregando… para sempre
  const pedirDados = () => { if (!S.dados) { S.dados = { backups: [], versoes: [], carregando: true }; api.get('dados').then(r => { S.dados = r; render(); }).catch(err => { S.dados = { backups: [], versoes: [], erro: err.message }; render(); }); } };
  // 0.20.0 (PADROES.md: "o restaurar backup deve estar dentro de um botão de backups, igual o ver versões"): as listas na janela
  function folhaZips(f) {
    pedirDados();
    const d = S.dados, backup = f.tipo === 'backups', l = backup ? d.backups : d.versoes;
    const corpo = d.carregando ? '<p class="lead">Carregando…</p>' : d.erro ? deNovo(d.erro, 'dados-de-novo') : l.length ? zips(backup ? 'backup' : 'versao', l)
      : `<p class="lead">${backup ? 'Nenhum backup. Toque em Criar backup.' : 'Nenhuma versão anterior. A primeira aparece depois que você mudar alguma coisa.'}</p>`;
    return { titulo: backup ? 'Backups' : 'Versões anteriores', icone: backup ? 'archive' : 'archive-restore', corpo };
  }
  // 0.74.0: com os dados sem abrir, o Exportar e o Criar backup guardariam uma casa vazia: ficam apagados, com o motivo em cima
  /* 0.90.0 (a ideia OD-N02, aprovada pelo dono: «Trazer o que a casa viu»; "mas tem também com as outras plataformas? prime,
     etc...?"): Dados › Importar o que já vi. A janela tem os passos de cada serviço, a procura (no servidor, com a janela aberta ou
     não) e a conferência: Certos (marcados), Dúvidas (a pessoa escolhe) e Não achei. Nada entra antes de ela tocar em Importar */
  const EXPORTADOR = 'https://github.com/caret-collective/watch-history-exporter-for-amazon-prime-video';
  const FONTES_ASS = { netflix: ['Netflix', 'Importar da Netflix'], prime: ['Prime Video', 'Importar do Prime Video'], outro: ['Outro', 'Importar uma lista'] };
  const podeAss = () => guarda() && ligados().some(ehTV);
  const mil = n => n.toLocaleString('pt-BR');
  const titulosN = n => `${mil(n)} ${n === 1 ? 'título' : 'títulos'}`;
  const procuraAss = () => S.ass.r && S.ass.r.procura;
  const andaAss = p => !!p && (p.estado === 'procurando' || p.estado === 'gravando');
  function pedirAss() {
    const A = S.ass;
    if (A.r || A.pedindo) return;
    A.pedindo = true;
    api.get('assistidos').then(porAss).catch(() => { A.r = { procura: null, ultima: null }; }).finally(() => { A.pedindo = false; render(); });
  }
  /** O que o servidor disse. Uma procura nova começa com os certos marcados; a que gravou fecha a janela e diz quantos entraram. */
  function porAss(r) {
    const A = S.ass, p = r.procura, era = procuraAss();
    A.r = r;
    if (p && p.id !== A.id) Object.assign(A, { id: p.id, aba: '', g: {}, certos: true, marcas: {}, erro: '', texto: '' });
    if (!p || (era && era.estado !== p.estado) || !era) A.g = {};
    if (era && !p && r.ultima && r.ultima.id === era.id) {
      toast(`${feitosAss(r.ultima)}.`);
      S.dados = null;  // as Versões anteriores ganharam a de antes
      if (S.folha && S.folha.tipo === 'assistidos') fecharFolha();
      carregar().catch(() => {});
    }
    clearTimeout(A.timer);
    if (andaAss(p)) A.timer = setTimeout(olharAss, 1500);
  }
  const olharAss = () => api.get('assistidos').then(porAss).then(render).catch(() => { S.ass.timer = setTimeout(olharAss, 5000); });
  const feitosAss = u => [u.novos ? `${titulosN(u.novos)} ${u.novos === 1 ? 'entrou' : 'entraram'}` : '', u.mudados ? `${titulosN(u.mudados)} da lista ${u.mudados === 1 ? 'mudou' : 'mudaram'}` : ''].filter(Boolean).join(' e ') || 'Nada mudou';
  const andamentoAss = p => p.estado === 'gravando' ? `Guardando… ${mil(p.gravados)} de ${mil(p.gravar)}` : `Procurando… ${mil(p.feitos)} de ${mil(p.total)}`;
  const statusAss = p => andaAss(p) ? `<p class="status manual" role="status">${andamentoAss(p)}</p>` : p.erro ? `<p class="status erro" role="status">${esc(p.erro)}</p>`
    : p.estado === 'parado' ? `<p class="status manual">Parei em ${mil(p.feitos)} de ${mil(p.total)}.</p>` : `<p class="status">${titulosN(p.certo + p.duvida)} para conferir.</p>`;
  function cardAssistidos() {
    if (!podeAss()) return '';
    pedirAss();
    const p = procuraAss(), u = S.ass.r && S.ass.r.ultima;
    const corpo = !S.e.tmdb.chave ? `<p class="lead">Falta a chave do TMDB.</p><div class="acoes"><button class="btn out" data-a="ir-config" data-v="integracoes">${ic('key', 'ic-s')}Pôr a chave</button></div>`
      : p ? `${statusAss(p)}<div class="acoes"><button class="btn pri" data-a="ass-abrir" data-v="${esc(p.fonte)}">${ic(andaAss(p) ? 'search' : 'visto', 'ic-s')}${andaAss(p) ? 'Ver o andamento' : 'Conferir'}</button></div>`
        : `<div class="escolhas">${Object.entries(FONTES_ASS).map(([k, [n]]) => `<button class="escolha" data-a="ass-abrir" data-v="${k}">${ic(k === 'outro' ? 'list' : 'tv', 'ic-s')}${n}</button>`).join('')}</div>`;
    return card('assistidos', 'visto', 'Importar o que já vi', `<p class="lead">Traz o que a casa viu nos streamings, com o dia de cada título.</p>${corpo}
      ${u && !p ? `<div class="ass-ultima">${S.conf === 'ass-desfazer' ? confirma(`Desfazer a importação? ${u.novos ? `${titulosN(u.novos)} ${u.novos === 1 ? 'sai' : 'saem'} da lista.` : 'O que mudou volta ao que era.'}`, 'ass-desfazer', 'back', 'Desfazer')
    : `<p class="lead">${FONTES_ASS[u.fonte][0]}, ${dataBR(u.em)}: ${feitosAss(u)}.</p><div class="acoes"><button class="btn out" data-a="conf" data-v="ass-desfazer">${ic('back', 'ic-s')}Desfazer</button></div>`}</div>` : ''}`);
  }
  function folhaAssistidos() {
    pedirAss();
    const A = S.ass, p = procuraAss(), titulo = FONTES_ASS[p ? p.fonte : A.fonte][1], j = (corpo, pe) => ({ titulo, icone: 'visto', corpo, pe });
    if (!p) return A.pergunta ? j(perguntaAss(A.pergunta)) : j(passosAss(), pePassosAss());
    if (andaAss(p)) {
      const [n, t] = p.estado === 'gravando' ? [p.gravados, p.gravar] : [p.feitos, p.total];
      return j(`${statusAss(p)}<div class="rel-track" role="progressbar" aria-label="Andamento" aria-valuemin="0" aria-valuemax="${t}" aria-valuenow="${n}"><i class="rel-fill" style="width:${t ? Math.round(n / t * 100) : 0}%"></i></div>
        <p class="nota">A janela pode ficar fechada.</p>`, p.estado === 'gravando' ? '' : `<button class="btn out" data-a="ass-ir" data-v="parar">${ic('x', 'ic-s')}Parar</button>`);
    }
    return j(conferirAss(p), peConferirAss(p));
  }
  function passosAss() {
    const A = S.ass, f = A.fonte, caixa = (t, ls) => `<div class="passos-box"><b>${t}</b><ol class="passos">${ls.map(l => `<li>${l}</li>`).join('')}</ol></div>`;
    const colar = (nome, ph, nota = '') => `<div class="campo">${lbl('texto', nome, 'ass-texto')}<textarea class="inp" id="ass-texto" rows="5" placeholder="${ph}">${esc(A.texto)}</textarea>${nota}</div>`;
    return (A.lendo ? '<p class="status manual" role="status">Lendo o histórico…</p>' : A.erro ? `<p class="status erro" role="status">${esc(A.erro)}</p>` : '')
      + (f === 'netflix' ? caixa('Como baixar o arquivo', [`Abra o ${site('https://www.netflix.com/settings/viewed', 'Histórico de títulos assistidos')} no perfil certo.`, 'No fim da página, toque em Baixar tudo.', 'Escolha aqui o arquivo que baixou.'])
        : f === 'prime' ? caixa('Na hora, pelo computador', [`Abra o ${site(EXPORTADOR, 'exportador no GitHub')} e siga os passos de lá. É da comunidade, não da Amazon.`, 'Escolha aqui o arquivo que baixou.'])
          + caixa('Pela Amazon, de 1 a 3 dias', ['Na conta da Amazon, abra Dados e privacidade › Solicitar meus dados.', 'Peça os do Prime Video e espere o aviso.', 'Escolha aqui o .zip que baixou.'])
          : '<p class="lead">Uma planilha CSV ou uma lista colada, com um título por linha. O dia é opcional.</p>')
      + (S.e.ajustes.quem && S.e.pessoas.length ? `<div class="campo">${lbl('users', 'De quem é o histórico')}<div class="escolhas" role="group" aria-label="De quem é o histórico">${S.e.pessoas.map(x => pickPessoa('ass-quem', x, A.quem.includes(x.id), ` aria-pressed="${A.quem.includes(x.id)}"`)).join('')}</div></div>` : '')
      + (f === 'netflix' ? '' : f === 'prime' ? colar('Colar o histórico', 'Cole aqui', `<p class="nota">Copie a página ${site('https://www.primevideo.com/settings/watch-history', 'Histórico de exibição')} inteira.</p>`) : colar('Colar a lista', '25/12/2026 Cidade Azul&#10;Vale Cinza T1E5'));
  }
  const pePassosAss = () => {
    const A = S.ass, dis = A.lendo ? ' disabled' : '', so = A.fonte === 'netflix';
    return `<button class="btn ${so ? 'pri' : 'out'}" data-a="ass-arquivo"${dis}>${ic('subir', 'ic-s')}Escolher arquivo</button>${so ? '' : `<button class="btn pri" data-a="ass-ler"${dis}>${ic('search', 'ic-s')}Ler o que colei</button>`}`;
  };
  const perguntaAss = q => `<p class="lead">No arquivo, «${esc(q.nome)}» foi visto em <b>${esc(q.texto)}</b>. Que dia é esse?</p>
    <div class="escolhas">${['dma', 'mda'].map(o => `<button class="escolha" data-a="ass-ordem" data-v="${o}">${ic('calendar', 'ic-s')}${new Date(q[o] + 'T12:00:00').toLocaleDateString('pt-BR', { day: 'numeric', month: 'long', year: 'numeric' })}</button>`).join('')}</div>`;

  // a conferência
  const ABAS_ASS = [['certo', 'Certos', 'check'], ['duvida', 'Dúvidas', 'info'], ['nada', 'Não achei', 'search']];
  const abaAss = p => S.ass.aba && p[S.ass.aba] ? S.ass.aba : (ABAS_ASS.find(([k]) => p[k]) || ['certo'])[0];
  /** O que está marcado: a opção do título (0, a primeira) ou -1. Nas Dúvidas, nenhuma até a pessoa escolher. */
  const marcaAss = (k, g) => S.ass.marcas[k] != null ? S.ass.marcas[k] : g === 'certo' && S.ass.certos ? 0 : -1;
  function contaAss(p) {
    const A = S.ass, vs = Object.values(A.marcas), sim = vs.filter(v => v >= 0).length;
    return A.certos ? p.certo + sim - vs.filter(v => v < 0).length : sim;  // marcar de novo apaga a marca: só fica o que difere
  }
  function pedirGrupoAss(k) {
    const g = S.ass.g[k] || (S.ass.g[k] = { itens: [], total: null, pedindo: false, erro: '' });
    if (g.pedindo) return;
    Object.assign(g, { pedindo: true, erro: '' });
    api.get(`assistidos?grupo=${k}&de=${g.itens.length}`).then(r => { g.itens = g.itens.concat(r.itens); g.total = r.total; }).catch(err => { g.erro = err.message; }).finally(() => { g.pedindo = false; render(); });
  }
  const capaAss = o => o.capa ? `<img class="capa" src="api/img/w92${esc(o.capa)}" data-ic="${TIPO[o.tipo][1]}" alt="" width="46" height="69" loading="lazy" decoding="async">` : `<span class="capa">${ic(TIPO[o.tipo][1])}</span>`;
  const linhaAss = (acao, on, o, linhas) => `<li class="linha-tit"><button class="tit" ${acao} aria-pressed="${on}"><span class="marca${on ? ' on' : ''}">${ic('check', 'ic-s')}</span>${capaAss(o)}<span class="t-txt"><b>${esc(o.nome)}</b>${linhas.filter(Boolean).join('')}</span></button></li>`;
  const p1 = (...xs) => `<small>${esc(xs.filter(Boolean).join(' · '))}</small>`;
  function ganhaAss(x) {
    const onde = x.ops[0].tipo !== 'serie' || !x.parou ? '' : x.parou[2] ? 'Série inteira' : x.parou[0] ? `Parou em ${ep(x.parou[0], x.parou[1])}` : '';
    const ja = { dia: 'Na lista: ganha o dia', quem: 'Na lista: ganha quem viu', visto: 'Na lista: passa a Visto', ep: `Na lista: ${onde.toLowerCase().replace(/^parou em t/, 'parou em T')}` }[x.muda];
    return ja ? `<small class="dest">${ja}</small>` : onde ? p1(onde) : '';
  }
  function conferirAss(p) {
    const A = S.ass, k = abaAss(p), g = A.g[k];
    if (!g && p[k]) setTimeout(() => pedirGrupoAss(k));
    const dia = x => x.dia ? dataBR(x.dia) : 'sem o dia', achado = o => [TIPO[o.tipo][0], o.ano];
    const linhas = !g ? '' : k === 'certo' ? `<ul class="titulos">${g.itens.map(x => { const o = x.ops[0]; return linhaAss(`data-a="ass-marcar" data-k="${x.k}"`, marcaAss(x.k, k) >= 0, o, [p1(...achado(o), dia(x)), ganhaAss(x)]); }).join('')}</ul>`
      : k === 'duvida' ? g.itens.map(x => `<div class="ass-duvida"><p class="lead"><b>${esc(x.nome)}</b> · ${dia(x)}</p><ul class="titulos">${x.ops.map((o, i) => linhaAss(`data-a="ass-opcao" data-k="${x.k}" data-i="${i}"`, marcaAss(x.k, k) === i, o, [p1(...achado(o), o.original !== o.nome ? o.original : '')])).join('')}</ul></div>`).join('')
        : `<ul class="mem-lista">${g.itens.map(x => `<li><span><b>${esc(x.nome)}</b><small>${dia(x)}</small></span></li>`).join('')}</ul>`;
    const fica = [p.iguais ? `${titulosN(p.iguais)} já ${p.iguais === 1 ? 'está' : 'estão'} na lista, sem nada a mudar.` : '',
      p.fora ? `${titulosN(p.fora)} ${p.fora === 1 ? 'ficou' : 'ficaram'} de fora: o tipo está desligado em Opções.` : '', p.passou ? `O arquivo é grande: li os ${mil(p.total)} títulos vistos por último.` : ''].filter(Boolean);
    const abas = ABAS_ASS.filter(([a]) => p[a]);
    return `${p.erro || p.estado === 'parado' ? statusAss(p) : ''}${p.estado === 'parado' ? `<div class="acoes"><button class="btn out" data-a="ass-ir" data-v="continuar">${ic('play', 'ic-s')}Continuar a procura</button></div>` : ''}
      ${fica.length ? `<p class="lead">${fica.join(' ')}</p>` : ''}
      ${abas.length > 1 ? barraAbas(abas.map(([a, n, i]) => `<button role="tab" aria-selected="${a === k}" class="${a === k ? 'on' : ''}" data-a="ass-aba" data-v="${a}">${ic(i, 'ic-s')}${n} ${mil(p[a])}</button>`).join(''), 'cfg ass-abas', 'O que achei') : ''}
      ${!p[k] ? (p.iguais ? '' : '<p class="vazio">Nenhum título para importar.</p>') : k === 'certo' ? `<div class="acoes ass-todos"><button class="btn out" data-a="ass-todos">${ic(A.certos ? 'x' : 'check', 'ic-s')}${A.certos ? 'Desmarcar todos' : 'Marcar todos'}</button></div>`
    : `<p class="lead ass-frase">${k === 'duvida' ? 'Marque o título certo. Os que ficarem sem marca não entram.' : 'O TMDB não tem estes nomes. Procure no Adicionar com outro nome.'}</p>`}
      ${linhas}${g && g.erro ? deNovo(g.erro, 'ass-mais', k) : g && g.total > g.itens.length ? `<div class="acoes ver-todos"><button class="btn out" data-a="ass-mais" data-v="${k}"${g.pedindo ? ' disabled' : ''}>${ic('chev', 'ic-s abaixo')}Ver mais (${mil(g.total - g.itens.length)})</button></div>` : p[k] && (!g || g.total == null) ? SKEL : ''}`;
  }
  function peConferirAss(p) {
    const n = contaAss(p);
    return S.conf === 'ass-cancelar' ? `<p class="conf">Descartar o que achei neste histórico?</p><button class="btn out" data-a="conf-nao">${ic('x', 'ic-s')}Cancelar</button><button class="btn perigo" data-a="ass-ir" data-v="cancelar">${ic('trash', 'ic-s')}Descartar</button>`
      : `<button class="btn perigo so-ic" data-a="conf" data-v="ass-cancelar" aria-label="Descartar" title="Descartar">${ic('trash', 'ic-s')}</button><button class="btn pri" data-a="ass-gravar"${n ? '' : ' disabled'}>${ic('check', 'ic-s')}Importar ${titulosN(n)}</button>`;
  }
  async function lerAss(corpo) {
    const A = S.ass;
    Object.assign(A, { lendo: true, erro: '', pergunta: null });
    render();
    try {
      const r = await api.post('assistidos', Object.assign({ acao: 'ler', fonte: A.fonte, quem: A.quem }, corpo));
      if (r.pergunta) A.pergunta = Object.assign(r.pergunta, { corpo });
      else porAss(r);
    } catch (err) { A.erro = err.message; }
    A.lendo = false;
    render();
  }
  function abaDados() {
    pedirDados();
    const ruim = S.e.nao_abriu, zip = ic('baixar', 'ic-s') + 'Baixar ZIP', dono = administra();
    const baixar = (rota, rot) => ruim ? `<button type="button" class="btn out" disabled>${rot}</button>` : `<a class="btn out" href="api/dados/${rota}" download>${rot}</a>`;
    const linha = (icone, nome, txt, botao) => `<div class="exp-linha"><div><b>${ic(icone, 'ic-s')}${nome}</b><span>${txt}</span></div>${botao}</div>`;
    return (ruim ? card('nao-abriu', 'alert', 'Os dados não abriram', `<p class="lead">${naoAbriu()}</p><p class="lead">Até lá, o Exportar e o Criar backup ficam desligados, para não guardar uma lista vazia.</p>`) : '')
      + card('exportar', 'baixar', 'Exportar', `<p class="lead">Um arquivo para guardar ou levar para outra casa.</p>
        ${linha('package', 'Tudo (ZIP)', 'A lista, as categorias e as capas. As chaves e as contas das lojas não vão junto.', baixar('exportar', zip))}
        ${linha('tabela', 'Planilha (Excel)', 'A lista, com a situação, quem, a categoria e a data em que viu.', baixar('planilha', ic('baixar', 'ic-s') + 'Baixar Excel'))}`)
      + card('backup', 'archive', 'Backup na pasta share', `<p class="lead">Cópia completa em <code>share/odisseia/backups</code>. Os backups do Home Assistant também incluem o OdisseIA.</p>
        <div class="acoes${dono ? ' dois' : ''}"><button class="btn pri" data-a="backup"${ruim ? ' disabled' : ''}>${ic('archive', 'ic-s')}Criar backup</button>${dono ? `<button class="btn out" data-a="ver-zips" data-v="backups">${ic('archive-restore', 'ic-s')}Ver backups</button>` : ''}</div>
        ${S.dados.sem_espaco && S.e.ajustes.backup_auto ? '<p class="status erro" role="status">O backup sozinho está parado: há menos de 2&nbsp;GB livres no Home Assistant. Libere espaço.</p>' : ''}
        <div class="linha-sw"><div><b>${ic('calendar-clock', 'ic-s')}Criar backup sozinho</b><span>Um por semana. Ficam os 10 últimos.</span></div>
          <button class="sw${S.e.ajustes.backup_auto ? ' on' : ''}" data-a="aj" data-k="backup_auto" role="switch" aria-checked="${S.e.ajustes.backup_auto}" aria-label="Criar backup sozinho"${ruim ? ' disabled' : ''}></button></div>`)
      + cardAssistidos()
      + (dono ? card('importar', 'subir', 'Importar', `<p class="lead">O arquivo de um Exportar ou de um backup. Troca tudo o que há agora.</p>
        ${S.importar ? confirma(`Trocar tudo pelo arquivo ${S.importar.nome}?`, 'importar', 'subir', 'Importar') : `<div class="acoes"><button class="btn out" data-a="escolher">${ic('subir', 'ic-s')}Escolher arquivo</button></div>`}`)
      + card('versoes', 'archive-restore', 'Versões anteriores', `<p class="lead">O app guarda uma cópia sozinho enquanto você usa e antes de importar, restaurar ou começar do zero.</p>
        <div class="acoes"><button class="btn out" data-a="ver-zips" data-v="versoes">${ic('archive-restore', 'ic-s')}Ver versões</button></div>`) : '')
      + card('onde', 'database', 'Onde ficam os dados', `<p class="lead">Na pasta <code>/data</code> do app, que entra no backup do Home Assistant.</p>
        <p class="lead">A Memória da IA é de todos os apps e fica na pasta share (<code>share/familia</code>).</p>`)
      + (dono ? card('zerar', 'trash', 'Começar do zero', `<p class="lead">Apaga os títulos, as capas e a Conversa. As configurações ficam. Antes, o app guarda uma cópia em Versões anteriores.</p>
        ${S.conf === 'zerar' ? confirma('Apagar tudo agora?', 'zerar', 'trash', 'Apagar tudo', '', 'perigo') : `<div class="acoes"><button class="btn perigo" data-a="conf" data-v="zerar">${ic('trash', 'ic-s')}Apagar tudo</button></div>`}`) : '');
  }
  const TEMAS = [['auto', 'Sistema', 'phone'], ['claro', 'Claro', 'sun'], ['escuro', 'Escuro', 'moon']];
  const TAG = 'M8 0h20a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8L0 13V7z', FURO = 'M9.7 10a2.7 2.7 0 1 0-5.4 0a2.7 2.7 0 1 0 5.4 0z';
  function abaAparencia() {
    const a = S.e.ajustes, atual = corAtual();
    return card('tema', 'contrast', 'Tema', `<p class="lead">Cada aparelho guarda a sua escolha.</p>
        <div class="temas" role="radiogroup" aria-label="Tema">${TEMAS.map(([k, n, i]) => `<button role="radio" aria-checked="${S.tema === k}" class="${S.tema === k ? 'on' : ''}" data-a="tema" data-v="${k}">${ic(i)}<span>${n}</span></button>`).join('')}</div>`)
      + card('cor', 'palette', 'Cor do app', `<p class="lead">Vale para todos os aparelhos.</p>
        <div class="linha-sw"><div><b>${ic('calendar', 'ic-s')}Cor do dia</b><span>Muda a cor do app todo dia.</span></div>
          <button class="sw${a.cor_dia ? ' on' : ''}" data-a="aj" data-k="cor_dia" role="switch" aria-checked="${a.cor_dia}" aria-label="Cor do dia"></button></div>
        <div class="cores" role="radiogroup" aria-label="Cor do app">${PALETA.map(c => `<button class="tsw${c.id === atual ? ' on' : ''}" role="radio" aria-checked="${c.id === atual}" style="--a:${c.fill}" data-a="cor" data-v="${c.id}">
          <svg viewBox="-5 -5 40 30" aria-hidden="true"><path class="sw-ring" d="${TAG}"/><path class="sw-gap" d="${TAG}"/><path class="sw-fill" d="${TAG + FURO}"/><path class="sw-check" d="m14.6 10.3 3.2 3.2 6.5-6.9"/></svg><span>${c.nome}</span></button>`).join('')}</div>`);
  }
  function abaOpcoes() {
    const a = S.e.ajustes, so = ligados().length === 1;
    const tipo = (k, icone, nome, txt) => `<div class="linha-sw"><div><b>${ic(icone, 'ic-s')}${nome}</b><span>${so && a.tipos[k] ? 'Pelo menos um fica ligado.' : txt}</span></div>
      <button class="sw${a.tipos[k] ? ' on' : ''}" data-a="aj-tipo" data-k="${k}" role="switch" aria-checked="${a.tipos[k]}" aria-label="${nome}"${so && a.tipos[k] ? ' disabled' : ''}></button></div>`;
    return card('controlar', 'layers', 'O que controlar', `
      ${tipo('filme', 'film', 'Filmes', 'Os filmes e as coleções (as sagas).')}${tipo('serie', 'tv', 'Séries', 'O episódio em que cada um parou e os que vão sair.')}${tipo('jogo', 'gamepad', 'Jogos', 'Os jogos e as coleções, pelo IGDB.')}${tipo('livro', 'book-open', 'Livros', 'Os livros, pelo nome ou pelo código de barras.')}`)
      // 0.49.0: Guardar o que foi concluído (ligado de início; a frase diz o que o recurso faz)
      + card('historico', 'visto', 'Concluídos', `<div class="linha-sw"><div><b>${ic('archive', 'ic-s')}Guardar o que foi concluído</b><span>O que a casa viu, jogou ou leu fica no Concluídos, nos gráficos e no relatório.</span></div>
      <button class="sw${guarda() ? ' on' : ''}" data-a="aj" data-k="historico" role="switch" aria-checked="${guarda()}" aria-label="Guardar o que foi concluído"></button></div>`)
      + card('cat-unicas', 'tag', 'Categorias', `<div class="linha-sw"><div><b>${ic('tag', 'ic-s')}Categorias únicas</b><span>Uma lista só de categorias, para todos os tipos.</span></div>
      <button class="sw${a.cat_unicas ? ' on' : ''}" data-a="aj-cat" role="switch" aria-checked="${!!a.cat_unicas}" aria-label="Categorias únicas"></button></div>`) + card('quem-ve', 'users', 'Quem vê', `<div class="linha-sw"><div><b>${ic('users', 'ic-s')}Marcar quem vê</b><span>Cada título diz quem da casa está vendo ou já viu.</span></div>
      <button class="sw${a.quem ? ' on' : ''}" data-a="aj" data-k="quem" role="switch" aria-checked="${a.quem}" aria-label="Marcar quem vê"></button></div>`) + cardStreamings() + cardSai() + cardNovidades();
  }
  /* 0.23.0 (o PADROES.md, «Busca rápida»; o dono: "busca rápida de uma config, vale para todos os apps"; "busca rápida de
     memórias cadastradas"): o campo no alto, sempre à vista; filtra enquanto se escreve, sem acento nem maiúscula. Nas
     Configurações, com algo escrito, os cartões de todas as abas, sem as abas */
  const bq = k => (S.bq && S.bq[k]) || '';
  // 0.25.1 (o dono: "Deixa o abrir e o fechar ao lado da busca"): lado, o que vai na mesma linha, à direita do campo
  // 0.74.0: sem achar nada, a mesma frase em toda busca, com o Limpar ao lado
  const campoBusca = (k, ph, lado = '') => {
    const campo = `<div class="busca-rapida"><span class="br-ic" aria-hidden="true">${ic('search', 'ic-s')}</span>
      <input id="bq-${k}" class="inp" type="search" autocomplete="off" enterkeyhint="search" data-bq-campo="${k}" placeholder="Procurar" aria-label="${ph}" value="${esc(bq(k))}">${k === 'mem' ? '' : '<kbd aria-hidden="true">/</kbd>'}
      <button type="button" class="busca-x" data-a="bq-limpar" data-v="${k}" aria-label="Limpar a busca"${bq(k) ? '' : ' hidden'}>${ic('x', 'ic-s')}</button></div>`;
    return `${lado ? `<div class="busca-linha">${campo}${lado}</div>` : campo}
    <div class="bq-vazio" data-bq-vazio="${k}" hidden><p class="lead">Nada com esse nome. Tente outra palavra.</p><button type="button" class="btn out" data-a="bq-limpar" data-v="${k}">${ic('x', 'ic-s')}Limpar</button></div>`;
  };
  function aplicarBuscas() {
    const vale = (k, els) => {
      const q = semAcento(bq(k));
      let algum = false;
      els.forEach(x => { const v = !q || temTudo(semAcento(x.textContent), q); x.hidden = !v; if (v) algum = true; });
      document.querySelectorAll(`[data-bq-vazio="${k}"]`).forEach(v => { v.hidden = !q || algum; });
      document.querySelectorAll(`[data-a="bq-limpar"][data-v="${k}"]`).forEach(x => { x.hidden = !bq(k); });
    };
    if (document.getElementById('bq-config')) vale('config', document.querySelectorAll('#app > .cfg-grade > section.card'));
    if (document.getElementById('bq-mem')) vale('mem', document.querySelectorAll('.mem-lista > li'));
    if (document.getElementById('bq-bib')) vale('bib', document.querySelectorAll('.bib-lista > li'));  // 0.54.0: a Biblioteca
    if (document.getElementById('bq-cat')) buscaCategorias();
    if (document.getElementById('bq-pesq')) buscaPesquisas();  // 0.68.0: as Pesquisas da IA
    if (document.querySelector('#app .cfg-grade')) mosaico();  // 0.47.0: as Configurações em duas colunas (também depois da busca)
  }
  // 0.37.0: nas Categorias, as linhas que casam (o nome ou «N títulos»); o cartão do tipo que casa (Filmes, Séries…) fica
  // inteiro; o que fica sem nada sai
  function buscaCategorias() {
    const q = semAcento(bq('cat'));
    let algum = false;
    document.querySelectorAll('#app > section.card').forEach(c => {
      const h = c.querySelector(':scope > .rot h2'), todo = !q || temTudo(semAcento(h && h.firstChild ? h.firstChild.textContent : ''), q);
      let n = 0;
      c.querySelectorAll('.cat-linha').forEach(l => { const v = todo || temTudo(semAcento(l.textContent), q); l.hidden = !v; if (v) n++; });
      c.hidden = !todo && !n;
      if (!c.hidden) algum = true;
    });
    document.querySelectorAll('[data-bq-vazio="cat"]').forEach(v => { v.hidden = !q || algum; });
    document.querySelectorAll('[data-a="bq-limpar"][data-v="cat"]').forEach(x => { x.hidden = !bq('cat'); });
  }
  function telaConfig() {
    const abas = barraAbas(ABAS.map(([k, n, i]) => `<button role="tab" aria-selected="${S.aba === k}" class="${S.aba === k ? 'on' : ''}" data-a="aba" data-v="${k}">${ic(i, 'ic-s')}${n}</button>`).join(''), 'cfg');
    const l = ligados();
    const corpo = S.aba === 'dados' ? abaDados() : S.aba === 'aparencia' ? abaAparencia() : S.aba === 'opcoes' ? abaOpcoes()
      // 0.22.4 (o PADROES.md: a ordem de Integrações): CorrerIA › IA › Memória da IA › Falar › Uso da IA › as integrações
      // próprias do app (o TMDB e o IGDB) › Sensores
      : cardCorrerIA() + cardIA() + (S.e.ajustes.ia ? cardMemoria() + cardFalar() + cardUso() : '')
        + (l.some(ehTV) ? cardTMDB() : '') + (l.includes('jogo') ? cardIGDB() : '') + (l.includes('livro') ? cardGB() : '') + cardsLojas() + cardSensores();
    if (semAcento(bq('config')) || S.cfgTodas) {  // 0.23.0: procurando, os cartões de todas as abas (0.26.0: e no Abrir tudo e no Fechar tudo)
      const tudo = cardCorrerIA() + cardIA() + (S.e.ajustes.ia ? cardMemoria() + cardFalar() + cardUso() : '') + (l.some(ehTV) ? cardTMDB() : '')
        + (l.includes('jogo') ? cardIGDB() : '') + (l.includes('livro') ? cardGB() : '') + cardsLojas() + cardSensores() + abaDados() + abaAparencia() + abaOpcoes();
      return topo('Configurações', 'Mais') + campoBusca('config', 'Procurar nas configurações', DOBRAR_TUDO) + `<div class="cfg-grade">${tudo}</div>`;
    }
    return topo('Configurações', 'Mais') + campoBusca('config', 'Procurar nas configurações', DOBRAR_TUDO) + abas + `<div class="cfg-grade">${corpo}</div>`;
  }
  /* 0.47.0 (o dono: "amei a ideia de duas colunas nas config. faz em TODOS os apps na config."): no computador, os cartões de
     cada aba das Configurações em duas colunas. 0.47.1 (o dono: "deixar os cards sempre alinhados igual fizemos no ronda…
     eles sempre 'encerram' junto"): sem o mosaico, em linhas de dois (o CSS: os dois de uma linha com a altura do maior);
     aqui só o .mos-um: o cartão que a busca deixou sozinho usa a largura toda. No celular, um embaixo do outro. */
  // 0.74.0: também o que sobra sozinho na última linha (ou antes do Uso da IA, que já usa a largura toda): o .cfg-so
  function mosaico() {
    document.querySelectorAll('#app .cfg-grade').forEach(g => {
      const v = [...g.children].filter(c => !c.hidden);
      g.classList.toggle('mos-um', v.length < 2);
      let meia = null;  // o cartão à espera do par
      const so = c => c && c.classList.add('cfg-so');
      const toda = c => c.id === 'uso-ia' || c.id === 'streamings' || (c.id === 'novidades' && !!c.querySelector('.escolhas.cada'));  // 0.85.0: ligadas, as sete escolhas não cabem em meia tela
      v.forEach(c => {
        c.classList.remove('cfg-so');
        if (toda(c)) { so(meia); so(c); meia = null; } else meia = meia ? null : c;
      });
      so(meia);
    });
  }
  const GITHUB = 'https://github.com/diegozapella63';
  const O_QUE_E = 'Filmes, séries, jogos e livros da casa.';  // 0.74.0: a mesma linha no Mais e no Sobre
  const PRODUTOS = [
    ['CronologIA', 'cronologia-ha', 'calendar-days', 'Agenda da família, remédios, rotinas e placar.'],
    ['ResolvIA', 'resolvia-ha', 'list-checks', 'Listas de tarefas com prazos, pontos e repetição.'],
    ['GerencIA', 'gerencia-ha', 'wallet', 'Finanças da casa: caixa, cartões e investimentos.'],
    ['InventarIA', 'inventario-ha', 'package', 'Inventário da casa: cômodos, itens e valores.'],
    ['EconomIA', 'economia-ha', 'receipt', 'Lista de compras com o melhor preço perto de casa.'],
    ['MemorIA', 'memoria-ha', 'book-open', 'Cadernos de anotação que abrem na hora certa.'],
    ['OdisseIA', 'OdisseIA', 'play', O_QUE_E],
    ['CorrerIA', 'CorrerIA-ha', 'chat', 'Pergunte e peça a qualquer app, na Conversa ou no WhatsApp.'],
  ];
  const marcaNome = n => `<span class="sb-wm">${n.slice(0, -2)}<span>${n.slice(-2)}</span></span>`;
  /* 0.87.0 (o dono, com as notas da versão dentro do app: "importante… isso vale para todos os apps?"): o Novidades da versão, logo abaixo
     do cartão da CorrerIA Code: o que o CHANGELOG.md diz da que está rodando (o novidades.py) e, numa linha que dobra, das de antes */
  function carregarVersoes() {
    if (S.versoes) return;
    S.versoes = [];
    api.get('novidades/versao').then(r => { S.versoes = r.versoes; render(); }, () => { S.versoes = null; });
  }
  // «**Nome**: o que mudou», com o nome em negrito; um ** sem par sai como veio
  const negrito = t => { const p = esc(t).split('**'); return p.length % 2 ? p.map((x, i) => i % 2 ? `<b>${x}</b>` : x).join('') : esc(t); };
  const versaoHtml = v => `<h3 class="versao-n">Versão ${esc(v.versao)}</h3><ul class="versao-l">${v.itens.map(t => `<li>${negrito(t)}</li>`).join('')}</ul>`;
  function cardVersao() {
    carregarVersoes();
    const [esta, ...antes] = S.versoes || [], ab = !!S.versoesAbertas;
    return !esta ? '' : card('versao', 'megaphone', 'Novidades da versão', versaoHtml(esta) + (!antes.length ? '' : `<div class="agrupar versoes-antes${ab ? '' : ' fechado'}">
        <button type="button" class="agrupar-l" id="versoes-l" tabindex="-1" data-a="versoes-dobra" aria-expanded="${ab}">${ic('archive-restore', 'ic-s')}<span>Versões anteriores</span>${ic('chev', 'ic-s seta')}</button>
        ${ab ? `<div class="versoes">${antes.map(versaoHtml).join('')}</div>` : ''}</div>`));
  }
  function telaSobre() {
    return topo('Sobre', 'Mais') + `<div class="dobrar-linha"><button type="button" class="dobrar-tudo" data-cabecas=".card > .rot" data-escopo="#app" data-min="1" hidden></button></div>
      <div class="sobre-topo"><span class="sb-raio" aria-hidden="true">${ic('zap')}</span>
        <h2 class="sb-nome">Correr<span>IA</span> Code</h2><p class="sb-oque">desenvolvimento de softwares</p><p class="sb-lema">Feito na correria, rodado pela IA.</p></div>
      ${cardVersao()}
      ${card('porque', 'hourglass', 'Por que CorrerIA?', '<p class="sb-txt">Porque eu sou um programador sem tempo: vivo na correria. Então eu uso a IA para rodar tudo isso aqui. Ela escreve, testa e publica; eu dou as ideias e reclamo dos botões tortos.</p>')}
      ${card('apps', 'layers', 'Os apps', `<ul class="sb-apps" aria-label="Os apps">${PRODUTOS.map(([n, repo, i, txt]) => `<li><a class="sb-app" href="${GITHUB}/${repo}" target="_blank" rel="noopener">
        <span class="rot-ic" aria-hidden="true">${ic(i)}</span><span class="mb"><b>${marcaNome(n)}${repo === 'OdisseIA' ? `<em class="sb-aqui">Este app · v${esc(S.e.versao)}</em>` : ''}</b><span>${txt}</span></span>${ic('external-link', 'sb-ext')}</a></li>`).join('')}</ul>`)}
      <a class="btn pri sb-github" href="${GITHUB}" target="_blank" rel="noopener">${ic('external-link', 'ic-s')}Meu GitHub</a>`;
  }

  /* ---------- as janelas: Adicionar e o título aberto */
  // 0.2.0 (o dono: "pensa num processo bem legal para ficar bonito e prático"): o Adicionar abre nas listas prontas do
  // TMDB (Em alta, Mais populares, Mais bem avaliados, Estreias) e mostra as capas em grade; em cada capa, Quero ver (o
  // marcador) e Já vi (o visto, que numa série marca até o último episódio que saiu), sem sair da janela. Tocar na capa
  // abre o título (e, fora da lista, põe como Quero ver); uma coleção abre os filmes dela.
  const LISTAS = [['alta', 'Em alta', 'zap'], ['populares', 'Mais populares', 'users'], ['avaliados', 'Mais bem avaliados', 'star'], ['colecoes', 'Coleções', 'layers'], ['estreias', 'Estreias', 'calendar']];
  const LISTAS_JOGO = { populares: 'Mais jogados', estreias: 'Lançamentos' };
  // as Coleções com os filmes (fora de Séries e de Jogos) ou com os jogos (em Tudo e em Jogos)
  const listas = () => {
    const t = S.add.tipo, l = ligados();
    return LISTAS.filter(([k]) => k !== 'colecoes' || (l.includes('filme') && (t === '' || t === 'filme')) || (l.includes('jogo') && (t === '' || t === 'jogo')))
      .map(([k, n, i]) => [k, t === 'jogo' && LISTAS_JOGO[k] || n, i]);
  };
  function cartaz(r, i, o) {
    // o que ainda não saiu (um filme da coleção, uma estreia futura) não tem o Já vi
    const col = r.tipo === 'colecao' || r.tipo === 'colecao_jogos', sit = r.situacao && [sitN(r.tipo, r.situacao), SIT[r.situacao][1]], saiu = r.saiu !== false && !(r.data && r.data > hojeISO());
    const jg = ehJogo(r), lv = r.tipo === 'livro', quer = lv ? 'Quero ler' : jg ? 'Quero jogar' : 'Quero ver', vi = lv ? 'Já li' : jg ? 'Já joguei' : 'Já vi';
    const img = r.capa ? `<img src="api/img/${lv ? `ol_M/${esc(r.capa)}.jpg` : jg ? `t_cover_big/${esc(r.capa)}.jpg` : 'w185' + esc(r.capa)}" data-ic="${TIPO[r.tipo][1]}" alt="" width="120" height="180" loading="lazy" decoding="async">` : `<span class="cz-sem">${ic(TIPO[r.tipo][1])}</span>`;
    const meta = [r.ano, col ? 'Coleção' : lv && (r.autores || []).length ? r.autores[0] : TIPO[r.tipo][0], saiu ? '' : (r.data ? 'sai em ' + new Date(r.data + 'T12:00:00').toLocaleDateString('pt-BR') : 'sem data')].filter(Boolean).join(' · ');
    return `<li class="cz${r.situacao === 'visto' ? ' feito' : ''}"><div class="cz-quadro"><button class="cz-capa" data-a="cz-abrir" data-o="${o}" data-i="${i}" aria-label="${esc(r.nome)}">${img}
        ${sit ? `<span class="cz-sit">${ic(sit[1], 'ic-s')}${sit[0]}</span>` : col ? `<span class="cz-sit">${ic('layers', 'ic-s')}Coleção</span>` : ''}</button>
      ${col ? `<span class="cz-acoes">${r.situacao ? '' : `<button class="cz-bt" data-a="cz-col-todos" data-v="quero" data-o="${o}" data-i="${i}" aria-label="${quer} todos de ${esc(r.nome)}">${ic('bookmark', 'ic-s')}</button>`}
        ${r.situacao === 'visto' || !guarda() ? '' : `<button class="cz-bt vi" data-a="cz-col-todos" data-v="visto" data-o="${o}" data-i="${i}" aria-label="${vi} todos de ${esc(r.nome)}">${ic('check', 'ic-s')}</button>`}</span>`
      : `<span class="cz-acoes">${r.ja && r.situacao !== 'quero' ? '' : `<button class="cz-bt" data-a="cz-quero" data-o="${o}" data-i="${i}" aria-pressed="${!!r.ja}" aria-label="${r.ja ? `Tirar do ${quer}: ${esc(r.nome)}` : `${quer} ${esc(r.nome)}`}">${ic('bookmark', 'ic-s')}</button>`}
        ${r.situacao === 'visto' || !saiu || !guarda() ? '' : `<button class="cz-bt vi" data-a="cz-visto" data-o="${o}" data-i="${i}" aria-label="${vi} ${esc(r.nome)}">${ic('check', 'ic-s')}</button>`}</span>`}</div>
      <b class="cz-nome">${esc(r.nome)}</b><small>${esc(meta)}</small>
      ${(r.tipo === 'filme' || r.tipo === 'jogo') && r.colecao && o !== 'col' ? `<button class="cz-col" data-a="cz-colecao" data-id="${r.colecao.id}"${jg ? ' data-j="1"' : ''}>${ic('layers', 'ic-s')}Coleção</button>` : ''}
      ${o === 'col' && r.ja && S.e.titulos.some(t => t.id === r.ja) ? tagCatToque(catDe(S.e.titulos.find(t => t.id === r.ja)), r.ja) : ''}</li>`;
  }
  // data-resultados: a seta para baixo na busca vai para as capas (o teclas.js)
  const grade = (rs, o) => `<ul class="cartazes"${o === 'busca' ? ' data-resultados' : ''}>${rs.map((r, i) => cartaz(r, i, o)).join('')}</ul>`;
  // 0.74.0: uma fonte não respondeu e as outras sim: o que falta, em vez de um «Nada com esse nome» que não é verdade
  const falhasAdd = fs => !(fs || []).length ? '' : `<div class="add-msg">${fs.map(f => `<p class="lead">${esc(f)}</p>`).join('')}<div class="acoes"><button class="btn out" data-a="add-de-novo">${ic('refresh', 'ic-s')}Tentar de novo</button></div></div>`;
  function folhaAdicionar() {
    const a = S.add, l = ligados();
    if (a.tipo && !l.includes(a.tipo)) a.tipo = '';
    const semChave = !temFonte(a.tipo), busca = a.q.trim().length >= 2;
    // 0.44.0 (o dono, com o print do Caixa do GerencIA: "são abas, deveria estar no padrão de abas igual das configs. Vale
    // para todos os apps"): o tipo do Adicionar em abas, as mesmas das Configurações e do Concluídos
    const seg = l.length > 1 ? barraAbas([['', 'Tudo', 'layers'], ...l.map(k => [k, NOMES[k], (TIPO[k] && TIPO[k][1]) || 'layers'])].map(([v, n, i]) => `<button role="tab" aria-selected="${a.tipo === v}" class="${a.tipo === v ? 'on' : ''}" data-a="add-tipo" data-v="${v}">${ic(i, 'ic-s')}<span>${n}</span></button>`).join(''), 'add-abas', 'O que adicionar') : '';
    let res = '';
    // 0.72.0 (o dono: "senti falta no odisseia no f2 ele ter a opção de colar mensagem, ler com IA"): com a IA ligada, o
    // Colar mensagem e o Ler com IA (a foto) em cima das listas; o que a IA achou aparece em capas, como a busca
    const comIA = iaOn() && !semChave && !busca;
    /* 0.78.0 (o dono, com o print desta janela: "e se eu quiser adicionar simplesmente escrevendo as infos ao invés de improtar de apis?"): o Escrever à
       mão, ao lado dos dois da IA, embaixo do que a busca achou e quando falta a conta */
    const aMao = `<button class="btn out" data-a="add-mao">${ic('nota', 'ic-s')}Escrever à mão</button>`;
    const botoesIA = comIA ? `<div class="acoes add-ia tres"><button class="btn out" data-a="add-colar"${a.lendo ? ' disabled' : ''}>${ic('clipboard-paste', 'ic-s')}Colar mensagem</button><button class="btn out" data-a="add-ler"${a.lendo ? ' disabled' : ''}>${ic('scan-text', 'ic-s')}Ler com IA</button>${aMao}</div><input type="file" id="add-ler-foto" accept="image/*" hidden>` : `<div class="acoes add-ia">${aMao}</div>`;
    const faltaJogo = a.tipo === 'jogo' || (!a.tipo && !l.some(ehTV));
    // 0.74.0: sem a chave do TMDB e a conta do IGDB, em Tudo só os livros têm de onde vir
    const soLivro = a.tipo === 'livro' || (l.length === 1 && l[0] === 'livro') || (!a.tipo && l.includes('livro') && !l.some(k => k !== 'livro' && temFonte(k)));
    if (semChave) res = `<p class="lead add-msg">${faltaJogo ? 'Falta a conta do IGDB.' : 'Falta a chave do TMDB.'}</p><div class="acoes"><button class="btn pri" data-a="ir-config" data-v="integracoes">${ic('key', 'ic-s')}${faltaJogo ? 'Conectar a conta' : 'Pôr a chave'}</button>${aMao}</div>`;
    else if (busca) {
      if (a.erro) res = `<div class="add-msg">${deNovo(a.erro, 'add-de-novo')}</div>`;
      else if (!a.res) res = '<p class="vazio add-msg">Procurando…</p>';
      else {
        res = a.res.length ? grade(a.res, 'busca') + `<div class="acoes mais-pe">${aMao}</div>` : (a.falhas || []).length ? '' : `<div class="add-msg"><p class="lead">Nada com esse nome. ${soLivro ? 'Tente outra palavra' : 'Tente o nome original'}.</p><div class="acoes dois"><button class="btn out" data-a="add-limpar">${ic('x', 'ic-s')}Limpar</button>${aMao}</div></div>`;
        res += falhasAdd(a.falhas);
      }
    } else if (comIA && (a.lendo || a.lidos)) {
      const L = a.lidos;
      res = botoesIA + (a.lendo ? `<p class="vazio add-msg">${a.lendo === 'foto' ? 'Lendo a foto…' : 'Lendo a mensagem…'}</p>`
        : `<p class="${L.res.length ? 'lead' : 'vazio'} add-msg add-lidos">${L.res.length ? `Achei ${L.res.length === 1 ? '1 título' : L.res.length + ' títulos'}` : 'Nenhum título achado'} ${L.de === 'foto' ? 'na foto' : 'na mensagem'}.</p>${L.res.length ? grade(L.res, 'lidos') : ''}
          ${L.nao.length ? `<p class="lead add-msg">Não achei: ${esc(L.nao.join(', '))}. Procure pelo nome.</p>` : ''}
          <div class="acoes mais-pe"><button class="btn out" data-a="add-lidos-x">${ic('list', 'ic-s')}Ver as listas prontas</button></div>`);
    } else if (soLivro) {
      // os livros não têm listas prontas: o nome, o autor ou o código de barras (o ISBN)
      // 0.50.0: sem https não há câmera ao vivo: a foto do código (a câmera do celular abre do mesmo jeito) ou o número.
      // 0.78.0 (o dono: "pode tirar essa info"): sem o texto da câmera
      const aoVivo = camPode();
      res = botoesIA + `
        <div class="acoes add-cod${aoVivo ? ' dois' : ''}">${aoVivo ? `<button class="btn out" data-a="add-foto">${ic('image', 'ic-s')}Foto do código</button><button class="btn pri" data-a="add-codigo">${ic('camera', 'ic-s')}Ler código de barras</button>` : `<button class="btn pri" data-a="add-foto">${ic('camera', 'ic-s')}Foto do código</button>`}</div>
        <input type="file" id="cod-foto" accept="image/*" capture="environment" hidden>
        <p class="credito">Dados do ${site('https://books.google.com', 'Google Books')}, da ${site('https://brasilapi.com.br', 'BrasilAPI')} e da ${site('https://openlibrary.org', 'Open Library')}.</p>`;
    } else {
      const L = a.listas[a.lista + ':' + a.tipo];
      if (!listas().some(([k]) => k === a.lista)) a.lista = 'alta';
      // a auditoria UX de 9/12 (o PADROES.md, «Escolhas em botões»): as listas prontas são uma escolha, botões com a borda de
      // 50 px numa grade que quebra a linha (eram pílulas pretas de 40 px cortadas na borda), a marcada na cor do app
      // 0.75.0: os botões de escolha dos filtros (o .fg-ops), até a borda também na última linha
      res = botoesIA + `<div class="fg"><div class="fg-ops listas-prontas" role="radiogroup" aria-label="Listas prontas">${listas().map(([k, n, i]) => `<button class="f-chip${a.lista === k ? ' on' : ''}" role="radio" aria-checked="${a.lista === k}" data-a="add-lista" data-v="${k}">${ic(i, 'ic-s')}<span>${n}</span></button>`).join('')}</div></div>`;
      if (!L || (!L.itens.length && L.carregando)) res += '<p class="vazio add-msg">Abrindo…</p>';
      else if (L.erro && !L.itens.length) res += `<div class="add-msg">${deNovo(L.erro, 'add-de-novo')}</div>`;
      else res += grade(L.itens, 'lista') + falhasAdd(L.falhas) + (L.erro ? `<p class="lead add-msg">${esc(L.erro)}</p>` : '') + (L.mais ? `<div class="acoes mais-pe"><button class="btn out" data-a="add-mais"${L.carregando ? ' disabled' : ''}>${ic('plus', 'ic-s')}Mostrar mais</button></div>` : '');
      if (!L) carregarLista();
    }
    return { titulo: 'Adicionar', icone: 'plus', alta: true, corpo: `<label class="busca add-busca">${ic('search')}<input id="add-q" type="search" placeholder="Procurar" aria-label="${procurarPor(a.tipo)}" value="${esc(a.q)}" enterkeyhint="search" autocomplete="off"${semChave ? ' disabled' : ''}>${a.q ? `<button class="limpar" data-a="add-limpar" aria-label="Limpar">${ic('x', 'ic-s')}</button>` : ''}</label>
      ${seg}${res}` };
  }
  // 0.72.0: o Colar mensagem abre por cima do Adicionar (o Voltar volta a ele); o Ler com IA manda o texto
  function folhaColar() {
    return { titulo: 'Colar mensagem', icone: 'clipboard-paste', corpo: `<p class="lead">Cole uma mensagem com filmes, séries, jogos ou livros. A IA acha os títulos.</p>
      <textarea id="add-colar-txt" class="inp" rows="7" placeholder="Cole aqui a mensagem" aria-label="Mensagem">${esc(S.add.colar || '')}</textarea>`,
      pe: `<button class="btn pri" data-a="add-colar-ler">${ic('scan-text', 'ic-s')}Ler com IA</button>` };
  }
  async function lerComIA(corpo, de) {
    const a = S.add;
    a.lendo = de; a.lidos = null; render();
    try {
      const r = await api.post('ia/ler', corpo);
      if (S.add !== a) return;
      a.lidos = { de, res: r.resultados || [], nao: r.nao_achei || [] };
      if (de === 'mensagem' && a.lidos.res.length) a.colar = '';  // 0.74.0: sem achar nada, o texto fica para tentar de novo
    } catch (err) { toast(err.message); }
    if (S.add === a) { a.lendo = ''; render(); }
  }
  // 0.22.0 (o PADROES.md: "o Falar abre o «adicionar falando» do app"); 0.50.0 (o dono: "O falar do odisseia está fora do
  // padrão"; o EconomIA 1.107.0 e o ResolvIA): o Falar abre a janela Falar, como nos outros apps: o microfone com o nível,
  // o tempo e só o Pronto embaixo; o X, o fundo e o Voltar fecham (gravando, o Voltar só para de gravar). O que se falou
  // abre no Adicionar, na busca, para conferir
  const tempoFala = () => { const s = Math.max(0, Math.floor((Date.now() - S.add.falaIni) / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
  function folhaFalar() {
    const fa = S.add.fala, ouvindo = fa === 'ouvindo';
    const estado = fa === 'abrindo' ? 'Abrindo o microfone…' : ouvindo ? 'Ouvindo…' : fa === 'entendendo' ? 'Entendendo…' : 'Toque no microfone e fale';
    const dica = ouvindo ? 'Diga o nome do filme, da série, do jogo ou do livro e toque em Pronto.' : fa === 'entendendo' ? 'O que você falou abre no Adicionar, para conferir.' : '';
    return { titulo: 'Falar', icone: 'mic', corpo: `<div class="voz${ouvindo ? ' on' : ''}"><button type="button" class="voz-mic" id="voz-mic" data-a="voz-mic" aria-label="${ouvindo ? 'Pronto: buscar o que falei' : 'Começar a falar'}"${fa === 'abrindo' || fa === 'entendendo' ? ' disabled' : ''}><span class="voz-anel" aria-hidden="true"></span>${ic('mic')}</button>
      <p class="voz-estado" aria-live="polite">${estado}</p><p class="voz-tempo" id="voz-tempo">${ouvindo ? tempoFala() : ''}</p>${dica ? `<p class="voz-dica">${dica}</p>` : ''}</div>`,
      pe: `<button class="btn pri" id="voz-pronto" data-a="voz-pronto"${ouvindo ? '' : ' disabled'}>${ic('check', 'ic-s')}Pronto</button>` };
  }
  function abrirFalar() {
    S.add = { q: '', tipo: tipoDaTela(), res: null, erro: '', buscando: false, lista: guardada('odisseia-lista') || 'alta', listas: {}, fala: '' };
    abrirFolha({ tipo: 'falar' });
    falarAdicionar();
  }
  // 0.50.0 (o dono: "Mesma coisa do plataforma"): onde a casa joga ou assiste, uma das do título (os Gráficos contam por
  // ela, nunca por todas onde ele saiu; sem escolher, a única que houver); tocar de novo tira
  function escolhasOnde(t) {
    const jg = t.tipo === 'jogo', o = t.onde || {};
    const ops = jg ? (t.plataformas || []) : [...new Set([...(o.assinatura || []), ...(o.gratis || [])])];
    if (ops.length < 2) return '';
    return `<p class="onde-dica">${jg ? 'Onde a casa joga' : 'Onde a casa assiste'}: toque para marcar.</p><div class="escolhas">${ops.map(p => `<button class="escolha${t.plataforma === p ? ' on' : ''}" data-a="plataforma" data-v="${esc(p)}" aria-pressed="${t.plataforma === p}">${ic(t.plataforma === p ? 'check' : jg ? 'gamepad' : 'tv', 'ic-s')}${esc(p)}</button>`).join('')}</div>`;
  }
  // Sem categoria e as da casa. 0.78.0 (o dono, com o print da ficha: "atirar esse botão da categoria daqui"): sem o Nova; a categoria nasce em Mais ›
  // Categorias, e sem nenhuma o campo não aparece
  function campoCategoria(t) {
    const cats = S.e.categorias[t.tipo] || [], semC = !cats.some(c => c.id === t.categoria);
    return !cats.length ? '' : `<div class="campo">${lbl('tag', 'Categoria')}<div class="escolhas"><button class="escolha${semC ? ' on' : ''}" data-a="cat" data-v="">${ic('x', 'ic-s')}Sem categoria</button>${cats.map(c => pickCat('cat', c, t.categoria === c.id)).join('')}</div></div>`;
  }
  /* 0.85.0 (a ideia OD-R03): O que ver hoje, no Quero ver do Agora: sorteia um filme ou uma série que ninguém começou e que já estreou,
     para quem vai ver (de início, quem está em casa) e o tempo que há. O que está numa assinatura ou de graça tem o triplo da chance */
  const estreou = t => t.tipo === 'filme' ? !(t.data > hojeISO()) : !!t.ultimo || !(t.proximo && t.proximo.data > hojeISO());
  const epMin = t => (t.ultimo || {}).min || (t.proximo || {}).min || 0;
  const temOnde = t => [...((t.onde || {}).assinatura || []), ...((t.onde || {}).gratis || [])];
  const cabe = (t, min) => !min || (t.tipo === 'filme' ? t.duracao > 0 && t.duracao <= min : (epMin(t) || 60) <= min);
  const SORTE_MIN = 10, SORTE_MAX = 600, sorteVale = x => +x >= SORTE_MIN && +x <= SORTE_MAX;
  function sorteaveis() {
    return sorteaveisEm(S.sorte).filter(t => !temStream() || nosDaCasa(t).length);
  }
  const sorteaveisEm = ({ quem, min, ate }) => S.e.titulos.filter(t => ehTV(t.tipo) && quieto(t) && estreou(t) && cabe(t, min) && (!ate || ateIdade(t, ate)) && (!t.quem.length || quem.every(p => t.quem.includes(p))));
  function sortear() {
    const o = S.sorte, ts = sorteaveis();
    if (ts.every(t => o.ja.includes(t.id))) o.ja = ts.length > 1 ? [o.id] : [];  // já passaram todos: começa de novo, sem repetir o da tela
    const bilhetes = ts.filter(t => !o.ja.includes(t.id)).flatMap(t => t.plataforma || temOnde(t).length ? [t, t, t] : [t]);
    o.id = bilhetes.length ? bilhetes[Math.floor(Math.random() * bilhetes.length)].id : '';
    if (o.id) o.ja.push(o.id);
  }
  // mudou o tempo ou quem vai ver: o da tela fica, se ainda serve
  const sorteMudou = () => { if (!sorteaveis().some(t => t.id === S.sorte.id)) sortear(); render(); };
  function folhaSorteio() {
    const o = S.sorte, a = S.e.ajustes, ts = sorteaveis(), t = ts.find(x => x.id === o.id);
    const bt = (v, nome, icone, on) => `<button type="button" class="escolha${on ? ' on' : ''}" data-a="sorte-tempo" data-v="${v}" aria-pressed="${on}">${ic(icone, 'ic-s')}${nome}</button>`;
    const aluga = t && !temOnde(t).length && ((t.onde || {}).alugar || []).length ? 'Para alugar: ' + t.onde.alugar.join(', ') : '', nos = t && temStream() ? nosDaCasa(t) : [];
    const onde = t && (nos.length ? (nos.includes(t.plataforma) ? t.plataforma : nos.join(', ')) : t.plataforma || temOnde(t).join(', ') || aluga);
    const fora = !t && temStream() && sorteaveisEm(o).length > 0;  // 0.88.0: há o que ver, mas em nenhum streaming da casa
    const info = t && [t.ano, TIPO[t.tipo][0], t.tipo === 'filme' ? duracao(t.duracao) : epMin(t) ? `${duracao(epMin(t))} por episódio` : ''].filter(Boolean).join(' · ');
    const erro = o.outro && !!o.txt && !sorteVale(o.txt), idades = temIdade(), mude = ['o tempo', idades && 'a idade', a.quem && 'quem vai ver'].filter(Boolean);
    return { titulo: 'O que ver hoje', icone: 'dices', corpo: `${t ? `<div class="topo-tit">${capa(t, true)}<div class="info"><b class="sorte-nome">${esc(t.nome)}</b><span class="meta">${selo(t)}${esc(info)}</span>${onde ? `<span class="meta sorte-onde">${ic('tv', 'ic-s')}<span>${esc(onde)}</span></span>` : ''}
        ${t.generos.length ? `<span class="gens">${t.generos.map(g => `<span class="tag">${esc(g)}</span>`).join('')}</span>` : ''}${comLado() && t.sinopse ? `<p class="sinopse">${esc(t.sinopse)}</p>` : ''}</div></div>`
      : `<p class="vazio">${fora ? 'Nada do Quero ver está nos streamings da casa com essas escolhas.' : 'Nada no Quero ver com essas escolhas.'} Mude ${mude.length > 1 ? mude.slice(0, -1).join(', ') + ' ou ' + mude[mude.length - 1] : mude[0]}.</p>`}
      ${a.quem && S.e.pessoas.length ? `<div class="campo">${lbl('users', 'Quem')}<div class="escolhas" role="group" aria-label="Quem">${S.e.pessoas.map(p => pickPessoa('sorte-quem', p, o.quem.includes(p.id), ` aria-pressed="${o.quem.includes(p.id)}"`)).join('')}</div></div>` : ''}
      <div class="campo">${lbl('hourglass', 'Tempo')}<div class="escolhas" role="group" aria-label="Tempo">${bt(0, 'Qualquer', 'clock', !o.outro && !o.min)}${bt(90, 'Até 1h30', 'hourglass', !o.outro && o.min === 90)}${bt(120, 'Até 2h', 'hourglass', !o.outro && o.min === 120)}${bt('outro', 'Outro', 'nota', o.outro)}</div>${!o.outro ? '' : `
        <div class="pag-sel"><span aria-hidden="true">Até</span><input class="inp" id="sorte-min" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="3" autocomplete="off" enterkeyhint="done" value="${esc(o.txt)}" placeholder="45" aria-label="Até quantos minutos" aria-describedby="sorte-erro"${erro ? ' aria-invalid="true"' : ''}><span aria-hidden="true">minutos</span></div>
        <p class="status erro" id="sorte-erro" role="alert"${erro ? '' : ' hidden'}>De ${SORTE_MIN} a ${SORTE_MAX} minutos.</p>`}</div>${!idades ? '' : `
      <div class="campo">${lbl('baby', 'Idade')}<div class="escolhas" role="group" aria-label="Idade">${[['', 'Todas', ic('layers', 'ic-s')], ...opsIdade()].map(([v, n, i]) => `<button type="button" class="escolha${o.ate === v ? ' on' : ''}" data-a="sorte-ate" data-v="${v}" aria-pressed="${o.ate === v}">${i}${n}</button>`).join('')}</div></div>`}`,
      pe: t ? `<button class="btn out" data-a="abrir-sorteado" data-id="${t.id}">${ic(TIPO[t.tipo][1], 'ic-s')}Ver a ficha</button>${ts.length > 1 ? `<button class="btn pri" data-a="sorte-outro">${ic('dices', 'ic-s')}Sortear outro</button>` : ''}`
        : fora ? `<button class="btn out" data-a="ir-config" data-v="opcoes">${ic('tv', 'ic-s')}Streamings da casa</button>` : '' };
  }
  // 0.5.0 (o dono: "colocar a categoria em cada linha ali"): o toque na categoria de uma linha (ou no Sem categoria) abre só a
  // escolha dela; escolhida, a janela fecha
  function folhaCatTitulo(t) {
    return { titulo: t.nome, icone: 'tag', corpo: campoCategoria(t) };
  }
  // 0.50.0: a página em que parou, com o anel do «quantos de quantos» (o quanto já foi lido). 0.74.0: o total também se muda
  // (a fonte diz o de outra edição)
  function campoPagina(t) {
    const p = t.pagina || 0, tot = t.paginas || 0;
    const a = tot ? anel({ valor: p, de: tot, parte: Math.round(100 * p / tot) + '%' }) : '';
    const fim = guarda() ? 'Chegou ao fim: marque como Lido.' : 'Chegou ao fim? A lixeira embaixo tira da lista.';  // 0.51.2: sem o Lido
    const txt = p ? `<b>${esc(paginaTxt(t))}</b>${tot ? `<small>${p >= tot ? fim : `Faltam ${plural(tot - p, 'página', 'páginas')}.`}</small>` : ''}` : '<b>Ainda não começou</b><small>Marque a página para ficar em Lendo.</small>';
    const num = (id, v, rot) => `<input class="inp" id="${id}" type="text" inputmode="numeric" pattern="[0-9]*" maxlength="5" autocomplete="off" value="${v || ''}" placeholder="0" aria-label="${rot}">`;
    return `<div class="campo" data-resumo="${esc(p ? paginaTxt(t) : 'ainda não começou')}">${lbl('book-open', 'Página', 'f-pagina')}<div class="pag-box">${a}<div class="pag-txt">${txt}</div></div>
      <div class="pag-sel">${num('f-pagina', p, 'Página em que parou')}<span>de</span>${num('f-paginas', tot, 'Quantas páginas tem o livro')}
      <button class="btn pri" data-a="pagina">${ic('check', 'ic-s')}Marcar a página</button></div></div>`;
  }
  /* 0.74.0 (a revisão final): a nota só vale como salva depois da resposta do servidor. Até lá, o que se escreveu fica em NOTAS (e
     no aparelho): volta ao campo quando a ficha abre, e vai ao sair do campo, ao fechar a ficha e quando a conexão volta. antes: a
     nota como estava quando a pessoa começou (duas pessoas escrevendo ao mesmo tempo: o servidor fica com os dois textos) */
  const MAX_NOTAS = 2000;
  const NOTAS = lerJSON('odisseia-notas', {});
  const guardarNotas = () => guardar('odisseia-notas', JSON.stringify(Object.fromEntries(Object.entries(NOTAS).map(([k, n]) => [k, { txt: n.txt, antes: n.antes, erro: n.erro }]))));
  const cabemNotas = n => { const r = MAX_NOTAS - n; return r > 200 ? '' : r > 0 ? `${r === 1 ? 'Cabe' : 'Cabem'} mais ${plural(r, 'letra', 'letras')}.` : 'A nota chegou ao limite de 2.000 letras.'; };
  function escreverNota(t, txt) {
    const n = NOTAS[t.id] || (NOTAS[t.id] = { txt: '', antes: t.notas, erro: '' });
    n.txt = txt;
    guardarNotas();
    const c = $('#f-notas-conta');
    if (c) { c.textContent = cabemNotas(txt.length); c.hidden = !c.textContent; }
  }
  async function salvarNota(id) {
    const n = NOTAS[id], t = S.e.titulos.find(x => x.id === id);
    if (!n || n.indo) return;
    if (!t || n.txt === n.antes) { delete NOTAS[id]; guardarNotas(); return; }
    const txt = n.txt;
    n.indo = true;
    try {
      const r = await api.post('titulo', { acao: 'mudar', id, campos: { notas: txt, notas_antes: n.antes } }), ficou = r.titulo.notas;
      trocar(r.titulo);
      novaRev(r.rev);
      if (n.txt === txt) delete NOTAS[id];
      else Object.assign(n, { txt: n.txt.startsWith(txt) ? ficou + n.txt.slice(txt.length) : n.txt, antes: ficou, erro: '' });  // escreveu mais enquanto ia
      if (ficou !== txt) toast('Outra pessoa também escreveu nesta nota. Ficaram os dois textos.');
    } catch (err) { n.erro = err.message; }
    n.indo = false;
    guardarNotas();
    render();
  }
  // as que ficaram por salvar, menos a do campo em que a pessoa escreve agora
  function salvarNotas() {
    const a = document.activeElement, agora = a && a.id === 'f-notas' && S.folha ? S.folha.id : '';
    Object.keys(NOTAS).filter(id => id !== agora).forEach(salvarNota);
  }
  function campoNotas(t) {
    const n = NOTAS[t.id], txt = n ? n.txt : t.notas, conta = cabemNotas(txt.length);
    return `<div class="campo">${lbl('nota', 'Notas', 'f-notas')}<textarea class="inp" id="f-notas" rows="3" maxlength="${MAX_NOTAS}" placeholder="${ehTV(t.tipo) ? 'O que a casa achou, quem indicou…' : 'Onde parou, o que achou…'}">${esc(txt)}</textarea>
      <p class="ajuda" id="f-notas-conta" aria-live="polite"${conta ? '' : ' hidden'}>${conta}</p>
      ${n && n.erro ? `<div class="nota-falta" role="status"><p>A nota não foi salva. ${esc(curta(n.erro))}</p><button class="btn out" data-a="nota-salvar" data-id="${t.id}">${ic('refresh', 'ic-s')}Tentar de novo</button></div>` : ''}</div>`;
  }
  // 0.74.0: um toque duplo no «Vi o episódio» marcava dois: o botão espera a resposta e mais 0,8 s (o aria-disabled, que não
  // tira o foco do teclado)
  const VENDO = new Set();
  const espera = id => VENDO.has(id) ? ' aria-disabled="true"' : '';
  // as situações de um título, na ficha e na linha de Mídias, e a de agora
  const sitsDe = t => (t.tipo === 'livro' ? [['quero', 'Quero ler', 'bookmark'], ['lendo', 'Lendo', 'book-open'], ['visto', 'Lido', 'visto']]
    : t.tipo === 'jogo' ? [['quero', 'Quero jogar', 'bookmark'], ['jogando', 'Jogando', 'play'], ['acompanhando', 'Acompanhando', 'sparkles'], ['visto', 'Jogado', 'visto']]
      : Object.entries(SIT).map(([k, [, i]]) => [k, sitN(t.tipo, k), i])).filter(([k]) => k !== 'visto' || guarda());
  const sitAgora = t => lendoLivro(t) ? 'lendo' : jogandoJogo(t) ? 'jogando' : acompanhandoJogo(t) ? 'acompanhando' : t.situacao;
  function campoSituacao(t) {
    const sits = sitsDe(t), on = sitAgora(t);
    return sits.length < 2 ? '' : `<div class="campo">${lbl('bookmark', guarda() ? 'Situação' : 'Andamento')}<div class="escolhas">${sits.map(([k, n, i]) => `<button class="escolha${on === k ? ' on' : ''}" data-a="sit" data-v="${k}">${ic(i, 'ic-s')}${n}</button>`).join('')}</div></div>`;
  }
  /* 0.78.0 (o dono, com o print de Mídias: "na aba midias as opções de Jogando, Quero Jogar, concluido e Acompanhar"): no fim da linha, a situação de
     agora num botão, que abre a escolha das outras (a janela da categoria); a série segue com o próximo episódio. No celular, só o ícone */
  function sitToque(t, naCapa) {
    const s = t.tipo === 'serie' ? [] : sitsDe(t), on = s.find(([k]) => k === sitAgora(t));
    return s.length < 2 || !on ? '' : `<button class="${naCapa ? 'cz-bt' : 'mais1 sit-toque'}" data-a="sit-rapida" data-id="${t.id}" aria-haspopup="dialog" aria-label="${on[1]}: ${esc(t.nome)}. Mudar" title="${on[1]}">${ic(on[2], 'ic-s')}${naCapa ? '' : `<span>${on[1]}</span>`}</button>`;
  }
  // 0.84.0 (a ideia OD-R41): a data em que viu, jogou ou leu: o botão com ela abre o mês embaixo
  const campoVisto = (tipo, v) => `<div class="campo" data-resumo="${v ? dataBR(v) : 'sem a data'}">${lbl('calendar', sitN(tipo, 'visto') + ' em')}<div class="escolhas"><button type="button" class="escolha" id="visto-data" data-a="visto-data" data-v="${esc(String(v || hojeISO()).slice(0, 10))}" aria-expanded="${!!S.cal}">${ic('calendar', 'ic-s')}${v ? dataBR(v) : 'Escolher a data'}</button></div>${S.cal ? mesG(S.cal) : ''}</div>`;
  const folhaSitTitulo = t => ({ titulo: t.nome, icone: ICONE_TIPO[t.tipo], corpo: campoSituacao(t) });
  // 0.86.0: de quem é o Parou em da ficha: a pessoa tocada, a que está na tela ou a primeira de Quem
  const deQuem = t => { const c = cadaUm(t); return [S.folha.p, S.e.eu].find(p => c.includes(p)) || c[0]; };
  function folhaTitulo(t) {
    const e = S.e, cada = cadaUm(t), de = deQuem(t), em = parou(t, de), pode = podeProximo(t, de), lado = comLado();
    const jg = t.tipo === 'jogo', lv = t.tipo === 'livro';
    const info = [t.ano, TIPO[t.tipo][0], lv && t.paginas ? plural(t.paginas, 'página', 'páginas') : t.tipo === 'filme' ? duracao(t.duracao) : t.tipo === 'serie' ? (t.temporadas.length ? plural(t.temporadas.length, 'temporada', 'temporadas') : '') : '',
      t.tipo === 'serie' && t.fim ? 'terminou' : '', t.tipo !== 'serie' && t.data && t.data >= hojeISO() ? 'sai ' + saiEm(t.data) : ''].filter(Boolean).join(' · ');
    const h = `<div class="topo-tit">${capa(t, true)}<div class="info">${t.original && t.original !== t.nome ? `<span class="orig">${esc(t.original)}</span>` : ''}<span class="meta">${selo(t)}${esc(info)}</span>${t.idade === '' ? '<span class="meta">Sem idade indicada no Brasil</span>' : ''}
      ${t.generos.length ? `<span class="gens">${t.generos.map(g => `<span class="tag">${esc(g)}</span>`).join('')}</span>` : ''}${lado && t.sinopse ? `<p class="sinopse">${esc(t.sinopse)}</p>` : ''}</div></div>`;
    const C = {};  // os campos, pelo nome
    // 0.50.0: num livro, Quero ler, Lendo e Lido. 0.51.2 (o dono, com o print da ficha de um jogo: «Não faz sentido mostrar a
    // situação [se] eu desliguei o recurso de concluídos»): sem guardar o que foi concluído, nada de Visto, Jogado ou Lido; o
    // título só está na lista. O que anda continua: a série pelo Parou em; o livro pelo Andamento (Quero ler ou Lendo, que põe
    // a página e leva ao Lendo do Agora). No filme e no jogo só sobraria o Quero: a seção sai. Terminou: a lixeira tira da lista
    // 0.54.0: num jogo, Quero jogar, Jogando e Jogado (sem guardar o que foi concluído, o Andamento: Quero jogar e Jogando)
    C.sit = campoSituacao(t);
    if (t.situacao === 'visto') C.visto = campoVisto(t.tipo, t.visto_em);
    if (lv && t.situacao === 'quero') C.anda = campoPagina(t);
    if (t.tipo === 'serie' && t.temporadas.length) {
      const tempSel = S.tempEsc[t.id] != null ? S.tempEsc[t.id] : em.temp;
      const temp = t.temporadas.find(s => s.n === tempSel);
      const f = faltam(t, de);
      const linhas = [];
      if (em.temp) linhas.push(f ? `Faltam ${plural(f, 'episódio', 'episódios')} que já saíram.` : 'Em dia com o que já saiu.');
      if (t.proximo) linhas.push(`Próximo: ${ep(t.proximo.temp, t.proximo.ep)}, ${dia(t.proximo.data)}.`);
      C.anda = `<div class="campo">${lbl('play', 'Parou em')}<div class="ep-box">${cada.length ? `<div class="escolhas c1">${cada.map(p => { const x = parou(t, p); return pickPessoa('cada-p', { id: p, nome: nomeDe(p) }, p === de, '', ` · ${x.temp ? ep(x.temp, x.ep) : 'nenhum episódio'}`); }).join('')}</div>` : ''}<div class="ep-sel">
        <select class="inp select" id="f-temp" data-ic="tv" aria-label="Temporada"><option value="0"${tempSel ? '' : ' selected'}>Nenhum ainda</option>${t.temporadas.map(s => `<option value="${s.n}"${s.n === tempSel ? ' selected' : ''}>Temporada ${s.n}</option>`).join('')}</select>
        <select class="inp select" id="f-ep" data-ic="list" aria-label="Episódio"${temp ? '' : ' disabled'}>${temp ? (tempSel !== em.temp ? '<option value="" selected>Episódio…</option>' : '') + Array.from({ length: temp.episodios }, (_, i) => `<option value="${i + 1}"${tempSel === em.temp && em.ep === i + 1 ? ' selected' : ''}>Episódio ${i + 1}</option>`).join('') : '<option>Episódio</option>'}</select></div>
        ${linhas.length ? `<p class="ep-info">${esc(linhas.join(' '))}</p>` : ''}
        ${pode ? `<div class="acoes"><button class="btn pri" data-a="proximo" data-id="${t.id}" data-t="${pode[0]}" data-e="${pode[1]}" data-p="${esc(de || '')}"${espera(t.id)}>${ic('check', 'ic-s')}${de && de !== e.eu ? `${esc(nomeDe(de).split(' ')[0])} viu o` : 'Vi o'} ${ep(pode[0], pode[1])}</button></div>` : ''}
        ${e.ajustes.quem && t.quem.length > 1 ? `<div class="linha-sw"><div><b>${ic('users', 'ic-s')}Cada um no seu</b><span>Cada pessoa marca onde parou.</span></div>
          <button class="sw${t.cada ? ' on' : ''}" data-a="cada-um" role="switch" aria-checked="${!!t.cada}" aria-label="Cada um no seu"></button></div>` : ''}</div></div>`;
    }
    if ((t.tipo === 'filme' || jg) && t.colecao) {
      C.col = `<div class="campo" data-resumo="${esc(t.colecao.nome)}">${lbl('layers', 'Coleção')}<div class="acoes"><button class="btn out" data-a="abrir-colecao" data-id="${t.colecao.id}"${jg ? ' data-j="1"' : ''}>${ic('layers', 'ic-s')}${esc(t.colecao.nome)}</button></div></div>`;
    }
    C.cat = campoCategoria(t);
    if (e.ajustes.quem && e.pessoas.length) {
      const todos = e.pessoas.every(p => t.quem.includes(p.id));
      C.quem = `<div class="campo">${lbl('users', 'Quem')}<div class="escolhas">${e.pessoas.length > 1 ? `<button class="escolha${todos ? ' on' : ''}" data-a="quem-todos">${ic(todos ? 'check' : 'users', 'ic-s')}Todos</button>` : ''}${e.pessoas.map(p => pickPessoa('quem', p, t.quem.includes(p.id))).join('')}</div></div>`;
    }
    const daFonte = !!ref(t), credito = h => daFonte ? `
        <p class="credito">${h}</p>` : '';  // 0.78.0: o escrito à mão não tem fonte
    if (lv) {
      const fl = fonteLivro(t), autores = (t.autores || []).join(', ');
      C.onde = `<div class="campo" data-resumo="${esc(autores || 'sem o autor')}">${lbl('user', (t.autores || []).length > 1 ? 'Autores' : 'Autor')}${autores ? `<p class="sinopse">${esc(autores)}</p>` : `<p class="vazio">${daFonte ? 'A fonte não diz o autor.' : 'Sem o autor.'}</p>`}${credito(`${t.editora ? `${esc(t.editora)} · ` : ''}${t.isbn ? `ISBN ${esc(t.isbn)} · ` : ''}Dados ${fl[0]} ${t.link ? site(esc(t.link), fl[1]) : fl[1]}${t.ol_em ? `, de ${esc(dia(t.ol_em.slice(0, 10)))}` : ''}.`)}</div>`;
    } else if (jg) {
      C.onde = `<div class="campo" data-resumo="${esc(t.plataforma || (t.plataformas || []).join(', ') || 'sem as plataformas')}">${lbl('gamepad', 'Onde jogar')}${escolhasOnde(t) || ((t.plataformas || []).length ? `<dl class="onde"><div><dt>Plataformas</dt><dd>${esc(t.plataformas.join(', '))}</dd></div></dl>` : '<p class="vazio">O IGDB não diz as plataformas.</p>')}${credito(`Dados do ${t.link ? site(esc(t.link), 'IGDB') : 'IGDB'}${t.igdb_em ? `, de ${esc(dia(t.igdb_em.slice(0, 10)))}` : ''}.`)}</div>`;
    } else if (daFonte) {
      const o = t.onde || {}, partes = [['assinatura', 'Assinatura'], ['gratis', 'Grátis'], ['alugar', 'Alugar'], ['comprar', 'Comprar']].filter(([k]) => (o[k] || []).length);
      C.onde = `<div class="campo" data-resumo="${esc(t.plataforma || [...new Set(partes.flatMap(([k]) => o[k]))].join(', ') || 'nada no Brasil')}">${lbl('tv', 'Onde assistir')}${partes.length ? `<dl class="onde">${partes.map(([k, n]) => `<div><dt>${n}</dt><dd>${esc(o[k].join(', '))}</dd></div>`).join('')}</dl>` : '<p class="vazio">Nada no Brasil, pelo que a JustWatch sabe.</p>'}${escolhasOnde(t)}${credito(`Dados da ${o.link ? site(esc(o.link), 'JustWatch') : 'JustWatch'}${t.tmdb_em ? `, de ${esc(dia(t.tmdb_em.slice(0, 10)))}` : ''}.`)}</div>`;
    }
    C.nov = campoNovidades(t);  // 0.52.0: no jogo, com as Novidades dos jogos ligadas
    C.preco = campoPreco(t);  // 0.54.0: o Menor preço, num jogo em Quero jogar
    if (t.sinopse && !lado) C.sin = `<div class="campo" data-resumo="${esc(t.sinopse.slice(0, 60))}">${lbl('texto', 'Sinopse')}<p class="sinopse">${esc(t.sinopse)}</p></div>`;
    C.notas = campoNotas(t);
    // 0.74.0: no computador, a sinopse ao lado da capa e os campos em pares, lado a lado (o que fica sem par usa a linha inteira;
    // 0.78.0, o dono: "catregoria e quenm em linhas separadas");
    // no celular, um embaixo do outro, como sempre
    const pares = lado ? [...(C.visto ? [['sit', 'visto'], ['anda']] : [['sit', 'anda']]), ['cat'], ['quem'], ['col', 'onde'], ['preco', 'nov'], ['notas']] : [['sit'], ['visto'], ['anda'], ['col'], ['cat'], ['quem'], ['onde'], ['nov'], ['preco'], ['sin'], ['notas']];
    const corpo = pares.map(p => p.map(k => C[k]).filter(Boolean)).map(p => p.length > 1 ? `<div class="campos-par">${p.join('')}</div>` : p.join('')).join('');
    const pe = S.conf === 'apagar:' + t.id ? `<p class="conf">${guarda() ? `Apagar «${esc(t.nome)}» da lista?` : `Terminou «${esc(t.nome)}»? Sai da lista.`}</p><button class="btn out" data-a="conf-nao">${ic('x', 'ic-s')}Cancelar</button><button class="btn perigo" data-a="apagar" data-id="${t.id}">${ic('trash', 'ic-s')}Apagar</button>`
      : `${apagarPe('apagar:' + t.id)}${ref(t) ? `<button class="btn out" data-a="atualizar" data-id="${t.id}">${ic('refresh', 'ic-s')}Atualizar</button>` : `<button class="btn out" data-a="mao-editar" data-id="${t.id}">${ic('nota', 'ic-s')}Editar</button>`}`;
    return { titulo: t.nome, icone: TIPO[t.tipo][1], corpo: h + corpo, pe };
  }
  function folhaColecao(f) {
    const jg = !!f.jogo, nome = jg ? 'Coleção de jogos' : 'Coleção de filmes';
    const c = S.col && S.col.id === f.id && S.col.jogo === jg ? S.col : null;
    if (!c) {
      S.col = { id: f.id, jogo: jg, dados: null, erro: '' };
      api.get(`colecao?id=${f.id}${jg ? '&tipo=jogo' : ''}`).then(r => { if (S.col && S.col.id === f.id) { S.col.dados = r.colecao; render(); } })
        .catch(err => { if (S.col && S.col.id === f.id) { S.col.erro = err.message; render(); } });
      return { titulo: nome, icone: 'layers', corpo: '<p class="vazio">Abrindo…</p>' };
    }
    if (c.erro) return { titulo: nome, icone: 'layers', corpo: deNovo(c.erro, 'col-de-novo') };
    if (!c.dados) return { titulo: nome, icone: 'layers', corpo: '<p class="vazio">Abrindo…</p>' };
    const d = c.dados, saiu = d.itens.filter(x => x.saiu), cats = S.e.categorias[jg ? 'jogo' : 'filme'] || [];
    // 0.5.0 (o dono: "antes do já vi todos, as opções de categorias para selecionar a categoria de todos ou individual"): a
    // categoria de todos vale no Quero ver todos e no Já vi todos; a de cada um, na etiqueta embaixo da capa
    const cc = S.colCat || MANTER;
    const campoCat = cats.length ? `<div class="campo">${lbl('tag', jg ? 'Categoria de todos os jogos' : 'Categoria de todos os filmes')}<div class="escolhas">
      <button class="escolha${cc === MANTER ? ' on' : ''}" data-a="col-cat" data-v="${MANTER}">${ic(cc === MANTER ? 'check' : 'igual', 'ic-s')}Manter</button>${cats.map(x => pickCat('col-cat', x, cc === x.id)).join('')}</div></div>` : '';
    // 0.49.0: sem guardar o que foi concluído, só o Quero ver todos (cheio: o botão principal da janela)
    const pe = `<button class="btn ${guarda() ? 'out' : 'pri'}" data-a="col-todos" data-v="quero"${d.itens.every(x => x.ja) ? ' disabled' : ''}>${ic('bookmark', 'ic-s')}${jg ? 'Quero jogar todos' : 'Quero ver todos'}</button>
      ${!guarda() ? '' : `<button class="btn pri" data-a="col-todos" data-v="visto"${saiu.every(x => x.situacao === 'visto') ? ' disabled' : ''}>${ic('visto', 'ic-s')}${jg ? 'Já joguei todos' : 'Já vi todos'}</button>`}`;
    return { titulo: d.nome, icone: 'layers', alta: true, pe, corpo: `${d.sinopse ? `<p class="sinopse">${esc(d.sinopse)}</p>` : ''}
      <div class="campo col-itens" data-resumo="">${lbl(jg ? 'gamepad' : 'film', jg ? plural(d.itens.length, 'jogo', 'jogos') : plural(d.itens.length, 'filme', 'filmes'))}${grade(d.itens, 'col')}</div>${campoCat}` };
  }
  /* O que um campo de janela tem escolhido ou escrito (para o campo fechado): os botões marcados, senão a caixa de
     seleção, senão o texto */
  const SUB_CAMPO = 'small, .sub, .badge, .n, .cont';
  const textoBotao = b => [...b.childNodes].filter(n => n.nodeType === 3 || (n.nodeType === 1 && !n.matches(SUB_CAMPO) && n.tagName !== 'svg'))
    .map(n => n.textContent).join(' ').replace(/\s+/g, ' ').trim();
  // sem nada escolhido nem escrito: «Sem categoria», «Ninguém» (Quem…), «Nenhuma» (uma palavra feminina) ou «Nenhum»
  function vazioDe(titulo) {
    const t = String(titulo || '').trim();
    if (/^categoria/i.test(t)) return 'Sem categoria';
    if (/^quem\b/i.test(t)) return 'Ninguém';
    return /^(notas?|observaç|lista|cor\b|fotos?|descriç|data|hora|temporada|plataforma|situaç|coleç)/i.test(t) ? 'Nenhuma' : 'Nenhum';
  }
  function valorCampo(c) {
    const meu = el => el.closest('.campo') === c && !el.closest('.lbl, .dobra-campo');
    const v = [...c.querySelectorAll('.on, .sel, [aria-pressed="true"], [aria-checked="true"]')]
      .filter(b => meu(b) && b.matches('button, .chip, .escolha, [role="radio"], [role="checkbox"]'))
      .map(b => textoBotao(b) || b.getAttribute('title') || b.getAttribute('aria-label') || '').filter(Boolean);
    // 0.74.0: um campo de ler (a Sinopse, o Autor, o Onde assistir) diz o que mostrar no data-resumo; dizia «Nenhum» com o campo cheio
    let t = v.length ? [...new Set(v)].join(', ') : c.dataset.resumo != null ? c.dataset.resumo : [...c.querySelectorAll('select, textarea, input:not([type=checkbox]):not([type=radio]):not([type=file]):not([type=hidden])')]
      .filter(meu)
      .map(x => (x.tagName === 'SELECT' ? (x.value !== '' ? (x.selectedOptions[0] || {}).textContent || '' : '') : (x.value || '').split('\n')[0]).replace(/\s+/g, ' ').trim())
      .filter(Boolean).join(' · ');
    if (t.length > 48) t = t.slice(0, 47) + '…';
    return t;
  }

  // 0.50.1: o campo pintado de novo volta com a mesma seleção (o começo, o fim e o lado), não só com o cursor no começo dela:
  // com o texto marcado para ser trocado, a lista que chega no meio (o «Em alta» do Adicionar) fazia o que se digitava
  // entrar antes do texto («viagemvi») em vez de trocar
  function selecaoDe(a) { try { return a && a.selectionStart != null ? [a.selectionStart, a.selectionEnd, a.selectionDirection || 'none'] : null; } catch (e) { return null; } }
  function voltarSelecao(x, s) { try { if (s) x.setSelectionRange(s[0], s[1], s[2]); } catch (e) { /* sem seleção */ } }

  /** 0.45.0: as janelas com campos (o Adicionar, a ficha do título, a categoria, o Alterar); a Conversa, os Backups, as
   *  Versões e a coleção ficam com os 600 px. */
  const FOLHAS_LARGAS = ['adicionar', 'titulo', 'sit-titulo', 'mao', 'cat-titulo', 'categoria', 'lote'];
  const NOME_CAMPO = '#cat-nome, #mao-nome';

  function pintarJanela() {
    const el = $('#janela');
    const f = S.folha;
    const doTit = f && ['titulo', 'cat-titulo', 'sit-titulo'].includes(f.tipo), t = doTit ? S.e.titulos.find(x => x.id === f.id) : null;
    const j = !f || (doTit && !t) || (f.tipo === 'conversa' && !iaOn()) || (f.tipo === 'falar' && !S.add) ? null : f.tipo === 'conversa' ? folhaConversa() : f.tipo === 'falar' ? folhaFalar() : f.tipo === 'adicionar' ? folhaAdicionar() : f.tipo === 'colar' && S.add ? folhaColar() : f.tipo === 'colecao' ? folhaColecao(f)
      : f.tipo === 'gr-ordem' ? folhaOrdem(f) : f.tipo === 'categoria' ? folhaCategoria(f) : f.tipo === 'bib' ? folhaBib(f) : f.tipo === 'lote' ? folhaLote() : f.tipo === 'mao' ? folhaMao(f) : f.tipo === 'sorteio' ? folhaSorteio() : f.tipo === 'sit-titulo' ? folhaSitTitulo(t) : f.tipo === 'cat-titulo' ? folhaCatTitulo(t)
        : f.tipo === 'backups' || f.tipo === 'versoes' ? folhaZips(f) : f.tipo === 'assistidos' ? folhaAssistidos() : folhaTitulo(t);
    if (!j) {
      if (el.hasChildNodes()) el.replaceChildren();
      document.body.classList.remove('com-folha');
      return;
    }
    const corpoAntes = el.querySelector('.folha-corpo'), rolou = corpoAntes && corpoAntes.dataset.k === (f.tipo + (f.id || '')) ? corpoAntes.scrollTop : 0;
    const foco = document.activeElement && el.contains(document.activeElement) ? document.activeElement.id : '';
    const sel = foco && selecaoDe(document.activeElement);
    const focoBt = !foco ? focoDe(el) : null;  // 0.23.0: um botão com o foco do teclado continua com ele
    // a mesma janela pintada de novo (um toque, a lista que chegou) não sobe outra vez
    const fixa = corpoAntes && corpoAntes.dataset.k === (f.tipo + (f.id || ''));
    // 0.45.0 (o dono: "essas telas de adicionar de todos os apps poderiam ter largura pelo menos o dobro maior"; o
    // PADROES.md, «Janelas largas»): as de adicionar e de editar vão até 1280 px no computador (FOLHAS_LARGAS)
    const larga = FOLHAS_LARGAS.includes(f.tipo);
    // 0.60.0 (o dono: "a tela do falar pode ficar bem menor, para todos os apps"): o Falar, pequeno no computador (o .falar)
    // 0.87.0 (o dono: "Levar aos 7"; o PADROES.md, «O Salvar sempre à vista»): o pé fica dentro do que rola, preso no fim da
    // janela (o position: sticky); o da Conversa é o campo de escrever, que não rola
    const pe = j.pe ? `<div class="folha-pe">${j.pe}</div>` : '';
    el.innerHTML = `<div class="veu" data-a="fechar"></div><div class="folha${j.alta ? ' alta' : ''}${j.conversa ? ' conversa' : ''}${fixa ? ' fixa' : ''}${larga ? ' larga' : ''}${f.tipo === 'falar' ? ' falar' : ''}" role="dialog" aria-modal="true" tabindex="-1" aria-label="${esc(j.titulo)}">
      <div class="folha-cab"><h2><span class="folha-ic">${ic(j.icone)}</span><span class="folha-tt">${esc(j.titulo)}</span></h2><button class="fechar" data-a="fechar" tabindex="-1" aria-label="Fechar">${ic('x')}</button></div>
      <div class="folha-corpo" data-k="${f.tipo + (f.id || '')}"><div class="folha-meio">${j.corpo}</div>${j.conversa ? '' : pe}</div>${j.conversa ? pe : ''}</div>
      ${S.sair && mudouFolha() ? `<div class="sair-fundo" data-a="sair-ficar"><div class="sair-caixa" role="alertdialog" aria-modal="true" aria-labelledby="sair-t" data-a="sair-nada">
        <h2 id="sair-t"><span class="folha-ic" aria-hidden="true">${ic('alert')}</span>Salvar as mudanças?</h2>
        <div class="acoes dois"><button class="btn perigo" data-a="sair-descartar">${ic('trash', 'ic-s')}Descartar</button><button class="btn pri" data-a="sair-salvar">${ic('check', 'ic-s')}Salvar</button></div></div></div>` : ''}`;
    document.body.classList.add('com-folha');
    const corpo = el.querySelector('.folha-corpo');
    // 0.5.0 (o dono: "falta de opções de retrair, igual os outros apps"): cada campo da janela fecha e abre pelo título, com a
    // seta no canto; o aparelho lembra (pelo título)
    // 0.75.0 (o dono: "os nomes principais de algo nunca podem ser retraidos, pois eles são o minimo básico, revisar em todos
    // os APPS"): o nome do que se cria ou edita fica sempre aberto, também no aparelho que o tinha fechado
    const F = new Set(lerJSON('odisseia-campos', []));
    corpo.querySelectorAll('.folha-meio > .campo, .folha-meio > .campos-par > .campo').forEach(c => {
      const r = c.querySelector(':scope > .lbl, :scope > label');
      if (!r || !c.children[1] || c.querySelector(NOME_CAMPO)) return;
      const k = r.textContent.trim().replace(/^\d+ /, '');
      r.classList.add('dobra-campo');
      r.dataset.campo = k;
      r.setAttribute('role', 'button');
      const fechado = F.has(k) && !(f.nov && c.classList.contains('nov-campo'));  // 0.78.0: quem veio pelas novidades acha a seção aberta
      r.setAttribute('aria-expanded', String(!fechado));
      // 0.8.0 (o dono: "tem que mostrar o que foi selecionado do ladinho, quando eu retraio"): fechado, o escolhido ou o
      // escrito ao lado do título, como nos outros apps
      // 0.12.2 (o dono: "quando retraído sem selecionar nada deve estar como nenhum… em todos os apps")
      const v = valorCampo(c) || (c.dataset.resumo != null ? '' : vazioDe(k));
      r.insertAdjacentHTML('beforeend', (v ? `<span class="fl-val">· ${esc(v)}</span>` : '<span class="fl-val"></span>') + ic('chev', 'ic-s seta'));
      c.classList.toggle('fechado', fechado);
    });
    if (rolou) corpo.scrollTop = rolou;
    olharNov(f, corpo);
    if (j.conversa && S.ch.rolar) { corpo.scrollTop = corpo.scrollHeight; S.ch.rolar = false; }  // a mensagem nova à vista
    if (foco && $('#' + foco)) { const x = $('#' + foco); x.focus({ preventScroll: true }); voltarSelecao(x, sel); }
    else if (focoBt) voltarFoco(el, focoBt);
    else if (S.focarFolha) { S.focarFolha = false; const fo = el.querySelector('.folha'); if (fo) fo.focus({ preventScroll: true }); }
  }
  /* 0.23.0 (o dono: "fui tentando usar tab… muda da tela atrás, focando nas opções da barra lateral"): o teclado de verdade;
     o botão com o foco dentro da janela, para pôr de novo depois de desenhar */
  const teclado = () => matchMedia('(hover: hover) and (pointer: fine)').matches;
  /* 0.29.0 (o PADROES.md, «Campo obrigatório»; o dono: "o foco deve ir para o campo obrigatório quando rodado em desktop, no
     celular nunca ir para o campo automático, pois isso iria disparar o teclado do celular"): o campo que o Salvar recusou
     ganha a borda vermelha (aria-invalid, que sai assim que a pessoa escreve); no computador, o foco nele, já à vista; no
     celular, nunca o foco (abriria o teclado): só a rolagem até ele, quando está fora da tela ou atrás dos botões do pé.
     Devolve "foco", "rolou" ou "". */
  function recusar(campo, win = window) {
    if (!campo) return '';
    campo.setAttribute('aria-invalid', 'true');
    campo.addEventListener('input', () => campo.removeAttribute('aria-invalid'), { once: true });
    if (win.matchMedia && win.matchMedia('(hover: hover) and (pointer: fine)').matches) {
      campo.focus({ preventScroll: true });
      campo.scrollIntoView({ block: 'center' });
      return 'foco';
    }
    const r = campo.getBoundingClientRect(), pe = campo.closest && campo.closest('.folha-corpo') ? $('#janela .folha-pe') : null;
    if (r.top < 0 || r.bottom > (pe ? pe.getBoundingClientRect().top : win.innerHeight || 0)) { campo.scrollIntoView({ block: 'center' }); return 'rolou'; }
    return '';
  }
  const FOCO_SEL = 'a[href], button, input, select, textarea, [tabindex]';
  function focoDe(caixa) {
    const a = document.activeElement;
    if (!a || a === document.body || !caixa.contains(a) || a.classList.contains('folha')) return null;
    return { a: a.dataset && a.dataset.a, v: a.dataset && a.dataset.v, i: [...caixa.querySelectorAll(FOCO_SEL)].indexOf(a) };
  }
  function voltarFoco(caixa, f) {
    const sel = f.a ? `[data-a="${CSS.escape(f.a)}"]${f.v != null ? `[data-v="${CSS.escape(f.v)}"]` : ''}` : '';
    const el = (sel && caixa.querySelector(sel)) || (f.i >= 0 ? caixa.querySelectorAll(FOCO_SEL)[f.i] : null);
    if (el && el !== document.activeElement) el.focus({ preventScroll: true });
  }

  /* ---------- a barra de baixo e a lateral (o padrão da família) */
  const NAV = [['agora', 'Agora', 'clock'], ['buscar', 'Mídias', 'midias'], ['+', 'Adicionar', 'plus'], ['vistos', 'Concluídos', 'visto'], ['mais', 'Mais', 'mais']];
  /* 0.49.0 (o dono: "Criar parâmetro para desligar o recurso de histórico, quando isso acontece daí só serve o odisseia para o
     que está acontecendo agora… o concluir simplesmente some com ele"): Opções › Guardar o que foi concluído. Desligado, o
     Concluídos sai da barra (a de baixo fica com quatro, o + no lugar dele), o Visto sai da lateral e dos filtros, o Já vi
     do + some e concluir tira o título da lista (o servidor tira e devolve como estava, para o Desfazer) */
  const guarda = () => !S.e || S.e.ajustes.historico !== false;
  /* 0.51.1 (o dono: "Se eu desativo o concluídos, mostrar ali no menu de baixo a parte de gráficos"): desligado, os Gráficos
     ficam na barra de baixo no lugar do Concluídos (aceso na tela deles) e saem do Mais; o Relatório continua no Mais. Na
     lateral eles já estavam logo depois do Buscar: ficam lá, uma vez só */
  const NAV_GRAFICOS = ['graficos', 'Gráficos', 'chart'];
  const navItens = () => NAV.map(x => (x[0] === 'vistos' && !guarda() ? NAV_GRAFICOS : x));
  // o toque no Ver todos do Agora e o link /buscar/quero deixam só a situação
  const soSituacao = (situacao, tipo = '') => soFiltro({ situacao, tipo });
  function soFiltro(f) {
    Object.assign(S.busca, { texto: '', tipo: '', situacao: '', quem: '', categoria: '', agora: '', ate: '' }, f);
    salvarBusca();
    if (S.tela !== 'buscar' || S.folha) { ir('buscar'); return; }
    render();
    window.scrollTo(0, 0);  // 0.76.0: a lista nova pelo começo
  }
  /* 0.76.0 (o dossiê, OD-K06, aprovado pelo dono em 24/12): no computador, as Categorias embaixo do Quero ver e do Visto, como as
     Listas no ResolvIA e os Cômodos no InventarIA: a cor, o nome inteiro e quantos títulos, com o Procurar em cima. O toque
     (e o link /categoria/<id>) abre o Buscar só com ela, e a linha acesa é a dela. Sem as categorias únicas, por tipo */
  const catsLado = () => (unicas() ? ligados().slice(0, 1) : ligados()).map(k => [k, S.e.categorias[k] || []]).filter(([, cs]) => cs.length);
  function soCategoria(id) {
    const g = catsLado().find(([, cs]) => cs.some(c => c.id === id));
    soFiltro(g ? { categoria: id, tipo: unicas() || ligados().length === 1 ? '' : g[0] } : {});  // a que não existe mais: tudo
  }
  function soCat() {
    const b = S.busca, id = S.tela === 'buscar' && !b.texto && !b.quem && !b.situacao && !soAgora() && !(b.tipo && unicas()) ? catDaBusca() : '';
    return id && catsLado().some(([, cs]) => cs.some(c => c.id === id)) ? id : '';
  }
  function ladoCategorias() {
    const gs = catsLado(), acesa = soCat(), conta = new Map(), chave = (k, id) => (unicas() ? '' : k) + id;
    if (!gs.length) return '';
    S.e.titulos.forEach(t => { const k = chave(t.tipo, t.categoria); conta.set(k, (conta.get(k) || 0) + 1); });
    const linhas = gs.map(([k, cs]) => [k, cs.map(c => `<button type="button" class="side-list" data-resultado data-a="lado-cat" data-v="${esc(c.id)}" data-caminho="/categoria/${esc(c.id)}" style="${estiloCor(c.cor)}"${acesa === c.id ? ' aria-current="page"' : ''}><span class="dot"></span><span class="sl-name">${esc(c.nome)}</span><span class="side-num">${conta.get(chave(k, c.id)) || 0}</span></button>`).join('')]);
    return `<div class="side-h">Categorias<small>${gs.reduce((n, [, cs]) => n + cs.length, 0)}</small></div>
      <label class="side-busca">${ic('search')}<input id="lado-q" type="search" placeholder="Procurar" aria-label="Procurar categoria" enterkeyhint="search" autocomplete="off"></label>
      <div class="side-lists" data-resultados>${linhas.map(([k, h]) => `<div class="side-grupo">${gs.length > 1 ? `<p class="side-sub">${NOMES[k]}</p>` : ''}${h}</div>`).join('')}<p class="side-vazio" hidden>Nada com esse nome. Tente outra palavra.</p></div>`;
  }
  // o Procurar da barra: esconde as linhas que não casam (sem acento nem maiúscula) e o nome do tipo que ficou sem nenhuma
  let LADO_Q = '';
  function filtrarLado() {
    const alvo = semAcento(LADO_Q.trim()), gs = [...document.querySelectorAll('#lado .side-grupo')];
    gs.forEach(g => {
      const ls = [...g.querySelectorAll('.side-list')];
      ls.forEach(b => { b.hidden = !!alvo && !temTudo(semAcento(b.querySelector('.sl-name').textContent), alvo); });
      g.hidden = ls.every(b => b.hidden);
    });
    const vazio = $('#lado .side-vazio');
    if (vazio) vazio.hidden = gs.some(g => !g.hidden);
  }
  /* o nome nunca corta nem dobra: a letra da lista inteira (a mesma em todas as linhas) é a maior em que todos cabem numa
     linha, de 16 a 13 px, medida em negrito, como fica a linha acesa. O nome que nem com 13 px cabe continua na linha de
     baixo, entre as palavras, sem encolher os outros */
  function letraLado() {
    const lista = $('#lado .side-lists');
    if (!lista) return;
    const nomes = [...lista.querySelectorAll('.sl-name')], larg = x => x.getBoundingClientRect().width, texto = document.createRange();
    const passam = px => { lista.dataset.letra = px; return nomes.filter(n => { texto.selectNodeContents(n); return larg(texto) > larg(n); }); };
    lista.classList.add('medindo');
    const compridos = new Set(passam(13));
    [16, 15, 14, 13].find(px => passam(px).length <= compridos.size);
    nomes.forEach(n => n.classList.toggle('comprido', compridos.has(n)));
    lista.classList.remove('medindo');
  }
  addEventListener('resize', () => { clearTimeout(letraLado.t); letraLado.t = setTimeout(letraLado, 120); });
  if (document.fonts && document.fonts.addEventListener) document.fonts.addEventListener('loadingdone', letraLado);
  const aba = () => (S.tela === 'graficos' && !guarda() ? 'graficos' : ['config', 'sobre', 'categorias', 'graficos', 'relatorio', 'pesquisas', 'biblioteca'].includes(S.tela) ? 'mais' : S.tela);
  // 0.49.0: na barra lateral também os Gráficos e o Relatório (o PADROES.md, «Tela grande»), antes do Mais
  const LADO_MAIS = [['graficos', 'Gráficos', 'chart'], ['relatorio', 'Relatório', 'relatorio']];
  const ladoMais = () => LADO_MAIS.filter(([k]) => !navItens().some(x => x[0] === k));
  // a barra lateral à vista: o mesmo @media do styles.css (#lado); as telas que ela lista (as situações abrem o Buscar)
  const LADO_MQ = '(min-width: 1000px)';
  const comLado = () => { try { return matchMedia(LADO_MQ).matches; } catch (e) { return false; } };
  const telasDoLado = () => new Set([...navItens().map(([k]) => k).filter(k => k !== '+'), ...LADO_MAIS.map(([k]) => k)]);
  /* 0.79.0 (o dono: "os menus dos 8 apps com opção de retrair o menu da direita quando aberto em tela grande"): o botão ao lado do
     nome recolhe a barra para só os ícones das telas, e a tela ganha a largura; o aparelho lembra. O lado-curto do body só vale
     com a barra à vista (styles.css) */
  const LADO_CURTO = 'odisseia-lado-curto';
  let CURTO = guardada(LADO_CURTO) === '1';
  const vestirLado = () => document.body.classList.toggle('lado-curto', CURTO);
  const dicaLado = nome => (CURTO ? ` title="${nome}"` : '');
  const dobraLado = () => { const n = CURTO ? 'Abrir o menu' : 'Recolher o menu'; return `<button type="button" class="side-dobra" data-a="lado-dobrar" tabindex="-1" aria-label="${n}" title="${n}">${ic(CURTO ? 'panel-left-open' : 'panel-left-close')}</button>`; };
  function dobrarLado() {
    CURTO = !CURTO;
    guardar(LADO_CURTO, CURTO ? '1' : '0');
    vestirLado(); pintarNav();
    dispatchEvent(new Event('resize'));  // o mosaico, as abas e os gráficos na largura nova
  }
  vestirLado();
  function pintarNav() {
    // 0.75.0: o número vermelho ao lado do Agora: quantas linhas do Agora pedem uma ação (o .side-badge do ResolvIA)
    const N = numeroAgora(), selo = N ? `<span class="side-badge" aria-hidden="true">${N > 99 ? '99+' : N}</span>` : '';
    const dito = k => (N && k === 'agora' ? ` aria-label="Agora: ${N === 1 ? '1 item precisa' : `${N} itens precisam`} de atenção"` : '');
    $('#nav').innerHTML = `<div class="in n${navItens().length}">${navItens().map(([k, n, i]) => k === '+' ? `<button class="add" data-a="adicionar" ${addRotulo()}><span class="pill">${ic(i)}</span></button>`
      : `<button class="${aba() === k ? 'on' : ''}" data-a="ir" data-v="${k}"${aba() === k ? ' aria-current="page"' : ''}${dito(k)}>${ic(i)}<span>${n}</span>${k === 'agora' ? selo : ''}</button>`).join('')}</div>`;
    pintarLado(`<div class="side-alto"><button type="button" class="side-brand ir-inicio" data-a="ir" data-v="agora" tabindex="-1" aria-label="Ir para o Agora" title="Agora">${ICONE_APP}${CURTO ? '' : 'Odisse<span>IA</span>'}</button>${dobraLado()}</div><nav class="side-nav">${navItens().flatMap(x => x[0] === 'mais' ? [...ladoMais(), x] : [x]).map(([k, nome, i]) => k === '+' ? ''
      : `<button class="side-link" data-a="ir" data-v="${k}" data-caminho="/${k === 'agora' ? '' : k}"${(LADO_MAIS.some(l => l[0] === S.tela) ? S.tela : aba()) === k && !(k === 'buscar' && soCat()) ? ' aria-current="page"' : ''}${dito(k)}${dicaLado(nome)}>${ic(i)}<span>${nome}</span>${k === 'agora' ? selo : ''}</button>`).join('')}</nav>
      ${comLado() ? ladoCategorias() : ''}
      <div class="side-foot">OdisseIA v${esc(S.e.versao)}</div>`);
  }
  // 0.76.0: a barra do lado só se redesenha quando muda, e o foco (o Procurar com o cursor, a linha das setas) fica onde estava
  let LADO_HTML = '';
  function pintarLado(html) {
    const lado = $('#lado'), a = lado.contains(document.activeElement) ? document.activeElement : null, sel = a && selecaoDe(a);
    if (html === LADO_HTML) return;
    lado.innerHTML = LADO_HTML = html;
    const q = $('#lado-q'), caminho = a && a.dataset.caminho;
    if (q) q.value = LADO_Q;
    letraLado();
    filtrarLado();
    const volta = !a ? null : a.id === 'lado-q' ? q : a.classList.contains('side-dobra') ? lado.querySelector('.side-dobra') : caminho != null ? lado.querySelector(`[data-caminho="${CSS.escape(caminho)}"]`) : null;
    if (volta) { volta.focus({ preventScroll: true }); voltarSelecao(volta, sel); }
  }

  // 0.68.1 (o dono: "se eu clico em expandir, o scroll sobe e some o uso da ia, tendo que ir no scroll de novo, pq? parece
  // um bug geral nos apps"): abrir ou fechar um cartão desenha a tela de novo (o #app inteiro), e a rolagem pulava. O
  // semPular (o do CorrerIA 1.152.2) mede onde está o que foi tocado, desenha, acha o mesmo de novo e rola a diferença, na
  // caixa que rola ou na janela
  function semPular(sel, fazer) {
    const antes = document.querySelector(sel), y0 = antes ? antes.getBoundingClientRect().top : null;
    fazer();
    const depois = document.querySelector(sel);
    if (y0 == null || !depois) return;
    const d = Math.round(depois.getBoundingClientRect().top - y0);
    if (Math.abs(d) < 2) return;
    for (let p = depois.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) {
      const o = getComputedStyle(p).overflowY;
      if ((o === 'auto' || o === 'scroll') && p.scrollHeight > p.clientHeight) { p.scrollTop += d; return; }
    }
    window.scrollBy(0, d);
  }

  function render() {
    if (!S.e) return;
    if (S.tela === 'vistos' && !guarda()) S.tela = 'agora';  // 0.49.0: sem guardar o que foi concluído, não há o Concluídos
    if (S.tela === 'pesquisas' && !novOn()) S.tela = 'mais';  // 0.52.0: sem as Novidades dos jogos, não há as Pesquisas da IA
    if (S.tela === 'biblioteca' && !bibOn()) S.tela = 'mais';  // 0.54.0: sem loja ligada, não há a Biblioteca
    if (S.novSujo && !S.folha) { S.novSujo = false; carregarNov(true); }  // abriu as novidades de um jogo: o Novo dele sai da lista
    document.body.dataset.tela = S.tela;
    const h = S.tela === 'pesquisas' ? telaPesquisas() : S.tela === 'biblioteca' ? telaBiblioteca() : S.tela === 'graficos' ? telaGraficos() : S.tela === 'relatorio' ? telaRelatorio() : S.tela === 'buscar' ? telaBuscar() : S.tela === 'vistos' ? telaVistos() : S.tela === 'mais' ? telaMais() : S.tela === 'categorias' ? telaCategorias() : S.tela === 'config' ? telaConfig() : S.tela === 'sobre' ? telaSobre() : telaAgora();
    const app = $('#app');
    const foco = document.activeElement && app.contains(document.activeElement) ? document.activeElement.id : '';
    const sel = foco && selecaoDe(document.activeElement);
    app.innerHTML = h;
    mosaicoG();
    const volta = foco && document.getElementById(foco);  // 0.75.0: pelo id inteiro (o de uma pessoa tem ponto)
    if (volta) { volta.focus({ preventScroll: true }); voltarSelecao(volta, sel); }
    pintarNav();
    pintarJanela();
    marcarAbas(true);
    aplicarBuscas();
    ovSync();
    if (JANELA) conferirJanela();
  }
  /* 0.31.0: a janela do CorrerIA fechou (o X, o Esc, a ordem fechar): «salvo» quando o título aberto por cima foi criado
     ali (o toque na capa põe em Quero ver e abre a ficha; fechar a ficha é o fim), senão «fechou» */
  function conferirJanela() {
    const J = JANELA;
    if (!J.aberta || J.fim) return;
    if (J.criado && !S.e.titulos.some(t => t.id === J.criado.id)) J.criado = null;  // apagado ali mesmo: nada foi criado
    const criou = !!J.criado && S.folhas.length < J.criado.n;
    if (criou) { avisar('salvo', { nome: J.criado.nome }); J.criado = null; }
    if (!S.folhas.length) { J.fim = true; if (!criou) avisar('fechou'); }
  }
  // o Quero ver, o Já vi e a coleção inteira, na janela do CorrerIA: salvo (ele fecha a janela e diz «Salvo no OdisseIA»)
  const salvoNaJanela = nome => { if (JANELA && JANELA.aberta && !JANELA.fim) avisar('salvo', { nome }); };
  /* 0.22.2 (o dono: "na primeira vez que eu clico em voltar até funciona, na segunda ele sai"): ouvindo na Conversa ou no
     Adicionar, o microfone ganha uma entrada no histórico quando começa (no toque); o Voltar que a tira só para o microfone.
     Pôr a entrada depois do Voltar não serve: o Chrome pula a entrada posta sem um toque, e o Voltar seguinte sairia do app. */
  let OV_VOLTA = false;
  const ovQuer = () => !!(S.folha && ((S.folha.tipo === 'conversa' && S.ch.fala) || (S.folha.tipo === 'falar' && S.add && S.add.fala)));
  function ovSync() {
    if (!S.folha || COD.aberto) return;
    const st = history.state || {}, quer = ovQuer();
    if (quer && !st.ov && st.folha === S.folhas.length) { try { history.pushState({ ...st, ov: 1 }, ''); } catch (e) { /* sem histórico */ } }
    else if (!quer && st.ov && !OV_VOLTA) { OV_VOLTA = true; history.back(); }
  }

  /* ---------- o histórico (o Voltar do celular fecha a janela ou volta à tela de antes) */
  function ir(tela, sem) {
    if (tela === S.tela && !S.folha) return;
    S.tela = tela;
    S.folha = null;
    S.folhas = [];
    S.conf = '';
    S.sel = null; // o Selecionar acaba ao sair da tela
    S.bq = {};  // 0.23.0: a busca rápida é da tela de onde se saiu
    S.vtexto = '';
    if (tela === 'graficos' || tela === 'relatorio') Object.assign(S.gr, { erro: '', cal: null });  // 0.74.0: abrir de novo tenta de novo
    if (tela === 'config') { S.uso = null; S.usoPedido = false; S.memPedida = false; }  // o Uso e a Memória de agora
    FALTA.delete('pessoas'); FALTA.delete('precos');  // 0.75.2: abrir outra tela tenta de novo (os outros, ao desenhar o cartão)
    if (!sem) history.pushState({ t: tela }, '');
    render();
    window.scrollTo(0, 0);
  }
  // sobre: a janela abre por cima da de agora (uma coleção a partir da busca, um filme a partir da coleção) e o Voltar
  // do celular, o X e o Esc voltam para a de baixo; sem sobre, troca a de agora
  function abrirFolha(f, sobre) {
    S.conf = '';
    S.cal = null;
    const est = n => Object.assign({ t: S.tela, folha: n }, S.sel ? { sel: 1 } : {});
    if (S.folhas.length && sobre) { S.folhas.push(f); history.pushState(est(S.folhas.length), ''); }
    else if (S.folhas.length) { S.folhas[S.folhas.length - 1] = f; history.replaceState(est(S.folhas.length), ''); }
    else { S.folhas = [f]; history.pushState(est(1), ''); }
    S.folha = f;
    if (f.orig === undefined) f.orig = fotoGuarda(f);  // 0.23.0: o que era, para perguntar antes de fechar sem salvar
    S.sair = false;
    if (!sobre && !S.folhas.slice(0, -1).length && teclado()) S.focarFolha = true;  // 0.23.0: no computador, o foco vai para a janela
    render();
  }
  function fecharFolha() {
    if (S.folha) S.folha.orig = null;  // 0.23.0: fechar de propósito (salvou ou descartou) não pergunta de novo
    S.sair = false;
    // o X da Conversa com as perguntas prontas abertas fecha as duas (a entrada delas e a da janela)
    const ov = history.state && history.state.ov ? 1 : 0; // a entrada do microfone sai junto
    if (history.state && history.state.painel && history.state.folha) { S.ch.rapidas = false; S.ch.editando = null; history.go(-2 - ov); }
    else if (history.state && history.state.folha) history.go(-1 - ov);
    else { S.folhas = []; S.folha = null; render(); salvarNotas(); }
  }
  /* 0.23.0 (o PADROES.md, «Mudanças sem salvar»; o dono: "se eu altero algo e clico em fechar ou voltar, deve perguntar se
     quero mesmo descartar sem salvar ou salvar as alterações"): a janela com Salvar (a categoria, o Alterar) guarda o que era
     ao abrir; mudou, o X, o Cancelar, o fundo, o Esc e o Voltar perguntam «Salvar as mudanças?», sem entrada no histórico.
     No Voltar, o app volta para a entrada da janela com o history.forward() (PULA_POP); o Voltar de novo, com a pergunta
     aberta, fecha a janela sem salvar (0.25.1; o dono: "O voltar deve fechar a tela"). */
  let PULA_POP = 0;
  // o que o Escrever à mão mostra de um título (as séries, com as temporadas do mesmo tamanho)
  const maoDe = t => ({ foto: '', sem_foto: false, capa: t.capa ? capaUrl(t) : '', tipo: t.tipo || '', nome: t.nome || '', ano: t.ano ? String(t.ano) : '', generos: (t.generos || []).join(', '), sinopse: t.sinopse || '', autores: (t.autores || []).join(', '), paginas: t.paginas ? String(t.paginas) : '',
    plataformas: (t.plataformas || []).join(', '), duracao: t.duracao ? String(t.duracao) : '', temporadas: (t.temporadas || []).length ? String(t.temporadas.length) : '', episodios: (t.temporadas || []).length ? String(t.temporadas[0].episodios) : '' });
  const fotoGuarda = f => !f ? null : f.tipo === 'mao' ? JSON.stringify(Object.assign({}, S.mao, { tipo: '' })) : f.tipo === 'categoria' ? JSON.stringify(S.catf || {}) : f.tipo === 'lote' ? JSON.stringify(S.lote || {}) : null;
  const mudouFolha = () => !!(S.folha && S.folha.orig != null && fotoGuarda(S.folha) !== S.folha.orig);
  function guardaFechar() {
    if (mudouFolha()) { S.sair = true; render(); return; }
    fecharFolha();
  }
  window.addEventListener('popstate', ev => {
    if (PULA_POP) { PULA_POP--; return; }
    if (S.folha && mudouFolha() && !S.sair && ((ev.state && ev.state.folha) || 0) < S.folhas.length && !(window.__selectSheet && window.__selectSheet.isOpen())) {
      S.sair = true;
      PULA_POP++;
      history.forward();
      render();
      return;
    }
    S.sair = false;
    const st = ev.state || { t: 'agora' };
    if (window.__selectSheet && window.__selectSheet.isOpen()) return;
    // 0.22.1 (o PADROES.md; o dono: "se eu clico em voltar enquanto está gravando não deve sair do app, só deve parar de
    // gravar"): saiu a entrada do microfone (ovSync): só para de ouvir, e a janela fica
    if (OV_VOLTA) { OV_VOLTA = false; return; }
    if (!st.ov && (st.folha || 0) === S.folhas.length && ovQuer()) {
      if (S.folha.tipo === 'conversa') pararFala(); else pararFalaAdd();
      render();
      return;
    }
    S.folhas = S.folhas.slice(0, st.folha || 0);
    S.folha = S.folhas[S.folhas.length - 1] || null;
    if (S.ch.fala && !(S.folha && S.folha.tipo === 'conversa')) pararFala();  // o Voltar fechou a Conversa: o microfone para
    if (S.add && S.add.fala && !(S.folha && S.folha.tipo === 'falar')) pararFalaAdd();  // e o do Adicionar
    S.conf = '';
    if (COD.aberto && !st.cod) fecharCodigo();  // e fecha a câmera do código de barras
    if (S.sel && !st.sel) S.sel = null; // o Voltar do celular sai do Selecionar
    if (!st.painel) { S.ch.rapidas = false; S.ch.editando = null; }  // e fecha as perguntas prontas
    if (st.t && st.t !== S.tela) { S.tela = st.t; window.scrollTo(0, 0); }
    render();
    salvarNotas();
  });

  /* ---------- 0.16.0: o código de barras de um livro (o ISBN), pela câmera do app: o número vai para a busca. 0.50.0: sem o
     leitor do navegador (o iPhone, o Firefox, o computador), o leitor de EAN do EconomIA lê os quadros do vídeo; e a foto do
     código, que abre a câmera do celular também sem https */
  const COD = { aberto: false, fluxo: null, el: null, t: 0 };
  const camPode = () => !!(window.isSecureContext && navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
  const ehISBN = c => /^97[89]\d{10}$/.test(c || '');
  function leitorDoNavegador() {
    try { return 'BarcodeDetector' in window ? new window.BarcodeDetector({ formats: ['ean_13'] }) : null; } catch (err) { return null; }
  }
  function fecharCodigo() {
    clearTimeout(COD.t);
    if (COD.fluxo) COD.fluxo.getTracks().forEach(x => x.stop());
    if (COD.el) COD.el.remove();
    Object.assign(COD, { aberto: false, fluxo: null, el: null });
  }
  function achouCodigo(n) {
    S.add.q = n;
    S.add.res = null;
    history.back();  // fecha a câmera (o popstate) e a busca começa
    setTimeout(buscarTMDB, 60);
  }
  async function lerCodigo() {  // só com a câmera ao vivo (o camPode): sem ela, o botão nem aparece
    try { COD.fluxo = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' }, audio: false }); } catch (err) {
      toast('Não consegui abrir a câmera. Você pode escolher uma foto ou escrever o número do código.');
      return;
    }
    const el = document.createElement('div');
    el.className = 'cod-cam';
    el.innerHTML = `<video playsinline muted></video><div class="cod-guia"></div><p>Aponte para o código de barras do livro</p><button class="btn out" data-a="cod-fechar">${ic('x', 'ic-s')}Fechar</button>`;
    document.body.appendChild(el);
    Object.assign(COD, { aberto: true, el });
    history.pushState(Object.assign({}, history.state, { cod: 1 }), '');
    const v = el.querySelector('video');
    v.srcObject = COD.fluxo;
    const toca = v.play();  // sem esperar: o vídeo começa quando der
    if (toca && toca.catch) toca.catch(() => {});
    const det = leitorDoNavegador(), cv = document.createElement('canvas');
    const olhar = async () => {
      if (!COD.aberto) return;
      try {
        let c = null;
        if (det) c = (await det.detect(v)).map(x => String(x.rawValue || '')).find(ehISBN);
        else if (v.videoWidth) {  // sem o leitor do navegador: o quadro do vídeo pelo leitor daqui
          cv.width = v.videoWidth;
          cv.height = v.videoHeight;
          cv.getContext('2d').drawImage(v, 0, 0);
          c = decodificaEAN(cv, [800]);
        }
        if (ehISBN(c)) { achouCodigo(c); return; }
      } catch (err) { /* um quadro que não deu: o próximo */ }
      COD.t = setTimeout(olhar, det ? 250 : 400);
    };
    olhar();
  }
  // a foto do código de barras: o número vai para a busca
  async function lerFoto(arq) {
    const c = await codigoDaFoto(arq);
    if (!c) { toast('Não deu para ler o código na foto: chegue mais perto, com luz, ou escreva o número que fica embaixo dele.'); return; }
    if (!ehISBN(c)) { toast('Esse código não é de um livro: o ISBN começa com 978 ou 979.'); return; }
    S.add.q = c;
    S.add.res = null;
    render();
    buscarTMDB();
  }
  function codigoDaFoto(arq) {
    return new Promise(ok => {
      const url = URL.createObjectURL(arq), img = new Image();
      const fim = r => { URL.revokeObjectURL(url); ok(r); };
      img.onload = async () => {
        const det = leitorDoNavegador();
        try {
          const c = det && (await det.detect(img)).map(x => String(x.rawValue || '')).find(eanValido);
          if (c) { fim(c); return; }
        } catch (err) { /* o leitor do navegador não deu: o daqui */ }
        fim(decodificaEAN(img));
      };
      img.onerror = () => fim(null);
      img.src = url;
    });
  }
  // ---- o leitor de EAN-13 do EconomIA (o mesmo jeito): linhas que atravessam a imagem (deitadas e em pé, nos dois
  // sentidos), as larguras das barras e o dígito do fim; vale o número que duas linhas leem igual ----
  const EAN_L = ['3211', '2221', '2122', '1411', '1132', '1231', '1114', '1312', '1213', '3112'].map(x => x.split('').map(Number));
  const EAN_G = EAN_L.map(p => p.slice().reverse());
  const EAN_PRIMEIRO = ['LLLLLL', 'LLGLGG', 'LLGGLG', 'LLGGGL', 'LGLLGG', 'LGGLLG', 'LGGGLL', 'LGLGLG', 'LGLGGL', 'LGGLGL'];
  function eanValido(e) {
    if (!/^\d{13}$/.test(e || '')) return false;
    const d = e.split('').map(Number);
    let s = 0;
    for (let i = 11, k = 0; i >= 0; i--, k++) s += d[i] * (k % 2 === 0 ? 3 : 1);
    return (10 - s % 10) % 10 === d[12];
  }
  function decodificaEAN(img, lados = [1100, 640, 2200]) {
    const votos = {}, larg = img.naturalWidth || img.width, alt = img.naturalHeight || img.height;
    let lido = null;
    for (const lado of lados) {  // o tamanho médio primeiro; o grande pega o código pequeno na foto
      if (lido) break;
      const fat = Math.min(1, lado / Math.max(larg, alt)), W = Math.max(1, Math.round(larg * fat)), H = Math.max(1, Math.round(alt * fat));
      const cv = document.createElement('canvas');
      cv.width = W;
      cv.height = H;
      const cx = cv.getContext('2d');
      cx.drawImage(img, 0, 0, W, H);
      const px = cx.getImageData(0, 0, W, H).data, cinza = new Float32Array(W * H);
      for (let i = 0, j = 0; i < cinza.length; i++, j += 4) cinza[i] = 0.299 * px[j] + 0.587 * px[j + 1] + 0.114 * px[j + 2];
      for (let f = 0.2; f <= 0.81; f += 0.04) {
        const y = Math.round(H * f), x = Math.round(W * f), lin = new Float32Array(W), col = new Float32Array(H);
        for (let k = 0; k < W; k++) lin[k] = (cinza[Math.max(0, y - 1) * W + k] + cinza[y * W + k] + cinza[Math.min(H - 1, y + 1) * W + k]) / 3;
        for (let k = 0; k < H; k++) col[k] = (cinza[k * W + Math.max(0, x - 1)] + cinza[k * W + x] + cinza[k * W + Math.min(W - 1, x + 1)]) / 3;
        for (const v of [lin, col]) {
          const c = linhaEAN(v) || linhaEAN(Array.from(v).reverse());
          if (c) votos[c] = (votos[c] || 0) + 1;
        }
      }
      lido = Object.keys(votos).find(c => votos[c] >= 2) || null;
    }
    const cods = Object.keys(votos).sort((a, b) => votos[b] - votos[a]);
    // uma linha só pode ser acaso do dígito do fim: vale se nenhuma outra leitura discorda
    return cods.length && (votos[cods[0]] >= 2 || cods.length === 1) ? cods[0] : null;
  }
  function linhaEAN(v) {
    const n = v.length, w = Math.max(8, Math.round(n / 14)), sv = new Float32Array(n), bar = new Uint8Array(n);
    for (let i = 0; i < n; i++) sv[i] = (v[Math.max(0, i - 1)] + v[i] + v[Math.min(n - 1, i + 1)]) / 3;
    for (let i = 0; i < n; i++) {  // o limiar de cada ponto: o meio entre o mais claro e o mais escuro em volta
      let mn = 255, mx = 0;
      for (let j = Math.max(0, i - w); j <= Math.min(n - 1, i + w); j += 2) { mn = Math.min(mn, sv[j]); mx = Math.max(mx, sv[j]); }
      bar[i] = mx - mn > 35 && sv[i] < (mn + mx) / 2 ? 1 : 0;
    }
    const r = [], cor = [];
    let ini = 0;
    for (let i = 1; i <= n; i++) if (i === n || bar[i] !== bar[i - 1]) { r.push(i - ini); cor.push(bar[ini]); ini = i; }
    for (let s = 1; s + 59 <= r.length; s++) {
      const c = cor[s] && eanCorridas(r, s);
      if (c) return c;
    }
    return null;
  }
  function eanCorridas(r, s) {
    const m = (r[s] + r[s + 1] + r[s + 2]) / 3;
    const guarda = (i, k) => r.slice(i, i + k).every(x => x / m >= 0.4 && x / m <= 2.2);
    if (!guarda(s, 3) || r[s - 1] < 2.5 * m) return null;
    let dig = '', par = '', i = s + 3;
    const digito = tabs => {
      const t = r[i] + r[i + 1] + r[i + 2] + r[i + 3];
      if (t < 4.5 * m || t > 10.5 * m) return null;
      let melhor = null;
      tabs.forEach((tab, k) => tab.forEach((p, d) => {
        const e = p.reduce((s2, x, q) => s2 + Math.abs(r[i + q] * 7 / t - x), 0);
        if (!melhor || e < melhor[2]) melhor = [d, k, e];
      }));
      return melhor[2] <= 1.6 ? melhor : null;
    };
    for (let k = 0; k < 6; k++, i += 4) { const a = digito([EAN_L, EAN_G]); if (!a) return null; dig += a[0]; par += a[1] ? 'G' : 'L'; }
    if (!guarda(i, 5)) return null;
    i += 5;
    for (let k = 0; k < 6; k++, i += 4) { const b = digito([EAN_L]); if (!b) return null; dig += b[0]; }
    const p0 = EAN_PRIMEIRO.indexOf(par);
    if (!guarda(i, 3) || p0 < 0) return null;
    return eanValido(p0 + dig) ? p0 + dig : null;
  }

  /* ---------- as ações */
  function trocar(t) {
    const i = S.e.titulos.findIndex(x => x.id === t.id);
    if (i >= 0) S.e.titulos[i] = t; else S.e.titulos.unshift(t);
  }
  // a revisão: depois de gravar daqui, a revisão nova só vale se é a seguinte à que a tela tinha; senão, outro aparelho (ou o
  // CorrerIA) gravou no meio, e a revisão nova já conta a dele: a próxima conferida traz a lista de novo
  const novaRev = rev => { if (rev === S.e.rev + 1) S.e.rev = rev; };
  // a lista mudou no servidor (a revisão) ou o dia virou (o hoje do servidor): a tela lê de novo
  async function conferirRev() {
    const r = await api.get('rev');
    if (r.rev !== S.e.rev || (r.hoje && r.hoje !== S.e.hoje)) await carregar();
    else if (porNovas(r.novas)) { S.novSujo = !!S.nov; render(); }  // 0.75.0: lidas em outro aparelho, ou achadas agora
  }
  // 0.49.0: concluído sem guardar o que foi concluído: o servidor tirou da lista e devolveu como estava, para o Desfazer
  function saiuConcluido(r) {
    const fora = r.concluidos;  // o mudar_titulo sempre manda a lista (vazia: nada saiu)
    if (!fora.length) return false;
    const ids = new Set(fora.map(t => t.id));
    S.e.titulos = S.e.titulos.filter(t => !ids.has(t.id));
    if (S.folha && ids.has(S.folha.id)) fecharFolha();
    toast(`${fora.map(t => t.nome).join(', ')}: concluído e fora da lista.`, { rotulo: 'Desfazer', fazer: async () => {
      try { const v = await api.post('titulo', { acao: 'restaurar', titulos: fora }); v.titulos.forEach(trocar); novaRev(v.rev); render(); toast('Desfeito.'); } catch (err) { toast(err.message); }
    } });
    return true;
  }
  // aviso: o que dizer quando o título andou (a situação, o episódio, a página), com o Desfazer. Devolve se gravou
  async function mudar(id, campos, aviso) {
    try {
      const r = await api.post('titulo', { acao: 'mudar', id, campos });
      if (saiuConcluido(r)) { novaRev(r.rev); render(); return true; }
      trocar(r.titulo);
      novaRev(r.rev);
      render();
      if (aviso && r.antes) toast(aviso(r.titulo), desfazer(id, r.antes));
      return true;
    } catch (err) { toast(err.message); return false; }
  }
  // 0.74.0: antes: a situação, o episódio, a página e a data como estavam (o servidor manda, e põe de volta)
  const desfazer = (id, antes) => ({ rotulo: 'Desfazer', fazer: async () => {
    try { const v = await api.post('titulo', { acao: 'desfazer', id, antes }); trocar(v.titulo); novaRev(v.rev); delete S.tempEsc[id]; render(); toast('Desfeito.'); } catch (err) { toast(err.message); }
  } });
  // 0.74.0: um título que sai da lista (o Apagar da ficha) volta pelo Desfazer, com a capa, as notas e o
  // episódio: o mesmo caminho do Selecionar
  async function tirarDaLista(id, aviso) {
    const r = await api.post('titulo', { acao: 'apagar_varios', ids: [id] });
    S.e.titulos = S.e.titulos.filter(t => t.id !== id);
    novaRev(r.rev);
    S.conf = '';
    toast(aviso, { rotulo: 'Desfazer', fazer: async () => {
      try { const v = await api.post('titulo', { acao: 'restaurar', titulos: r.apagados }); v.titulos.forEach(trocar); novaRev(v.rev); render(); toast('Desfeito.'); } catch (err) { toast(err.message); }
    } });
  }
  async function carregar() {
    const e = await api.get('estado');
    const primeira = !S.e;
    S.e = e;
    if (porNovas(e.novas) && S.nov) S.novSujo = true;
    aplicarCor();
    render();
    if (primeira) { carregarIA(); abrirDeInicio(); salvarNotas(); }
  }
  // 0.74.0: a conexão voltou: as notas que esperavam vão, e o que não tinha vindo vem sozinho
  function religar() {
    salvarNotas();
    const gr = daRede(S.gr.erro) && telaGr(), nov = daRede(S.novErro), bib = daRede(S.bibErro);
    // 0.75.2: também os cartões das Configurações e as janelas dos backups e da coleção
    const falta = [...FALTA].filter(([, x]) => x.semRede), dados = S.dados && daRede(S.dados.erro), col = S.col && daRede(S.col.erro);
    if (gr) carregarGr(true);
    if (nov) { S.novErro = ''; carregarNov(true); }
    if (bib) { S.bibErro = ''; carregarBib(true); }
    falta.forEach(([nome]) => pedirDeNovo(nome));
    if (dados) S.dados = null;
    if (col) S.col = null;
    if (gr || nov || bib || falta.length || dados || col) render();
  }
  // 0.31.0: a janela do CorrerIA abre só com um tipo que dá para criar agora (ligado e com de onde vir, os novos do
  // correria.json); outro tipo: fechou, com o erro
  function abrirDeInicio() {
    if (JANELA) {
      if (JANELA.fim) return;
      if (!ligados().includes(JANELA.tipo) || !temFonte(JANELA.tipo)) { JANELA.fim = true; avisar('fechou', { erro: 'tipo' }); return; }
      abrirAdicionar(JANELA.tipo);
      JANELA.aberta = true;
      avisar('pronto');
    } else if (S.novoPend) abrirNovo(S.novoPend);
  }
  // 0.31.0: o caminho /novo/<tipo> (o link /app/<slug>/novo/<tipo> do CorrerIA, quando ele não sabe o endereço da tela): o
  // app abre como sempre, com o Adicionar daquele tipo já aberto (e a entrada no histórico de sempre)
  function abrirNovo(tipo) {
    S.novoPend = S.e ? '' : tipo;
    if (S.e) abrirAdicionar(ligados().includes(tipo) ? tipo : '');
  }
  function carregarLista(mais) {
    const a = S.add, k = a.lista + ':' + a.tipo, L = a.listas[k] || (a.listas[k] = { itens: [], pagina: 0, mais: false, carregando: false, erro: '' });
    if (L.carregando || !temFonte(a.tipo)) return;
    L.carregando = true;
    api.get(`lista?nome=${a.lista}&tipo=${a.tipo}&pagina=${L.pagina + 1}`).then(r => {
      const vistos = new Set(L.itens.map(x => x.tipo + ref(x)));
      L.itens.push(...r.resultados.filter(x => !vistos.has(x.tipo + ref(x))));
      L.pagina += 1; L.mais = r.mais; L.erro = ''; L.falhas = r.falhas || [];
    }).catch(err => { L.erro = err.message; }).then(() => { L.carregando = false; render(); });
    if (mais) render();
  }
  let buscaT = 0, buscaN = 0;
  function buscarTMDB() {
    clearTimeout(buscaT);
    const q = S.add.q.trim();
    if (q.length < 2) { S.add.res = null; S.add.erro = ''; S.add.buscando = false; render(); return; }
    buscaT = setTimeout(async () => {
      const n = ++buscaN;
      S.add.buscando = true;
      render();
      try {
        const r = await api.get(`busca?q=${encodeURIComponent(q)}&tipo=${S.add.tipo}`);
        if (n !== buscaN) return;
        S.add.res = r.resultados;
        S.add.falhas = r.falhas || [];
        S.add.erro = '';
      } catch (err) {
        if (n !== buscaN) return;
        S.add.erro = err.message;
        S.add.res = null;
      }
      S.add.buscando = false;
      render();
    }, 400);
  }
  // o item de uma capa: da busca, da lista pronta ou da coleção aberta
  function itemDe(el) {
    const i = +el.dataset.i, o = el.dataset.o;
    return o === 'col' ? S.col.dados.itens[i] : o === 'busca' ? S.add.res[i] : o === 'lidos' ? S.add.lidos.res[i] : S.add.listas[S.add.lista + ':' + S.add.tipo].itens[i];
  }
  async function adicionarUm(r, situacao) {
    const tipo = r.tipo || (S.col && S.col.jogo ? 'jogo' : 'filme');
    const de = tipo === 'livro' ? { ol: r.ol, gb: r.gb, isbn: r.isbn } : { [tipo === 'jogo' ? 'igdb' : 'tmdb']: ref(Object.assign({ tipo }, r)) };
    const x = await api.post('titulo', Object.assign({ acao: 'adicionar', tipo, situacao }, de));
    trocar(x.titulo);
    r.ja = x.titulo.id;
    r.situacao = x.titulo.situacao;
    if (!x.novo) toast('Já estava na lista.');
    return x;
  }
  // o mesmo texto do ferramentas.texto_colecao (o CorrerIA)
  function textoColecao(r, situacao) {
    const jg = r.tipo === 'jogo', p = [];
    if (r.novos) p.push(`${r.novos} ${r.novos === 1 ? (jg ? 'jogo posto' : 'filme posto') : (jg ? 'jogos postos' : 'filmes postos')} na lista como ${sitN(r.tipo, situacao)}`);
    if (r.marcados) p.push(`${r.marcados} ${r.marcados === 1 ? 'marcado' : 'marcados'} como ${sitN(r.tipo, 'visto')}`);
    if (r.ja) p.push(`${r.ja} já ${r.ja === 1 ? 'estava' : 'estavam'} na lista`);
    if (r.fora) p.push(`${r.fora} ainda não ${r.fora === 1 ? 'saiu' : 'saíram'}`);
    return `${r.nome}: ${p.length ? p.join(', ') : 'nada a mudar'}.` + ('categoria' in r ? ` Categoria de todos: ${r.categoria || 'nenhuma'}.` : '');
  }
  const salvarBusca = () => guardar('odisseia-busca', JSON.stringify({ tipo: S.busca.tipo, situacao: S.busca.situacao, quem: S.busca.quem, categoria: S.busca.categoria, agora: S.busca.agora, ate: S.busca.ate }));

  /* ---------- a IA (0.7.0; o dono: "no topo das telas opções de chat e de falar igual os outros apps"; "toda a sorte de IA
     deve estar no OdisseIA"). A Conversa (a IA do Home Assistant com as ferramentas daqui: lê na hora, muda depois do Sim),
     o Falar (o microfone vira texto e vai para a Conversa), Escolher fotos (a IA vê a foto), a Memória da IA (a mesma de
     todos os apps) e o Uso da IA. Tudo só com Usar IA ligado e uma IA no Home Assistant. */
  const iaOn = () => !!(S.e && S.e.ajustes.ia && S.ia && S.ia.pronta);
  const falaOn = () => iaOn() && !!(S.ia.fala && S.ia.fala.pronta);
  const noCelular = () => { try { return matchMedia('(hover: none) and (pointer: coarse)').matches; } catch (e) { return false; } };
  function carregarIA(novo) {
    FALTA.delete('ia');
    return api.get('ia' + (novo ? '?novo=1' : '')).then(r => { S.ia = r; render(); }).catch(err => {
      if (err.semRede) faltou('ia', err, carregarIA);  // 0.75.2: a conexão volta, e a IA também (antes, só recarregando a página)
      S.ia = { ligada: S.e && S.e.ajustes.ia, pronta: false, motivo: err.semRede ? err.message : 'Não consegui ver a IA do Home Assistant. Toque em Verificar de novo.', entidades: [],
        fala: err.semRede ? { motivo: err.message, fora: true } : {} };  // fora: não se sabe; os passos de instalar não ajudam
      render();
    });
  }
  // a Conversa: o texto da IA com *negrito* e as listas com "- "
  function md(t) {
    const linhas = String(t || '').split('\n');
    let h = '', lista = false;
    const neg = s => esc(s).replace(/\*([^*\n]+)\*/g, '<b>$1</b>');
    for (const l of linhas) {
      const m = /^\s*[-•]\s+(.*)$/.exec(l);
      if (m) { if (!lista) { h += '<ul>'; lista = true; } h += `<li>${neg(m[1])}</li>`; continue; }
      if (lista) { h += '</ul>'; lista = false; }
      if (l.trim()) h += `<p>${neg(l)}</p>`;
    }
    return h + (lista ? '</ul>' : '');
  }
  /* 0.10.0 (o padrão da família): as perguntas prontas: 6 à vista e, em Editar perguntas, as Mais perguntas (20 modelos; um
     toque põe), guardadas no aparelho (odisseia-perguntas). Todas gerais, que valem em qualquer casa: nada de títulos,
     pessoas ou categorias inventadas (o pedido com o detalhe é o que a pessoa escreve). */
  const PERGUNTAS = ['O que tem de novo para ver?', 'Em que episódio paramos?', 'O que sai esta semana?', 'Me sugere um filme da nossa lista',
    'Quais jogos vão sair?', 'O que está em alta para ver?',
    'O que a casa viu este mês?', 'Quais séries estão em andamento?', 'O que tem em Quero ver?', 'Quais jogos estão em Quero jogar?',
    'Onde assistir o que está na lista?', 'Me sugere uma série para começar', 'Me sugere um jogo da nossa lista', 'Quais coleções estão pela metade?',
    'Qual série está mais perto do fim?', 'O que a casa viu por último?', 'Quantos títulos tem cada categoria?', 'Quais estreias valem a pena?',
    'Quais séries vão ter episódio novo?', 'O que está nos cinemas agora?', 'Quais são os mais bem avaliados para ver?', 'Me sugere algo para ver em família',
    'Quantos títulos a casa já concluiu?', 'Quais títulos estão sem categoria?', 'O que cada pessoa está vendo?', 'O que da lista está em algum streaming?',
    'O que estou lendo?', 'Me sugere um livro da nossa lista', 'Quantas páginas li este mês?'];
  const PERG_LIVROS = ['O que estou lendo?', 'Me sugere um livro da nossa lista', 'Quantas páginas li este mês?'];  // 0.50.0: com os livros ligados
  const PERG = 'odisseia-perguntas';
  const PERG_CONCLUIDOS = ['O que a casa viu este mês?', 'O que a casa viu por último?', 'Quantos títulos a casa já concluiu?'];
  function perguntas() {
    // 0.49.0: sem guardar o que foi concluído, as perguntas do que a casa já viu saem das Mais perguntas
    const pad = PERGUNTAS.slice(0, 6), v = lerJSON(PERG, null);
    const modelos = PERGUNTAS.slice(6).filter(q => (guarda() || !PERG_CONCLUIDOS.includes(q)) && (ligados().includes('livro') || !PERG_LIVROS.includes(q)));
    return { lista: Array.isArray(v) ? v.filter(x => typeof x === 'string' && x.trim()) : pad, pad, modelos };
  }
  // em Editar perguntas, as Perguntas prontas e as Mais perguntas fecham num toque no título (o aparelho lembra)
  const edCab = (k, icone, titulo, fechada) => `<button type="button" class="perg-h" data-a="perg-dobra" data-v="${k}" aria-expanded="${!fechada}">${ic(icone, 'ic-s')}<span>${esc(titulo)}</span>${ic('chev', 'ic-s seta')}</button>`;
  function blocoPerguntas() {
    const ed = S.ch.editando, F = lerJSON('odisseia-perguntas-fechadas', {});
    if (ed) {
      const mais = perguntas().modelos.filter(q => !ed.lista.includes(q));
      return `<div class="perg-ed">${edCab('prontas', 'nota', `Perguntas prontas (${ed.lista.length})`, F.prontas)}
        ${F.prontas ? '' : `${ed.lista.map((q, i) => `<div class="perg-lin"><textarea class="perg-txt" data-ed-i="${i}" rows="1" maxlength="120" data-size="off" aria-label="Mudar “${esc(q)}”">${esc(q)}</textarea><button class="perg-x" data-a="perg-tirar" data-v="${i}" aria-label="Tirar “${esc(q)}”" title="Tirar">${ic('x', 'ic-s')}</button></div>`).join('')}
        <div class="perg-nova"><textarea id="perg-nova" class="inp umalinha" rows="1" maxlength="120" placeholder="Nova pergunta" aria-label="Nova pergunta">${esc(ed.rascunho || '')}</textarea><button class="btn nova" data-a="perg-add">${ic('plus', 'ic-s')}Adicionar</button></div>`}
        ${mais.length ? `${edCab('mais', 'sparkles', `Mais perguntas (${mais.length})`, F.mais)}
          ${F.mais ? '' : mais.map(q => `<button class="perg-lin perg-modelo" data-a="perg-por" data-v="${esc(q)}" aria-label="Pôr “${esc(q)}”"><span>${esc(q)}</span>${ic('plus', 'ic-s')}</button>`).join('')}` : ''}
        <div class="acoes dois"><button class="btn out" data-a="perg-padrao">${ic('refresh', 'ic-s')}Padrão</button><button class="btn pri" data-a="perg-pronto">${ic('check', 'ic-s')}Pronto</button></div></div>`;
    }
    const { lista } = perguntas();
    return `${lista.length ? `<div class="conv-ideias">${lista.map(t => `<button class="btn" data-a="conv-ideia" data-v="${esc(t)}">${ic('sparkles', 'ic-s')}${esc(t)}</button>`).join('')}</div>` : ''}
      <button class="perg-abrir" data-a="perg-editar">${ic('nota', 'ic-s')}Editar perguntas</button>`;
  }
  // as perguntas prontas por cima da caixa (o ✨) e o Editar perguntas ocupam uma entrada no histórico: o Voltar fecha
  function abrirPerguntas(o) {
    const ja = S.ch.rapidas || S.ch.editando;
    Object.assign(S.ch, o);
    if (!ja && (S.ch.rapidas || S.ch.editando)) history.pushState(Object.assign({}, history.state, { painel: 1 }), '');
    pintarJanela();
  }
  function fecharPerguntas() {
    if (!(S.ch.rapidas || S.ch.editando)) return;
    if (history.state && history.state.painel) history.back();
    else { S.ch.rapidas = false; S.ch.editando = null; pintarJanela(); }
  }
  const MAX_FOTOS = 6;
  // o app do Home Assistant no Android perde o que se escolhe com multiple: lá, uma de cada vez (o Adicionar mais põe a próxima)
  const haAndroid = () => /Home Assistant\//.test(navigator.userAgent) && /Android/.test(navigator.userAgent);
  function folhaConversa() {
    const c = S.conv || { mensagens: [], pendente: null }, ch = S.ch, msgs = c.mensagens;
    const bolha = (m, i) => {
      const ult = i === msgs.length - 1;
      if (m.papel === 'eu') return `<div class="msg eu">${m.minis && m.minis.length > 1 ? `<div class="msg-minis">${m.minis.map(x => `<img class="msg-mini" src="${esc(x)}" alt="Foto" width="72" height="72" loading="lazy" decoding="async">`).join('')}</div>`
        : m.mini ? `<img class="msg-mini" src="${esc(m.mini)}" alt="Foto" width="96" height="96" loading="lazy" decoding="async">` : m.foto ? `<span class="msg-foto">${ic('image', 'ic-s')}${m.fotos > 1 ? `${m.fotos} fotos` : 'Foto'}</span>` : ''}${m.texto ? `<div class="msg-t">${esc(m.texto).replace(/\n/g, '<br>')}</div>` : ''}</div>`;
      return `<div class="msg ia${m.erro ? ' erro' : ''}"><div class="msg-t">${md(m.texto)}</div>${m.sim && ult && c.pendente ? `<div class="acoes dois msg-sim">
          <button class="btn out" data-a="conv-sim" data-v="0">${ic('x', 'ic-s')}Não</button><button class="btn pri" data-a="conv-sim" data-v="1">${ic('check', 'ic-s')}Sim</button></div>`
        : m.decidido ? `<p class="msg-dec">${m.decidido === 'sim' ? 'Você confirmou.' : 'Você disse não.'}</p>` : ''}</div>`;
    };
    const corpo = !S.conv && FALTA.has('conversa') ? faltaHtml('conversa') : !msgs.length && !ch.enviando
      ? `<div class="conv-vazia"><p class="lead">Pergunte sobre a lista da casa, peça para pôr ou marcar um título, ou mande a foto de um pôster.</p>
          ${blocoPerguntas()}</div>`
      : `<div class="conv-topo"><button class="btn fino" data-a="conv-nova"${ch.enviando ? ' disabled' : ''}>${ic('refresh', 'ic-s')}Nova conversa</button></div>
        <div class="msgs" aria-live="polite">${msgs.map(bolha).join('')}${ch.enviando ? `<div class="msg ia pensando"><span class="pontos"><i></i><i></i><i></i></span>Pensando…</div>` : ''}</div>`;
    const f = ch.fala, ouvindo = f === 'ouvindo' || f === 'abrindo';
    const vazio = !ch.texto.trim() && !ch.anexos.length;
    // 0.41.0 (o dono: "se eu coloco uma foto mesmo assim puder mandar um áudio junto?"): com foto e a caixa vazia, o Falar ao
    // lado do Enviar; o que se fala vai junto com as fotos
    const junto = ch.anexos.length && !ch.texto.trim() && falaOn() && !ouvindo && f !== 'entendendo'
      ? `<button class="conv-bt conv-falar2" data-a="conv-falar" aria-label="Falar: junto com as fotos"${ch.enviando ? ' disabled' : ''}>${ic('mic')}<span class="cb-n">Falar</span></button>` : '';
    const pri = f === 'entendendo' ? `<button class="conv-bt pri" disabled aria-label="Entendendo">${ic('hourglass')}<span class="cb-n">Entendendo</span></button>`
      : ouvindo ? `<button class="conv-bt pri gravando" id="conv-pri" data-a="conv-falar" aria-label="Pronto: enviar o que falei"${f === 'abrindo' ? ' disabled' : ''}>${ic('check')}<span class="cb-n">Pronto</span></button>`
      : vazio && falaOn() ? `<button class="conv-bt" id="conv-pri" data-a="conv-falar" aria-label="Falar"${ch.enviando ? ' disabled' : ''}>${ic('mic')}<span class="cb-n">Falar</span></button>`
      : `<button class="conv-bt pri" id="conv-pri" data-a="conv-enviar" aria-label="Enviar"${ch.enviando || vazio ? ' disabled' : ''}>${ic('send')}<span class="cb-n">Enviar</span></button>`;
    const rap = msgs.length && !ch.anexos.length && (ch.rapidas || ch.editando);
    // 0.41.0 (o dono: "Mesma coisa pode enviar vários arquivos de uma vez"): até 6 fotos; o Adicionar mais escolhe outras
    const anexos = ch.anexos.length ? `<div class="conv-anexos">${ch.anexos.map((a, i) => `<div class="conv-anexo"><img src="${esc(a.mini)}" alt="" width="36" height="36" decoding="async"><span>${esc(a.nome || 'Foto')}</span><button class="conv-bt" data-a="conv-tirar-foto" data-v="${i}" aria-label="Tirar ${esc(a.nome || 'a foto')}" tabindex="-1">${ic('x')}</button></div>`).join('')}${ch.anexos.length < MAX_FOTOS && !ouvindo && !ch.enviando ? `<button class="conv-mais" data-a="conv-foto">${ic('plus', 'ic-s')}Adicionar mais</button>` : ''}</div>` : '';
    const pe = `<div class="conv-pe">${rap ? `<div class="conv-rapidas">${blocoPerguntas()}</div>` : ''}${anexos}
      <div class="conv-linha">${ouvindo ? `<button class="conv-bt" data-a="conv-falar-x" aria-label="Cancelar">${ic('x')}<span class="cb-n">Cancelar</span></button>`
        : `<button class="conv-bt" data-a="conv-foto" aria-label="Escolher fotos"${ch.enviando ? ' disabled' : ''}>${ic('clip')}<span class="cb-n">Escolher fotos</span></button>`}
        <textarea id="conv-texto" class="inp" rows="1" data-size="off" maxlength="2000" enterkeyhint="${noCelular() ? 'enter' : 'send'}" placeholder="${ouvindo ? 'Ouvindo… toque em ✓ quando terminar' : f === 'entendendo' ? 'Entendendo…' : 'Pergunte ou peça'}" aria-label="Mensagem"${ouvindo || f ? ' disabled' : ''}>${esc(ch.texto)}</textarea>${msgs.length && !ouvindo && !ch.anexos.length ? `<button class="conv-bt${rap ? ' on' : ''}" data-a="perg-rapidas" aria-label="Perguntas prontas" title="Perguntas prontas" aria-expanded="${rap ? 'true' : 'false'}">${ic('sparkles')}<span class="cb-n">Perguntas prontas</span></button>` : ''}${junto}${pri}</div></div>`;
    return { titulo: 'Conversa', icone: 'chat', alta: true, corpo, pe, conversa: true };
  }
  function abrirConversa(falar) {
    if (!iaOn()) return;
    Object.assign(S.ch, { rapidas: false, editando: null });  // a Conversa abre sempre no chat (o padrão da família)
    if (!(S.folha && S.folha.tipo === 'conversa')) abrirFolha({ tipo: 'conversa' });
    S.ch.rolar = true;
    if (!S.conv) carregarConversa();
    render();
    if (falar) setTimeout(falarConversa, 120);
  }
  // 0.75.2: as mensagens de antes que não vieram: a frase na janela (era um aviso que sumia, e a Conversa parecia nova)
  function carregarConversa() {
    FALTA.delete('conversa');
    api.get('conversa').then(r => { S.conv = r; S.ch.rolar = true; }).catch(err => faltou('conversa', err, carregarConversa)).finally(render);
  }
  /* 0.77.2 (a revisão final): a resposta que se perde no caminho (o celular bloqueou com a IA pensando, a rede trocou, o endereço de
     fora da casa cortou a espera): o servidor já fez o que foi pedido e guardou. A tela manda de novo, com o mesmo número, e ele faz
     uma vez só (o uma_vez.py). Se nem assim vier, o texto volta para a caixa, e o Enviar leva o mesmo número */
  const CONV_ESPERAS = [600, 1800, 4000];
  let convPerdida = null;  // {oQue, pedido}: o que ficou sem resposta
  async function convMandar(rota, corpo, oQue) {
    oQue = JSON.stringify([rota, oQue]);
    const pedido = convPerdida && convPerdida.oQue === oQue ? convPerdida.pedido : Date.now().toString(36) + Math.random().toString(36).slice(2);
    for (let i = 0; ; i++) {
      try {
        const r = await api.post(rota, Object.assign({}, corpo, { pedido }));
        convPerdida = null;
        return r;
      } catch (err) {
        convPerdida = err.semRede ? { oQue, pedido } : null;
        if (!err.semRede || err.message === FORA_DO_AR.sessao || i >= CONV_ESPERAS.length) throw err;
        await new Promise(foi => setTimeout(foi, CONV_ESPERAS[i]));
      }
    }
  }
  async function enviarConversa(texto) {
    const ch = S.ch, t = String(texto != null ? texto : ch.texto).trim(), anexos = ch.anexos.slice();
    if (ch.enviando || (!t && !anexos.length)) return;
    const semAntes = !S.conv;  // 0.75.2: as de antes não vieram: se esta também não for, a frase continua ali
    S.conv = S.conv || { mensagens: [], pendente: null };
    S.conv.mensagens = S.conv.mensagens.map(m => Object.assign({}, m, { sim: false }));
    S.conv.mensagens.push(Object.assign({ papel: 'eu', texto: t }, anexos.length ? { foto: true, fotos: anexos.length, mini: anexos[0].mini, minis: anexos.map(a => a.mini) } : {}));
    S.conv.pendente = null;
    ch.texto = ''; ch.anexos = []; ch.enviando = true; ch.rolar = true;
    render();
    try {
      S.conv = await convMandar('conversa', Object.assign({ texto: t }, anexos.length ? { anexos: anexos.map(a => ({ tipo: a.tipo, b64: a.b64, mini: a.mini })) } : {}),
        [t, anexos.map(a => [a.nome, a.b64.length])]);
    } catch (err) {
      S.conv.mensagens.pop();
      if (semAntes) S.conv = null;
      ch.texto = t; ch.anexos = anexos;
      toast(err.message);
    }
    ch.enviando = false; ch.rolar = true;
    render();
    // uma mudança feita pela Conversa: a lista da tela vem de novo
    try { await conferirRev(); } catch (e) { /* depois, pela revisão */ }
  }
  // a foto: diminuída para 1600 px em JPEG (o que a IA lê bem), e a miniatura de 96 px para a conversa
  function encolher(img, max, q) {
    const k = Math.min(1, max / Math.max(img.naturalWidth || img.width, img.naturalHeight || img.height));
    const cv = document.createElement('canvas');
    cv.width = Math.max(1, Math.round((img.naturalWidth || img.width) * k)); cv.height = Math.max(1, Math.round((img.naturalHeight || img.height) * k));
    cv.getContext('2d').drawImage(img, 0, 0, cv.width, cv.height);
    return cv.toDataURL('image/jpeg', q);
  }
  // 0.41.0: várias de uma vez, até MAX_FOTOS, uma depois da outra
  function lerFotos(arquivos) {
    const arquivo = arquivos.shift();
    if (!arquivo) return;
    if (S.ch.anexos.length >= MAX_FOTOS) { toast(`Até ${MAX_FOTOS} fotos por mensagem.`); return render(); }
    if (!/^image\//.test(arquivo.type)) { toast('Escolha uma foto.'); return lerFotos(arquivos); }
    const url = URL.createObjectURL(arquivo), img = new Image();
    img.onload = () => {
      const grande = encolher(img, 1600, 0.85), mini = encolher(img, 96, 0.7);
      URL.revokeObjectURL(url);
      S.ch.anexos.push({ tipo: 'image/jpeg', b64: grande.split(',')[1], mini, nome: arquivo.name });
      render();
      lerFotos(arquivos);
    };
    img.onerror = () => { URL.revokeObjectURL(url); toast('Não consegui abrir a foto.'); lerFotos(arquivos); };
    img.src = url;
  }
  // 0.43.0 (o dono: "nas conversas não tem como o CTRL V anexar a foto que está no clipboard?"): com a caixa da Conversa à
  // vista e livre, as fotos coladas vão junto da próxima mensagem (como o Escolher fotos); o texto colado vai para a caixa
  document.addEventListener('paste', ev => {
    const t = $('#conv-texto');
    if (!t || t.disabled || S.ch.enviando) return;
    const fotos = Array.from((ev.clipboardData && ev.clipboardData.files) || []).filter(f => /^image\//.test(f.type));
    if (!fotos.length) return;
    ev.preventDefault();
    lerFotos(fotos);
  });
  /* o Falar: o microfone em PCM de 16 kHz, 16 bits, mono (o que a fala para texto do Home Assistant recebe, como o Assist;
     o mesmo dos outros apps). Pronto: vira texto no servidor (/api/fala) e vai como a pergunta. Até 2 minutos. */
  const TAXA = 16000, MAX_FALA = 120;
  function Gravador(nivel) {
    let pedacos = [], total = 0, taxa = TAXA, fluxo = null, ctx = null, fonte = null, no = null;
    const fechar = () => {
      try { if (no) no.onaudioprocess = null; if (fonte) fonte.disconnect(); if (no) no.disconnect(); } catch (e) { /* já fechado */ }
      if (fluxo) fluxo.getTracks().forEach(t => t.stop());
      if (ctx && ctx.state !== 'closed') ctx.close().catch(() => {});
      fluxo = ctx = fonte = no = null;
    };
    this.iniciar = async () => {
      const md = navigator.mediaDevices;
      if (!md || !md.getUserMedia) throw Object.assign(new Error('sem_api'), { name: 'NoApi' });
      fluxo = await md.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true, autoGainControl: true } });
      const AC = window.AudioContext || window.webkitAudioContext;
      try { ctx = new AC({ sampleRate: TAXA }); } catch (e) { ctx = new AC(); }
      if (ctx.state === 'suspended') await ctx.resume().catch(() => {});
      taxa = ctx.sampleRate;
      fonte = ctx.createMediaStreamSource(fluxo);
      no = ctx.createScriptProcessor(4096, 1, 1);
      no.onaudioprocess = ev => {
        const d = ev.inputBuffer.getChannelData(0);
        pedacos.push(new Float32Array(d)); total += d.length;
        let soma = 0;
        for (let i = 0; i < d.length; i += 4) soma += d[i] * d[i];
        if (nivel) nivel(Math.min(1, Math.sqrt(soma / (d.length / 4)) * 5));
      };
      fonte.connect(no); no.connect(ctx.destination);
    };
    this.parar = () => {
      fechar();
      const tudo = new Float32Array(total);
      let o = 0;
      for (const p of pedacos) { tudo.set(p, o); o += p.length; }
      pedacos = [];
      const r = taxa / TAXA, n = Math.floor(tudo.length / r), out = new Int16Array(n);
      for (let i = 0; i < n; i++) {
        const a = Math.floor(i * r), b = Math.max(a + 1, Math.min(tudo.length, Math.floor((i + 1) * r)));
        let s2 = 0;
        for (let j = a; j < b; j++) s2 += tudo[j];
        const v = Math.max(-1, Math.min(1, s2 / (b - a)));
        out[i] = v < 0 ? v * 0x8000 : v * 0x7fff;
      }
      return out;
    };
    this.cancelar = () => { fechar(); pedacos = []; total = 0; };
  }
  function erroMicrofone(err) {
    const n = (err && err.name) || '';
    // 0.60.0 (os textos da família, «sim, pode seguir»): os mesmos dos 8 apps
    if (n === 'NotAllowedError' || n === 'SecurityError') return 'O microfone está bloqueado para o Home Assistant. Libere no cadeado ao lado do endereço ou, no celular, nas permissões do app.';
    if (n === 'NotFoundError' || n === 'OverconstrainedError') return 'Não achei um microfone neste aparelho.';
    if (n === 'NotReadableError') return 'O microfone está sendo usado por outro app. Feche o outro e tente de novo.';
    if (n === 'NoApi') return window.isSecureContext === false
      ? 'O microfone só funciona com o Home Assistant num endereço seguro (https), como o do Home Assistant Cloud.'
      : 'Este navegador não deixa usar o microfone aqui.';
    console.error('Microfone:', err);  // 0.74.0: a frase do navegador vem em inglês: fica no registro da tela
    return 'Não consegui abrir o microfone. Tente de novo.';
  }
  let GRAV = null;
  async function falarConversa() {
    const ch = S.ch;
    if (ch.fala === 'ouvindo') {  // Pronto: o que falou vira texto e vai
      const g = GRAV;
      GRAV = null; clearTimeout(falarConversa.t);
      if (!g) { ch.fala = ''; return render(); }
      const pcm = g.parar();
      if (pcm.length < TAXA * 0.4) { ch.fala = ''; render(); return toast('Não ouvi nada. Toque no microfone e fale.'); }
      ch.fala = 'entendendo'; render();
      try {
        const r = await pedir('fala', { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: pcm.buffer });
        if (ch.fala !== 'entendendo') return;
        ch.fala = '';
        if (r && r.texto) return enviarConversa(r.texto);
        render();
      } catch (err) {
        if (ch.fala === 'entendendo') { ch.fala = ''; render(); }
        toast(err.message);
      }
      return;
    }
    if (ch.fala || ch.enviando) return;
    const g = new Gravador(nv => { const b = $('#conv-pri'); if (b) b.style.setProperty('--nivel', nv.toFixed(2)); });
    GRAV = g; ch.fala = 'abrindo'; render();
    try {
      await g.iniciar();
    } catch (err) {
      g.cancelar();
      if (GRAV === g) { GRAV = null; ch.fala = ''; render(); toast(erroMicrofone(err)); }
      return;
    }
    if (GRAV !== g) return g.cancelar();
    ch.fala = 'ouvindo'; render();
    falarConversa.t = setTimeout(() => S.ch.fala === 'ouvindo' && falarConversa(), MAX_FALA * 1000);
  }
  // 0.22.0: o Falar do alto abre o Adicionar ouvindo; o nome falado vira a busca (o ✓ ou o tempo acabando)
  // 0.27.0 (o dono: "se eu clico em adicionar dentro da lista de compras ele deve já sugerir por padrão a lista de compras…
  // vale para todos os apps"): o Adicionar abre no tipo da tela: o Tipo dos Filtros do Buscar ou a aba do Concluídos
  const tipoDaTela = () => {
    const t = S.tela === 'buscar' ? S.busca.tipo : S.tela === 'vistos' ? S.hist : '';
    return ligados().length > 1 && ligados().includes(t) ? t : '';
  };
  function abrirAdicionar(tipo) {
    S.add = { q: '', tipo: tipo || tipoDaTela(), res: null, erro: '', buscando: false, lista: guardada('odisseia-lista') || 'alta', listas: {}, fala: '' };
    abrirFolha({ tipo: 'adicionar' });
  }
  let GRAV_ADD = null;
  async function falarAdicionar() {
    const a = S.add;
    if (!a) return;
    if (a.fala === 'ouvindo') {
      const g = GRAV_ADD;
      GRAV_ADD = null; clearTimeout(falarAdicionar.t);
      if (!g) { a.fala = ''; return render(); }
      const pcm = g.parar();
      if (pcm.length < TAXA * 0.4) { a.fala = ''; render(); return toast('Não ouvi nada. Toque no microfone e fale.'); }
      a.fala = 'entendendo'; render();
      try {
        const r = await pedir('fala', { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: pcm.buffer });
        if (S.add !== a || a.fala !== 'entendendo') return;
        a.fala = '';
        const t = String((r && r.texto) || '').trim().replace(/[.!?]+$/, '');
        if (!t) { render(); return toast('Não entendi. Toque no microfone e fale de novo.'); }
        if (S.folha && S.folha.tipo === 'falar') S.folha.tipo = 'adicionar';  // a janela Falar vira o Adicionar, com o que se falou
        a.q = t; render(); buscarTMDB();
      } catch (err) {
        if (a.fala === 'entendendo') { a.fala = ''; render(); }
        toast(err.message);
      }
      return;
    }
    if (a.fala) return;
    const g = new Gravador(nv => {
      const b = $('#voz-mic'), tp = $('#voz-tempo');
      if (b) b.style.setProperty('--nivel', nv.toFixed(2));
      if (tp && a.fala === 'ouvindo') tp.textContent = tempoFala();
    });
    GRAV_ADD = g; a.fala = 'abrindo'; render();
    try {
      await g.iniciar();
    } catch (err) {
      g.cancelar();
      if (GRAV_ADD === g) { GRAV_ADD = null; a.fala = ''; render(); toast(erroMicrofone(err)); }
      return;
    }
    if (GRAV_ADD !== g) return g.cancelar();
    a.fala = 'ouvindo'; a.falaIni = Date.now(); render();
    falarAdicionar.t = setTimeout(() => S.add === a && a.fala === 'ouvindo' && falarAdicionar(), MAX_FALA * 1000);
  }
  function pararFalaAdd() {
    clearTimeout(falarAdicionar.t);
    if (GRAV_ADD) GRAV_ADD.cancelar();
    GRAV_ADD = null;
    if (S.add && S.add.fala) S.add.fala = '';
  }
  function pararFala() {  // Cancelar, fechar a Conversa ou sair do app: o que estava ouvindo some
    clearTimeout(falarConversa.t);
    if (GRAV) GRAV.cancelar();
    GRAV = null;
    if (S.ch.fala) S.ch.fala = '';
  }
  document.addEventListener('visibilitychange', () => {
    if (document.hidden && S.ch.fala) { pararFala(); render(); }
    if (document.hidden && S.add && S.add.fala) { pararFalaAdd(); render(); }
  });

  /* Configurações › Integrações: IA, Memória da IA, Falar e Uso da IA (os textos dos outros apps) */
  // 0.59.0: o Claude e o Gemini do CorrerIA (central_ia.py): o mesmo nome em todos os apps
  const IA_CENTRAL = { 'correria.claude': 'Claude pelo CorrerIA', 'correria.gemini': 'Gemini pelo CorrerIA' };
  const usd = v => `US$ ${(v >= 0.01 ? v.toFixed(2) : v.toFixed(4)).replace('.', ',')}`;
  const nomeIA = id => { if (IA_CENTRAL[id]) return IA_CENTRAL[id]; const e = ((S.ia && S.ia.entidades) || []).find(x => x.id === id); return e ? e.nome : id || 'a padrão do Home Assistant'; };
  function cardIA() {
    const a = S.e.ajustes, i = S.ia, on = a.ia;
    const chave = `<div class="linha-sw"><div><b>${ic('sparkles', 'ic-s')}Usar IA</b><span>Você pergunta e pede à IA, fala em vez de digitar e manda a foto de um pôster.</span></div>
      <button class="sw${on ? ' on' : ''}" data-a="aj" data-k="ia" role="switch" aria-checked="${on}" aria-label="Usar IA"></button></div>`;
    if (!on) return card('ia', 'sparkles', 'IA', `<p class="lead">Usa a IA do Home Assistant ou o Claude e o Gemini pelo CorrerIA.</p>${chave}`);
    // 0.59.0: o Claude ou o Gemini do CorrerIA que saiu: o porquê no alto do cartão (i.saiu), e ele fica na caixa
    const st = !i ? ['manual', 'Verificando a IA do Home Assistant…'] : i.pronta ? ['', `Pronta. Usando ${esc(nomeIA(i.conversa))}.`] : ['erro', esc(i.motivo || 'A IA não está pronta.')];
    const saiu = i && i.pronta && i.saiu ? `<p class="status erro">${esc(i.saiu)}</p>` : '';
    const ents = (i && i.entidades) || [];
    // a de pesquisar «Igual à de conversar» com a de conversar pelo CorrerIA que não pesquisa: ela não busca na web.
    // 0.64.0: com o CorrerIA que pesquisa, a nota fala só das do Home Assistant (a frase do GerencIA 1.173.0)
    const nota = IA_CENTRAL[a.ia_conversa] && !a.ia_pesquisa && !ents.some(e => e.id === a.ia_conversa && e.pesquisar)
      ? `O ${IA_CENTRAL[a.ia_conversa]} não pesquisa na internet: escolha aqui uma do Home Assistant com a busca na web.`
      : ents.some(e => e.central && e.pesquisar) ? 'Para pesquisar, as IAs do Home Assistant precisam da busca na web ligada lá.'
      : 'Para pesquisar, a IA precisa da busca na web ligada no Home Assistant.';
    // 0.59.0: com o CorrerIA ligado, o Claude e o Gemini de lá também; o que saiu fica escolhido, só com o nome (um sufixo
    // cortava na caixa do celular de 390 px), nunca outra no lugar. 0.64.0 (o dono: «nao aparece a opção no pesquisar na
    // internet para o claude direto pelo correria»): na de pesquisar, os de lá só com o CorrerIA que pesquisa
    const op = (k, primeira, soImagem, pesquisa) => {
      const lista = pesquisa ? ents.filter(e => !e.central || e.pesquisar) : ents, sel = a[k] || '';
      return `<option value="">${primeira}</option>${lista.map(e => `<option value="${esc(e.id)}"${e.id === sel ? ' selected' : ''}${soImagem && !e.imagens ? ' disabled' : ''}>${esc(e.nome)}${soImagem && !e.imagens ? ' (só texto)' : ''}</option>`).join('')}`
        + (IA_CENTRAL[sel] && !lista.some(e => e.id === sel) ? `<option value="${esc(sel)}" selected>${esc(IA_CENTRAL[sel])}</option>` : '');
    };
    return card('ia', 'sparkles', 'IA', `<p class="lead">Usa a IA do Home Assistant ou o Claude e o Gemini pelo CorrerIA.</p>${chave}
      <div class="sub-box"><p class="status ${st[0]}">${st[1]}</p>${saiu}
        <div class="campo">${lbl('chat', 'Para conversar', 'ia-conversa')}<select id="ia-conversa" class="inp select" data-aj-sel="ia_conversa">${op('ia_conversa', 'Padrão do Home Assistant')}</select></div>
        <div class="campo">${lbl('image', 'Para ler fotos', 'ia-fotos')}<select id="ia-fotos" class="inp select" data-aj-sel="ia_fotos">${op('ia_fotos', 'Igual à de conversar', true)}</select></div>
        <div class="campo">${lbl('search', 'Para pesquisar na internet', 'ia-pesquisa')}<select id="ia-pesquisa" class="inp select" data-aj-sel="ia_pesquisa">${op('ia_pesquisa', 'Igual à de conversar', false, true)}</select></div>
        <p class="nota">${nota}</p></div>
      <div class="acoes"><button class="btn out" data-a="ia-verificar">${ic('refresh', 'ic-s')}Verificar de novo</button></div>`);
  }
  function carregarMem() {
    S.memPedida = true;
    FALTA.delete('memoria');
    api.get('memoria-ia').then(r => { S.mem = r; }).catch(err => faltou('memoria', err, carregarMem)).finally(render);
  }
  function cardMemoria() {
    if (!S.mem && !S.memPedida) carregarMem();
    const lista = (S.mem && S.mem.lista) || [];
    const quando = x => { const t = /^(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d)/.exec(x.em || ''); return [t ? `${t[3]}/${t[2]}/${t[1]} ${t[4]}:${t[5]}` : '', x.app, x.quem].filter(Boolean).join(' · '); };
    return card('memoria-ia', 'sparkles', 'Memória da IA', `<p class="lead">O que você escreve aqui a IA lembra em toda conversa, em todos os apps.</p>
      <div class="campo">${lbl('texto', 'O que lembrar', 'mem-texto')}<textarea id="mem-texto" class="inp umalinha" rows="1" maxlength="240" placeholder="A Ana não gosta de filme de terror"></textarea></div>
      <div class="acoes"><button class="btn nova" data-a="mem-add">${ic('plus', 'ic-s')}Adicionar na memória</button></div>
      ${lista.length > 1 ? campoBusca('mem', 'Procurar na memória') : ''}
      ${!S.mem ? FALTA.has('memoria') ? faltaHtml('memoria') : '<p class="lead mem-vazio">Carregando…</p>' : lista.length ? `<ul class="mem-lista">${lista.map(x => `<li><span><b>${esc(x.texto)}</b><small>${esc(quando(x))}</small></span>
        <button class="icbtn" data-a="mem-del" data-v="${esc(x.id)}" tabindex="-1" aria-label="Apagar">${ic('trash')}</button></li>`).join('')}</ul>` : ''}`);
  }
  // 0.82.0 (o dono, com a lista de ideias: "Os 8 juntos / Pode fazer essa sessão inteira"): o Gemini do CorrerIA na Fala para
  // texto; a tela diz para onde o áudio vai
  const FALA_GOOGLE = 'O áudio vai para o Google. No nível grátis, o Google usa o áudio para melhorar os produtos dele.';
  function cardFalar() {
    // 0.9.0 (o dono: "cadê a opção para alterar o falar igual os outros apps?"): a Fala para texto, Automático ou um motor
    const f = (S.ia && S.ia.fala) || null, escolha = S.e.ajustes.fala || '', ops = (f && f.opcoes) || [];
    const st = !f ? ['manual', 'Verificando…', ''] : f.pronta && !S.ia.pronta ? ['manual', 'Sem fala para texto', 'Só com a IA pronta.']
      : f.pronta ? ['', 'Pronto para ouvir', `Transcreve com ${esc(f.nome || 'a fala para texto do Home Assistant')}.${f.escolha_sumiu ? ' O escolhido não foi encontrado: usando o automático.' : ''}`]
      : ['erro', 'Sem fala para texto', f.sem_motor ? 'Veja abaixo como ligar.' : esc(f.motivo || '')];
    const auto = f && f.automatico ? `: ${esc(f.automatico)}` : '';
    return card('falar', 'mic', 'Falar', `<p class="lead">Quem transforma a sua fala em texto, na Conversa.</p>
      <p class="status ${st[0]}"><span><b>${st[1]}</b>${st[2] ? ` · ${st[2]}` : ''}</span></p>
      ${ops.length ? `<div class="campo">${lbl('mic', 'Fala para texto', 'fala-motor')}<select id="fala-motor" class="inp select" data-aj-sel="fala" aria-label="Fala para texto">
        <option value="">Automático${auto}</option>${ops.map(o => `<option value="${esc(o.id)}"${o.id === escolha ? ' selected' : ''}>${esc(o.nome)}</option>`).join('')}</select>${escolha === 'correria.gemini' && !f.escolha_sumiu ? `<p class="ajuda">${FALA_GOOGLE}</p>` : ''}</div>` : ''}
      <div class="acoes"><button class="btn out" data-a="ia-verificar">${ic('refresh', 'ic-s')}Verificar de novo</button></div>
      ${f && !f.pronta && !f.fora ? `<div class="passos-box"><b>Como configurar</b><ol class="passos">
        <li>Com o ${site('https://www.nabucasa.com/', 'Home Assistant Cloud')}, a fala para texto já vem pronta.</li>
        <li>Sem ele, instale o app Whisper e aceite a integração que o Home Assistant oferecer. Ele é de graça e roda em casa.</li>
        <li>Volte aqui, toque em Verificar de novo e escolha o motor na lista.</li></ol></div>` : ''}`);
  }
  // 0.68.1 (o dono: "tudo que chama a IA precisa ter um nome claro do que é"; "precisa indicar corretamente em todos os
  // cenários e apps com uso de IA"): cada tipo que o servidor grava (o tipo do ia_chamar) com o nome do que é e de onde vem
  const USO_TIPO = { conversa: 'Conversa por chat', foto: 'Conversa por chat com foto', pesquisa: 'Conversa por chat e pesquisa na internet', novidades: 'Novidades dos jogos', mensagem: 'Títulos da mensagem colada', foto_titulos: 'Títulos da foto', voz: 'Passar a fala para texto' };
  const USO_RES = { ok: '', cota: 'Recusado pelo limite', formato: 'Resposta que não deu para ler', erro: 'Com erro' };  // 0.60.0: «cota» vira «limite»
  const DIA_SEM = ['dom', 'seg', 'ter', 'qua', 'qui', 'sex', 'sáb'];
  // 0.60.0 (o dono: "organizar isso aqui, olha a zona"): o custo dos pedidos pelo CorrerIA em três quadros, como os de
  // cima, e a lista do mês por tipo, como o custoUso do CorrerIA; sem custo, nada
  const usdCurto = n => n > 0 && n < 0.01 ? 'menos de US$ 0,01' : 'US$ ' + (Math.round(n * 100) / 100).toFixed(2).replace('.', ',');
  function custoUso(u) {
    const v = [u.hoje, u.semana, u.mes].map(t => (t && t.custo_usd) || 0);
    if (!v.some(n => n > 0)) return '';
    const quadro = (k, n) => `<div class="uso-tile din"><span class="uk">${k}</span>${n > 0 && n < 0.01 ? '<span class="v">US$ 0</span><span class="s">menos de 1 centavo</span>' : `<span class="v">${usdCurto(n)}</span>`}</div>`;
    const tipos = Object.entries((u.mes && u.mes.custo_tipos) || {}).sort((a, b) => b[1].usd - a[1].usd);
    return `<div class="uso-sec">${ic('wallet', 'ic-s')}Custo pelo CorrerIA</div>
      <div class="uso-tiles">${quadro('Hoje', v[0])}${quadro('7 dias', v[1])}${quadro('Este mês', v[2])}</div>
      ${tipos.length ? `<ul class="uso-custo" aria-label="Custo neste mês">${tipos.map(([k, t]) => `<li><b>${esc('OdisseIA: ' + (USO_TIPO[k] || k))}</b><span class="v">${usdCurto(t.usd)}</span><span class="t">${milTokens(t.tokens)} tokens</span></li>`).join('')}</ul>` : ''}`;
  }
  const milTokens = n => n >= 1000 ? `${(n / 1000).toFixed(n >= 10000 ? 0 : 1).replace('.', ',')} mil` : String(Math.round(n || 0));
  // 0.10.0 (o padrão da família): onde ver o consumo e o saldo de cada IA em uso, uma linha por provedor, com o site
  // 0.60.0 (T4 da revisão de textos): o Gemini sem o «o site é em inglês», com o «limite» no lugar da «cota»
  const PROVEDORES_IA = [
    [/google|gemini/, () => `Gemini: veja o consumo e o limite no ${site('https://aistudio.google.com/', 'Google AI Studio')}, em Dashboard › Usage. O saldo fica em Billing.`],
    [/openai|chatgpt|gpt/, () => `OpenAI: veja o consumo e o custo em ${site('https://platform.openai.com/usage', 'platform.openai.com/usage')}.`],
    [/anthropic|claude/, () => `Claude: veja o consumo e o custo no ${site('https://platform.claude.com/usage', 'Claude Console')}. O saldo fica em ${site('https://platform.claude.com/settings/billing', 'Billing')}.`],
  ];
  // 0.59.0: o Claude e o Gemini pelo CorrerIA usam a chave de lá: o consumo e o limite de cada app ficam no CorrerIA.
  // 0.60.0 (o dono: "quando coloquei as opções DIRETO na ia ele deixou somente aquele informativo lá embaixo, que é o certo
  // … ajustar em todos os apps"): as IAs em uso são as de cada uso (a de ler fotos e a de pesquisar, vazias, são a de
  // conversar; a de pesquisar pelo CorrerIA não pesquisa). Todas pelo CorrerIA: só a nota do CorrerIA (as chamadas de antes
  // não contam). A nota de cada provedor só para a IA que o app chama pelo Home Assistant; sem provedor conhecido, nenhuma
  // nota (T5 da revisão de textos)
  function provedoresIA(u) {
    const ents = ((S.ia && S.ia.entidades) || []).filter(e => !e.central), aj = S.e.ajustes;
    const conv = aj.ia_conversa || '', foto = aj.ia_fotos || conv, pesq = aj.ia_pesquisa || conv;
    const emUso = IA_CENTRAL[pesq] ? [conv, foto] : [conv, foto, pesq];
    const todas = emUso.every(id => IA_CENTRAL[id]) ? emUso : [...emUso, ...((u && u.ultimas) || []).map(c => c.ia)];
    const central = todas.some(id => IA_CENTRAL[id]) ? '<p class="nota uso-nota">Claude e Gemini pelo CorrerIA: o consumo e o custo ficam no Uso da IA do CorrerIA; o limite de cada app, em Chaves para os apps.</p>' : '';
    const ids = todas.filter(id => !IA_CENTRAL[id]);
    if (!ids.length) return dobraOnde(central);
    const de = id => { const e = ents.find(x => x.id === id); return e ? `${e.id} ${e.nome}` : (id || ''); };
    const acha = t => PROVEDORES_IA.filter(([re]) => re.test(String(t).toLowerCase()));
    let achados = acha(ids.map(de).join(' '));
    if (!achados.length) {  // na padrão do Home Assistant: o provedor das IAs de lá, se for um só
      const todos = new Set(ents.flatMap(e => acha(`${e.id} ${e.nome}`)));
      if (todos.size === 1) achados = [...todos];
    }
    return dobraOnde(central + achados.map(([, nota]) => `<p class="nota uso-nota">${nota()}</p>`).join(''));
  }
  // 0.68.1 (o dono: "coloca isso dentro de uma sessão de informação retrátil para não aparecer sempre sem necessidade"): as
  // notas de onde ver numa dobra como a dos Últimos pedidos, fechada de início; aberta ou fechada, só a sessão lembra
  // (S.usoOndeAberto, como no CorrerIA 1.152.0). Sem nota, sem dobra
  function dobraOnde(notas) {
    return notas ? `<details class="uso-ult uso-onde"${S.usoOndeAberto ? ' open' : ''}><summary>${ic('chev', 'ic-s')}${ic('info', 'ic-s')}Onde ver o consumo e o saldo</summary>${notas}</details>` : '';
  }
  function carregarUso() {
    S.usoPedido = true;
    FALTA.delete('uso');
    api.get('uso').then(r => { S.uso = r; }).catch(err => faltou('uso', err, carregarUso)).finally(render);
  }
  function cardUso() {
    if (!S.uso && !S.usoPedido) carregarUso();
    const u = S.uso;
    let corpo;
    if (!u) corpo = FALTA.has('uso') ? faltaHtml('uso') : '<p class="status manual">Carregando…</p>';
    else if (!u.hoje || !(u.dias || []).length || !u.dias.some(x => x.chamadas) && !(u.ultimas || []).length) corpo = '<p class="status manual">Sem dados de uso ainda.</p>';
    else {
      const sub = t => t.cota ? `<span class="s alerta">${t.cota} ${t.cota > 1 ? 'recusados' : 'recusado'} pelo limite</span>` : t.erros ? `<span class="s alerta">${t.erros} com erro</span>` : `<span class="s">≈ ${milTokens(t.tokens)} tokens</span>`;
      const tile = (k, t) => `<div class="uso-tile"><span class="uk">${k}</span><span class="v">${t.chamadas || 0}</span>${sub(t)}</div>`;
      const max = Math.max(1, ...u.dias.map(x => x.chamadas || 0));
      const hoje = u.dias[u.dias.length - 1].dia;
      if (!S.usoDia || !u.dias.some(x => x.dia === S.usoDia)) S.usoDia = hoje;
      const nomeDia = d => d === hoje ? 'hoje' : DIA_SEM[new Date(d + 'T12:00:00').getDay()];
      const diaLongo = d => d === hoje ? 'Hoje' : `${nomeDia(d)[0].toUpperCase() + nomeDia(d).slice(1)}, ${d.slice(8, 10)}/${d.slice(5, 7)}`;
      const resto = x => `${x.erros ? `, ${x.erros} com erro` : ''}${x.cota ? `, ${x.cota} ${x.cota > 1 ? 'recusados' : 'recusado'} pelo limite` : ''}`;
      const barras = u.dias.map(x => {
        const lab = `${diaLongo(x.dia)}: ${plural(x.chamadas || 0, 'pedido', 'pedidos')}${resto(x)}`;
        return `<button class="uso-bar" data-a="uso-dia" data-v="${esc(x.dia)}" aria-pressed="${x.dia === S.usoDia}" aria-label="${esc(lab)}" title="${esc(lab)}"><i style="height:${x.chamadas ? Math.max(4, Math.round(x.chamadas / max * 100)) : 0}%"></i></button>`;
      }).join('');
      const sel = u.dias.find(x => x.dia === S.usoDia);
      const ult = (u.ultimas || []).map(c => `<li><b>${esc(USO_TIPO[c.tipo] || c.tipo)}</b><span>${esc(nomeIA(c.ia))}</span>${USO_RES[c.resultado] ? `<span class="r-erro">${esc(USO_RES[c.resultado])}</span>` : ''}
        <span class="t">${esc(String(c.segundos).replace('.', ','))} s · ${IA_CENTRAL[c.ia] && c.resultado === 'ok' ? '' : '≈ '}${milTokens(c.tokens)} tokens${c.custo_usd > 0 ? ` · ${usd(c.custo_usd)}` : ''} · ${esc((c.quando || '').slice(8, 10))}/${esc((c.quando || '').slice(5, 7))} ${esc((c.quando || '').slice(11, 16))}</span>${c.erro ? `<span class="uso-motivo">${esc(c.erro)}</span>` : ''}</li>`).join('');
      // 0.60.0 (o dono, com o print do Uso da IA do CorrerIA: "organizar isso aqui, olha a zona"; "gostei, pode seguir assim
      // no uso da ia para todos os apps"): como o cardUso do CorrerIA, cada parte com o título dela e o seu vão: os números,
      // as barras (um toque mostra o dia embaixo), o Custo (só com custo), as notas numa dobra e, por último, os Últimos
      // pedidos. 0.68.1 (o dono: "agora que tem o agrupar que mostra token e número de pedidos, isso aqui me pareceu
      // desnecessário, não acha? tirar fora esse em 7 dias de todos os apps"): sem o Em 7 dias com os tipos
      // 0.73.0 (o dono: "Uso da IA nas configurações deixar em uma linha só ela inteira separando histórico e consultas em 2
      // colunas para melhor organização, vale para todos os apps"): no computador, o cartão na largura toda das Configurações,
      // o histórico (os números, as barras, o custo e as notas) à esquerda e os Últimos pedidos à direita, abertos de início
      const ultAberto = S.usoAberto ?? matchMedia('(min-width: 1000px)').matches;
      corpo = `<div class="uso-cols"><div class="uso-hist"><div class="uso-tiles">${tile('Hoje', u.hoje)}${tile('7 dias', u.semana)}${tile('Este mês', u.mes)}</div>
        <div class="uso-chart" role="group" aria-label="Pedidos à IA nos últimos 7 dias">${barras}</div>
        <div class="uso-dias" aria-hidden="true">${u.dias.map(x => `<span>${nomeDia(x.dia)}</span>`).join('')}</div>
        ${/* 0.75.1: só do outro dia escolhido: os números de hoje já estão no quadro */ sel.dia === hoje ? '' : `<p class="uso-cap" aria-live="polite">${diaLongo(sel.dia)}: <b>${plural(sel.chamadas || 0, 'pedido', 'pedidos')}</b>${resto(sel)}.</p>`}
        ${custoUso(u)}
        ${provedoresIA(u)}</div>
        <div class="uso-cons"><details class="uso-ult"${ultAberto ? ' open' : ''}><summary>${ic('chev', 'ic-s')}${ic('clock', 'ic-s')}Últimos pedidos${(u.ultimas || []).length ? ` (${u.ultimas.length})` : ''}</summary><ul>${ult || '<li>Nenhum pedido.</li>'}</ul></details></div></div>`;
      // 0.60.0 (o dono: "esse ultimas chamadas está fora do padrão do correria, alem disso deixa ele lá no final, abaixo do
      // ultimo texto informativo"): os Últimos pedidos por último, depois das notas, como no CorrerIA (a seta que gira e o
      // relógio; o número só com pedidos); «chamada» vira «pedido» e «cota» vira «limite»
    }
    // 0.60.0 (T3 da revisão de textos): o texto de cima diz para que serve; o «≈» dos números já diz que é estimado
    return card('uso-ia', 'chart', 'Uso da IA', `<p class="lead">Quantas vezes o app usou a IA, dia a dia.</p>${corpo}`);
  }

  function vCat(v) {
    S.vcat[S.hist] = v; const ab = VISTOS.find(([k]) => k === S.hist && ligados().includes(k)); if (!ab) S.vcat[(VISTOS.find(([k]) => ligados().includes(k)) || [''])[0]] = v; guardar('odisseia-vistos-cat', JSON.stringify(S.vcat)); render();
  }
  const ACOES = {
    // 0.7.0: a IA
    conversa: () => abrirConversa(),
    'uso-dia': el => { S.usoDia = el.dataset.v; render(); },
    'falar-top': () => abrirFalar(),
    'voz-mic': () => falarAdicionar(),
    'voz-pronto': () => falarAdicionar(),
    'conv-ideia': el => { const t = el.dataset.v; if (S.ch.rapidas || S.ch.editando) fecharPerguntas(); enviarConversa(t); },
    'perg-rapidas': () => (S.ch.rapidas || S.ch.editando ? fecharPerguntas() : abrirPerguntas({ rapidas: true })),
    'perg-editar': () => abrirPerguntas({ editando: { lista: perguntas().lista.slice(), rascunho: '' } }),
    'perg-dobra': el => { const F = lerJSON('odisseia-perguntas-fechadas', {}); F[el.dataset.v] = !F[el.dataset.v]; guardar('odisseia-perguntas-fechadas', JSON.stringify(F)); pintarJanela(); },
    'perg-por': el => { if (!S.ch.editando.lista.includes(el.dataset.v)) S.ch.editando.lista.push(el.dataset.v); pintarJanela(); },
    'perg-tirar': el => { S.ch.editando.lista.splice(Number(el.dataset.v), 1); pintarJanela(); },
    'perg-add': () => {
      const ed = S.ch.editando, t = (ed.rascunho || '').trim();
      if (!t) { const x = $('#perg-nova'); if (x) x.focus(); return; }
      ed.lista.push(t); ed.rascunho = ''; pintarJanela();
    },
    'perg-padrao': () => { guardar(PERG, 'null'); S.ch.editando = { lista: perguntas().pad.slice(), rascunho: '' }; pintarJanela(); },
    'perg-pronto': () => {
      // uma pergunta mudada vale como ficou; uma apagada até ficar vazia sai; as do app (as 6 de início) seguem o app
      const ed = S.ch.editando, t = (ed.rascunho || '').trim(), lista = ed.lista.map(q => String(q || '').trim()).filter(Boolean).concat(t ? [t] : []);
      guardar(PERG, lista.join('\n') === perguntas().pad.join('\n') ? 'null' : JSON.stringify(lista));
      fecharPerguntas();
    },
    'conv-enviar': () => enviarConversa(),
    'conv-falar': () => falarConversa(),
    'conv-falar-x': () => { pararFala(); render(); },
    'conv-foto': () => { const i = $('#conv-foto-arquivo'); i.multiple = !haAndroid(); escolherArquivo(i); },
    'conv-tirar-foto': el => { S.ch.anexos.splice(+el.dataset.v || 0, 1); render(); },
    'conv-nova': async () => { try { S.conv = await api.post('conversa/nova', {}); S.ch.texto = ''; S.ch.anexos = []; render(); } catch (err) { toast(err.message); } },
    'conv-sim': async el => {
      try { S.conv = await convMandar('conversa/sim', { sim: el.dataset.v === '1' }, [el.dataset.v, S.conv && S.conv.mensagens.length]); S.ch.rolar = true; render(); } catch (err) { toast(err.message); return; }
      if (el.dataset.v === '1') { try { await conferirRev(); } catch (e) { /* depois */ } }
    },
    'ia-verificar': () => { S.ia = null; render(); carregarIA(true); },
    'mem-add': async () => {
      const t = ($('#mem-texto') || {}).value || '';
      if (!t.trim()) { const x = $('#mem-texto'); if (x) x.focus(); return; }
      try { S.mem = await api.post('memoria-ia', { acao: 'nova', texto: t }); $('#mem-texto').value = ''; render(); toast('Guardado na Memória da IA'); } catch (err) { toast(err.message); }
    },
    'mem-del': async el => { try { S.mem = await api.post('memoria-ia', { acao: 'apagar', id: el.dataset.v }); render(); } catch (err) { toast(err.message); } },
    ir: el => ir(el.dataset.v),
    'lado-dobrar': () => dobrarLado(),
    voltar: () => history.back(),
    // abre nas listas prontas, sem o foco no campo (o teclado não sobe por cima delas)
    // 0.21.0 (PADROES.md: "o Adicionar do meio sabe onde está"): em Mais › Categorias, uma categoria nova
    adicionar: () => {
      if (S.tela === 'categorias') {
        const k = ligados()[0];
        S.catf = { nome: '', cor: corLivre(S.e.categorias[k] || []), k };
        abrirFolha({ tipo: 'categoria', k, id: '', escolher: !unicas() && ligados().length > 1 });
        return;
      }
      abrirAdicionar(); },
    fechar: () => guardaFechar(),
    'bq-limpar': el => { S.bq = Object.assign({}, S.bq, { [el.dataset.v]: '' }); render(); const i = $('#bq-' + el.dataset.v); if (i) i.focus(); },
    'sair-ficar': () => { S.sair = false; render(); },
    'sair-nada': () => {},
    'sair-descartar': () => { S.sair = false; fecharFolha(); },
    'sair-salvar': () => { S.sair = false; const b = $(`#janela [data-a="${{ lote: 'lote-aplicar', mao: 'mao-salvar' }[S.folha && S.folha.tipo] || 'cat-salvar'}"]`); if (b) ACOES[b.dataset.a](b); else render(); },
    abrir: el => abrirFolha({ tipo: 'titulo', id: el.dataset.id, nov: !!el.closest('#para-ler, #nov-jogos') }),  // 0.78.0: do Agora e das Pesquisas da IA, direto nas novidades
    'add-tipo': el => { S.add.tipo = el.dataset.v; if (S.add.q.trim().length >= 2) { S.add.res = null; buscarTMDB(); } render(); },
    'add-lista': el => { S.add.lista = el.dataset.v; guardar('odisseia-lista', S.add.lista); render(); },
    'add-mais': () => carregarLista(true),
    'add-limpar': () => { Object.assign(S.add, { q: '', res: null, erro: '', falhas: [] }); render(); const i = $('#add-q'); if (i) i.focus(); },
    'add-de-novo': () => {  // 0.74.0: a busca ou a lista pronta que não veio (ou veio pela metade)
      const a = S.add;
      Object.assign(a, { erro: '', falhas: [] });
      if (a.q.trim().length >= 2) { a.res = null; buscarTMDB(); } else delete a.listas[a.lista + ':' + a.tipo];
      render();
    },
    'col-de-novo': () => { S.col = null; render(); },
    'dados-de-novo': () => { S.dados = null; render(); },
    'add-codigo': () => lerCodigo(),
    'add-foto': () => escolherArquivo($('#cod-foto')),
    'add-colar': () => abrirFolha({ tipo: 'colar' }, true),
    'add-colar-ler': () => {
      const t = (S.add.colar || '').trim();
      if (!t) { const x = $('#add-colar-txt'); if (x) x.focus(); return toast('Cole a mensagem.'); }
      fecharFolha();
      lerComIA({ texto: t }, 'mensagem');
    },
    'add-ler': () => escolherArquivo($('#add-ler-foto')),
    'add-lidos-x': () => { S.add.lidos = null; render(); },
    'cod-fechar': () => history.back(),
    'cz-abrir': async el => {
      const r = itemDe(el);
      if (r.tipo === 'colecao' || r.tipo === 'colecao_jogos') { S.col = null; S.colCat = null; abrirFolha({ tipo: 'colecao', id: ref(r), jogo: r.tipo === 'colecao_jogos' }, true); return; }
      if (r.ja) { abrirFolha({ tipo: 'titulo', id: r.ja }, true); return; }
      el.disabled = true;
      try {
        const x = await adicionarUm(r, 'quero');
        abrirFolha({ tipo: 'titulo', id: x.titulo.id }, true);
        if (JANELA && x.novo) JANELA.criado = { id: x.titulo.id, nome: x.titulo.nome, n: S.folhas.length };  // 0.31.0
      } catch (err) { el.disabled = false; toast(err.message); }
    },
    'cz-quero': async el => {
      const r = itemDe(el);
      el.disabled = true;
      // 0.45.0 (o PADROES.md, «O botão que põe também tira»; o dono: "botao de adicionar na lista de compras top, mas dai não
      // deixa tirar pelo mesmo botão"): no Quero ver, o marcador fica marcado e o mesmo toque tira da lista, com o Desfazer
      if (r.ja && r.situacao === 'quero') {
        const id = r.ja;
        try {
          const x = await api.post('titulo', { acao: 'apagar_varios', ids: [id] });
          S.e.titulos = S.e.titulos.filter(t => t.id !== id);
          novaRev(x.rev);
          r.ja = null; r.situacao = null;
          render();
          toast(`${r.nome}: fora da lista.`, { rotulo: 'Desfazer', fazer: async () => {
            try { const v = await api.post('titulo', { acao: 'restaurar', titulos: x.apagados }); v.titulos.forEach(trocar); novaRev(v.rev); r.ja = id; r.situacao = 'quero'; render(); toast('Desfeito.'); } catch (err) { toast(err.message); }
          } });
        } catch (err) { el.disabled = false; toast(err.message); }
        return;
      }
      try { const x = await adicionarUm(r, 'quero'); toast(`${x.titulo.nome}: ${sitN(x.titulo.tipo, 'quero')}.`); render(); salvoNaJanela(x.titulo.nome); } catch (err) { el.disabled = false; toast(err.message); }
    },
    // uma série inteira (até o último episódio que saiu) ou um filme, já como Visto, sem sair da janela
    'cz-visto': async el => {
      const r = itemDe(el);
      el.disabled = true;
      try {
        let t;
        if (r.ja) {
          const x = await api.post('titulo', { acao: 'mudar', id: r.ja, campos: { situacao: 'visto' } });
          trocar(x.titulo); novaRev(x.rev); t = x.titulo; r.situacao = 'visto';
        } else t = (await adicionarUm(r, 'visto')).titulo;
        toast(`${t.nome}: ${sitN(t.tipo, 'visto')}` + (t.tipo === 'serie' && t.temp ? `, até ${ep(t.temp, t.ep)}.` : '.'));
        render();
        salvoNaJanela(t.nome);
      } catch (err) { el.disabled = false; toast(err.message); }
    },
    'abrir-colecao': el => { S.col = null; S.colCat = null; abrirFolha({ tipo: 'colecao', id: +el.dataset.id, jogo: !!el.dataset.j }, true); },
    'cz-colecao': el => { S.col = null; S.colCat = null; abrirFolha({ tipo: 'colecao', id: +el.dataset.id, jogo: !!el.dataset.j }, true); },
    // a coleção inteira de uma vez, sem abrir: Já vi todos (os que já saíram) ou Quero ver todos
    'cz-col-todos': async el => {
      const r = itemDe(el), sit = el.dataset.v;
      el.disabled = true;
      try {
        const x = await api.post('titulo', { acao: 'adicionar_colecao', colecao: ref(r), tipo: r.tipo === 'colecao_jogos' ? 'jogo' : 'filme', situacao: sit });
        r.situacao = sit;
        toast(textoColecao(x, sit));
        await carregar();
        salvoNaJanela(x.nome);
      } catch (err) { el.disabled = false; toast(err.message); }
    },
    'col-todos': async el => {
      el.disabled = true;
      try {
        const r = await api.post('titulo', Object.assign({ acao: 'adicionar_colecao', colecao: S.col.id, tipo: S.col.jogo ? 'jogo' : 'filme', situacao: el.dataset.v },
          S.colCat && S.colCat !== MANTER ? { categoria: S.colCat } : {}));
        toast(textoColecao(r, el.dataset.v));
        S.col = null;
        await carregar();
        salvoNaJanela(r.nome);
      } catch (err) { el.disabled = false; toast(err.message); }
    },
    sit: async el => {  // 0.78.0: também o atalho da linha (com o data-id)
      const v = el.dataset.v, id = el.dataset.id || S.folha.id, t = S.e.titulos.find(x => x.id === id) || {};
      const nome = { lendo: 'Lendo', jogando: 'Jogando', acompanhando: 'Acompanhando' }[v] || sitN(t.tipo, v);
      const aviso = x => `${x.nome}: ${nome}` + (v === 'visto' && x.temp ? `, até ${ep(x.temp, x.ep)}.` : '.');
      const campos = t.tipo === 'jogo' && v !== 'visto' ? { situacao: 'quero', jogando: v === 'jogando', acompanhando: v === 'acompanhando' }  // 0.67.0
        : t.tipo !== 'livro' || v === 'visto' ? { situacao: v } : { situacao: 'quero', pagina: v === 'lendo' ? Math.max(1, t.pagina || 0) : 0 };  // 0.50.0: o Lendo põe a página
      if (el.dataset.id) el.disabled = true;
      if (!await mudar(id, campos, aviso)) el.disabled = false;
      else if (S.folha && S.folha.tipo === 'sit-titulo') fecharFolha();
    },
    pagina: () => {
      const cp = $('#f-pagina'), ct = $('#f-paginas'), v = cp.value.trim(), tot = ct.value.trim();  // o botão e o Enter ficam ao lado do campo
      const ruim = !/^\d{1,5}$/.test(v) ? cp : tot && !/^\d{1,5}$/.test(tot) ? ct : null;
      if (ruim) { toast('Escreva a página em números.'); recusar(ruim); return; }
      const t = S.e.titulos.find(x => x.id === S.folha.id);
      return mudar(t.id, Object.assign({ pagina: +v }, tot && +tot !== t.paginas ? { paginas: +tot } : {}), x => `${x.nome}: ${x.pagina ? paginaTxt(x) : 'ainda não começou'}.`);
    },
    'nota-salvar': el => salvarNota(el.dataset.id),
    cat: async el => { await mudar(S.folha.id, { categoria: el.dataset.v }); if (S.folha && S.folha.tipo === 'cat-titulo') fecharFolha(); },
    'add-mao': () => {
      const l = ligados();
      S.mao = Object.assign(maoDe({}), { tipo: l.includes(S.add.tipo) ? S.add.tipo : l[0] });
      abrirFolha({ tipo: 'mao' }, true);
      if (S.add.q.trim()) { S.mao.nome = S.add.q.trim(); render(); }  // o que se procurou já é o nome (e conta como escrito)
    },
    'mao-editar': el => { const t = S.e.titulos.find(x => x.id === el.dataset.id); if (t) { S.mao = maoDe(t); abrirFolha({ tipo: 'mao', id: t.id }, true); } },
    'mao-tipo': el => { S.mao.tipo = el.dataset.v; render(); },
    'mao-foto': () => escolherArquivo($('#mao-foto-arquivo')),
    'mao-sem-foto': () => { Object.assign(S.mao, { foto: '', sem_foto: true }); render(); },
    'mao-salvar': async el => {
      const f = S.folha, m = S.mao;
      if (!m.nome.trim()) { toast('Escreva o nome.'); recusar($('#mao-nome')); return; }
      el.disabled = true;
      try {
        const r = await api.post('titulo', Object.assign({ acao: 'escrever' }, m, f.id ? { id: f.id } : {}));
        if (r.novo) S.e.titulos.unshift(r.titulo); else trocar(r.titulo);
        novaRev(r.rev);
        f.orig = fotoGuarda(f);
        toast(r.novo ? `${r.titulo.nome}: ${sitN(r.titulo.tipo, 'quero')}.` : 'Salvo.');
        if (f.id) fecharFolha(); else abrirFolha({ tipo: 'titulo', id: r.titulo.id });
      } catch (err) { el.disabled = false; toast(err.message); }
    },
    'sit-rapida': el => abrirFolha({ tipo: 'sit-titulo', id: el.dataset.id }, true),
    'cat-rapida': el => abrirFolha({ tipo: 'cat-titulo', id: el.dataset.id }, true),
    'col-cat': el => { S.colCat = el.dataset.v; render(); },
    agrupar: el => { guardar('odisseia-agrupar', el.dataset.v); render(); },
    ordenar: el => {
      const k = el.dataset.v;
      guardar(ordChave(), k + (el.classList.contains('on') && !(guardada(ordChave()) || '').endsWith('-i') ? '-i' : ''));
      render();
    },
    'ordenar-dobra': () => { guardar('odisseia-ordenar-fechado', dobraFechada('odisseia-ordenar-fechado') ? '0' : '1'); semPular('#ordenar-l', render); },
    'vercomo-dobra': () => { guardar('odisseia-ver-fechado', dobraFechada('odisseia-ver-fechado') ? '0' : '1'); semPular('#vercomo-l', render); },
    'agrupar-dobra': () => { guardar('odisseia-agrupar-fechado', dobraFechada('odisseia-agrupar-fechado') ? '0' : '1'); semPular('#agrupar-l', render); },
    // 0.74.0: vai só quem entrou ou saiu: duas pessoas marcando ao mesmo tempo, cada uma no seu celular, não se apagam
    'quem-todos': () => { const t = S.e.titulos.find(x => x.id === S.folha.id), ids = S.e.pessoas.map(p => p.id); mudar(t.id, { [ids.every(p => t.quem.includes(p)) ? 'quem_tira' : 'quem_poe']: ids }); },
    'ir-categorias': () => { if (S.folha) { S.folha = null; S.folhas = []; history.replaceState({ t: S.tela }, ''); } ir('categorias'); },
    plataforma: el => { const t = S.e.titulos.find(x => x.id === S.folha.id), p = el.dataset.v; mudar(t.id, { plataforma: t.plataforma === p ? '' : p }); },
    quem: el => { const t = S.e.titulos.find(x => x.id === S.folha.id), p = el.dataset.v; mudar(t.id, { [t.quem.includes(p) ? 'quem_tira' : 'quem_poe']: [p] }); },
    'cada-p': el => { S.folha.p = el.dataset.v; delete S.tempEsc[S.folha.id]; render(); },
    'cada-um': () => { const t = S.e.titulos.find(x => x.id === S.folha.id); delete S.tempEsc[t.id]; mudar(t.id, { cada: !t.cada }); },
    proximo: async el => {
      const id = el.dataset.id, p = el.dataset.p || S.e.eu;
      if (VENDO.has(id)) return;
      VENDO.add(id);
      el.setAttribute('aria-disabled', 'true');
      try {
        const r = await api.post('titulo', { acao: 'proximo', id, ep: [+el.dataset.t, +el.dataset.e], pessoa: p });
        novaRev(r.rev);
        if (saiuConcluido(r)) render();
        else {
          trocar(r.titulo);
          delete S.tempEsc[id];
          const x = parou(r.titulo, p);
          if (r.antes) toast(`${r.titulo.nome}: ${ep(x.temp, x.ep)} visto${x !== r.titulo && p !== S.e.eu ? ` por ${nomeDe(p)}` : ''}.` + (r.titulo.situacao === 'visto' ? ' A série acabou.' : ''), desfazer(id, r.antes));
          render();
        }
      } catch (err) { toast(err.message); }
      setTimeout(() => { VENDO.delete(id); document.querySelectorAll(`[data-a="proximo"][data-id="${CSS.escape(id)}"]`).forEach(b => b.removeAttribute('aria-disabled')); }, 800);
    },
    atualizar: async el => {
      el.disabled = true;
      try { const r = await api.post('titulo', { acao: 'atualizar', id: el.dataset.id }); trocar(r.titulo); toast(r.titulo.tipo === 'livro' ? 'Atualizado pela Open Library.' : `Atualizado pelo ${r.titulo.tipo === 'jogo' ? 'IGDB' : 'TMDB'}.`); render(); } catch (err) { el.disabled = false; toast(err.message); }
    },
    // 0.74.0: a pergunta que abre embaixo da tela rola até aparecer inteira
    conf: el => { S.conf = el.dataset.v; render(); const c = $('#app .conf-box'); if (c) c.scrollIntoView({ block: 'nearest' }); },
    'conf-nao': () => { S.conf = ''; S.importar = null; render(); },
    apagar: async el => {
      try {
        await tirarDaLista(el.dataset.id, guarda() ? 'Apagado.' : 'Saiu da lista.');  // 0.51.2: sem guardar o que foi concluído, terminar é tirar da lista
        fecharFolha();
      } catch (err) { toast(err.message); }
    },
    filtros: () => { guardar('odisseia-filtros', filtrosAbertos('odisseia-filtros') ? 'fechado' : 'aberto'); semPular('#app .filtros-h', render); },
    'vistos-filtros': () => { guardar('odisseia-vistos-filtros', filtrosAbertos('odisseia-vistos-filtros') ? 'fechado' : 'aberto'); semPular('#vistos-filtros', render); },
    'b-limpar': () => { S.busca.texto = ''; render(); },
    'b-limpar-filtros': () => { Object.assign(S.busca, { tipo: '', situacao: '', quem: '', categoria: '', agora: '', ate: '' }); salvarBusca(); render(); },
    'v-limpar': () => { S.vtexto = ''; render(); },
    'v-limpar-filtros': () => vCat(''),
    'ver-mais': el => { S.abertos.add(el.dataset.v); semPular('#' + CSS.escape((el.closest('.card') || {}).id || 'app') + ' > .rot', render); },
    sorteio: () => {
      S.sorte = { id: '', ja: [], min: 0, outro: false, txt: '', ate: temIdade() && IDADES.includes(S.busca.ate) ? S.busca.ate : '', quem: S.e.ajustes.quem ? S.e.pessoas.filter(p => p.em_casa).map(p => p.id) : [] };
      if (!sorteaveis().length) S.sorte.quem = [];  // nada serve a todos os que estão em casa: de qualquer um
      sortear();
      abrirFolha({ tipo: 'sorteio' });
    },
    'sorte-outro': () => { sortear(); render(); },
    'sorte-ate': el => { S.sorte.ate = el.dataset.v; sorteMudou(); },
    'sorte-quem': el => { const q = S.sorte.quem, v = el.dataset.v; S.sorte.quem = q.includes(v) ? q.filter(x => x !== v) : [...q, v]; sorteMudou(); },
    'sorte-tempo': el => {
      const v = el.dataset.v, o = S.sorte;
      o.outro = v === 'outro';
      o.min = !o.outro ? +v : sorteVale(o.txt) ? +o.txt : 0;
      sorteMudou();
      if (o.outro && teclado()) $('#sorte-min').focus({ preventScroll: true });  // no celular, o teclado só abre com o toque no campo
    },
    'abrir-sorteado': el => abrirFolha({ tipo: 'titulo', id: el.dataset.id }, true),
    'ver-quero': el => soSituacao('quero', el.dataset.v || ''),
    'lado-cat': el => soCategoria(el.dataset.v),
    'ir-config': el => { if (el.dataset.v) { S.aba = el.dataset.v; guardar('odisseia-aba', S.aba); } if (S.folha) { S.folha = null; S.folhas = []; history.replaceState({ t: S.tela }, ''); } ir('config'); },
    sobre: () => ir('sobre'),
    'versoes-dobra': () => { S.versoesAbertas = !S.versoesAbertas; semPular('#versoes-l', render); },
    'ir-graficos': () => ir('graficos'),
    // 0.61.0: a Ordem dos cartões
    'gr-ordem-abrir': el => abrirFolha({ tipo: 'gr-ordem', onde: el.dataset.v }),
    'gr-mostrar': el => {
      const id = el.dataset.v, k = ORDEM[S.folha.onde].ocultos, oc = new Set(S.e.ajustes[k] || []);
      if (oc.has(id)) oc.delete(id); else oc.add(id);
      return salvarGr({ [k]: [...oc] });
    },
    'gr-ordem-voltar': () => salvarGr({ [ORDEM[S.folha.onde].ordem]: [] }),
    'gr-de-novo': () => { carregarGr(true); render(); },
    'falta-de-novo': el => { pedirDeNovo(el.dataset.v); render(); },
    // 0.52.0: as Novidades dos jogos (Pesquisas da IA, a ficha do jogo e Opções)
    'ir-pesquisas': () => { S.nov = null; S.novErro = ''; ir('pesquisas'); },
    'nov-de-novo': () => { S.novErro = ''; carregarNov(true); render(); },
    'nov-buscar': async el => {
      const id = el.dataset.id;
      S.novBusca = id;
      render();
      try { porNov(await api.post('novidades', { acao: 'buscar', id })); const j = novDe(id); toast(j && j.res && novNovas(j.res) ? plural(novNovas(j.res), 'novidade nova', 'novidades novas') : 'Nada novo.'); } catch (err) { toast(err.message); }
      S.novBusca = null;
      if (S.folha && S.folha.tipo === 'titulo' && S.folha.id === id) novVisto(id);  // 0.75.0: achadas com a ficha aberta: já lidas
      render();
    },
    'filtro-set': el => {
      const k = el.dataset.k, v = el.dataset.v || '';
      if (v === '__criar') { ir('categorias'); return; }
      // 0.67.1: o aparelho lembra de novo (como nas caixas): a categoria dos Concluídos (o vCat) e os filtros do Buscar
      if (k === 'vcat') { vCat(v); return; }
      if (k === 'g-periodo' || k === 'g-tipo') { grFiltro(k, v); return; }  // 0.75.0: os dos Gráficos e do Relatório
      S.busca[k] = v;
      if (k === 'tipo' && !unicas()) S.busca.categoria = '';
      salvarBusca();
      render();
    },
    // 0.75.0: o De e o Até do Período: o botão abre e fecha o mês; a data escolhida fecha ele, e o Até acompanha o De
    'g-data': el => {
      const g = S.gr, q = el.dataset.v;
      g.cal = g.cal && g.cal.qual === q ? null : { qual: q, mes: g[q].slice(0, 7), meses: false };
      semPular('#g-' + q, render);
      const c = $('#app .cal');
      if (c) c.scrollIntoView({ block: 'nearest' });
    },
    'cal-mes': el => {
      const c = calAgora(), [a, m] = c.mes.split('-').map(Number), hj = hojeISO().slice(0, 7), min = c.qual === 'ate' ? S.gr.de.slice(0, 7) : '', x = anoMes(a, m - 1 + +el.dataset.v);
      pintarMes({ mes: x > hj ? hj : x < min ? min : x });
    },
    'cal-meses': () => pintarMes({ meses: !calAgora().meses }),
    'cal-ir': el => pintarMes({ mes: el.dataset.v, meses: false }),
    'visto-data': el => {
      const v = el.dataset.v;
      S.cal = S.cal ? null : { v, mes: v.slice(0, 7), meses: false };
      render();
      focar('visto-data');
      const c = $('#janela .cal');
      if (c) c.scrollIntoView({ block: 'nearest' });
    },
    'cal-dia': async el => {
      if (S.folha) {
        S.cal = null;
        if (S.folha.tipo === 'lote') { S.lote.data = el.dataset.v; render(); } else await mudar(S.folha.id, { visto_em: el.dataset.v }, x => `${x.nome}: ${vistoEm(x)}.`);
        return focar('visto-data');
      }
      const g = S.gr, q = g.cal.qual;
      g[q] = el.dataset.v;
      if (g.ate < g.de) g.ate = g.de;
      g.cal = null;
      guardarPer();
      render();
      focar('g-' + q);
    },
    'nov-apagar': async el => {
      try { porNov(await api.post('novidades', { acao: 'apagar', id: el.dataset.id })); toast('Novidades apagadas.'); render(); } catch (err) { toast(err.message); }
    },
    'nov-acomp': async el => {
      const sim = el.dataset.v === '1';
      try { porNov(await api.post('novidades', { acao: 'acompanhar', id: el.dataset.id, sim })); toast(sim ? 'Acompanhando as novidades.' : 'Deixado de fora das novidades.'); render(); } catch (err) { toast(err.message); }
    },
    // 0.68.0: o Todos (data-todos) confere de novo também os de há pouco; o Os que faltam, os não conferidos há 3 dias
    'nov-conferir': async el => {
      try { porNov(await api.post('novidades', { acao: 'conferir', ...(el && el.dataset.todos ? { todos: true } : {}) })); vigiarNov(); render(); } catch (err) { toast(err.message); }
    },
    'nov-limpar': async () => {
      try { porNov(await api.post('novidades', { acao: 'limpar' })); S.conf = ''; toast('Novidades apagadas.'); render(); } catch (err) { toast(err.message); }
    },
    'nov-pessoa': async el => {
      const q = el.dataset.p || 'nov', para = new Set(S.e.ajustes[q + '_para']), v = el.dataset.v;
      if (para.has(v)) para.delete(v); else para.add(v);
      try { S.e.ajustes = (await api.post('ajustes', { [q + '_para']: [...para] })).ajustes; render(); } catch (err) { toast(err.message); }
    },
    cada: async el => {  // 0.75.0: o Conferir a cada
      const k = el.dataset.k, v = el.dataset.v;
      clearTimeout(cadaT[k]);
      if (v === 'outro') {
        if (!S.cada[k]) { S.cada[k] = { txt: S.e.ajustes[k] ? String(S.e.ajustes[k]) : '' }; render(); }
        const c = $('#cada-' + k);
        if (teclado()) { c.focus({ preventScroll: true }); c.select(); }  // no celular, o teclado só abre com o toque no campo
        return;
      }
      delete S.cada[k];
      try { if (+v !== S.e.ajustes[k]) S.e.ajustes = (await api.post('ajustes', { [k]: +v })).ajustes; } catch (err) { toast(err.message); }
      render();
    },
    'nov-grandes': async el => {
      try { S.e.ajustes = (await api.post('ajustes', { nov_grandes: el.dataset.v === '1' })).ajustes; render(); } catch (err) { toast(err.message); }
    },
    streaming: async el => {  // 0.88.0: marca ou desmarca um streaming da casa
      const n = el.dataset.v;
      try { S.e.ajustes = (await api.post('ajustes', { servicos: { [n]: !streamOn(n) } })).ajustes; render(); } catch (err) { toast(err.message); }
    },
    'nov-testar': async el => {
      el.disabled = true;
      const q = el.dataset.p || 'nov';
      try { await (q === 'sai' || q === 'ser' ? api.post('avisos', { acao: 'testar', qual: q }) : q === 'nov' ? api.post('novidades', { acao: 'testar' }) : api.post('precos', { acao: 'testar', qual: q })); toast('Aviso enviado para o seu celular.'); } catch (err) { toast(err.message); }
      el.disabled = false;
    },
    'ir-relatorio': () => ir('relatorio'),
    // 0.54.0: as lojas, a Biblioteca e os preços
    'ir-biblioteca': () => { S.bib = null; S.bibErro = ''; ir('biblioteca'); },
    'bib-de-novo': () => { S.bibErro = ''; carregarBib(true); render(); },
    'loja-conectar': async el => {
      const loja = el.dataset.v, campos = {};
      document.querySelectorAll(`input[data-loja="${loja}"]`).forEach(x => { campos[x.id.slice(3 + loja.length)] = x.value.trim(); });
      el.disabled = true;
      try { S.e.lojas = await api.post('lojas', { acao: 'conectar', loja, campos }); S.bib = null; S.pre = null; toast(`${NOME_LOJA[loja]} conectada.`); render(); vigiarLojas(); } catch (err) { el.disabled = false; toast(err.message); }
    },
    'loja-entrar': async el => {  // 0.55.0: a página da loja numa aba nova (a senha fica no site da loja)
      const w = window.open('', '_blank');
      try { const r = await api.post('lojas', { acao: 'entrar', loja: el.dataset.v }); w.location = r.url; } catch (err) { w.close(); toast(err.message); }
    },
    'loja-sair': async el => {
      try { S.e.lojas = await api.post('lojas', { acao: 'desconectar', loja: el.dataset.v }); S.bib = null; S.pre = null; toast(`${NOME_LOJA[el.dataset.v]} desconectada.`); render(); } catch (err) { toast(err.message); }
    },
    'loja-atualizar': async el => {
      try { S.e.lojas = await api.post('lojas', { acao: 'atualizar', loja: el.dataset.v }); render(); vigiarLojas(); } catch (err) { toast(err.message); }
    },
    'itad-salvar': async el => {
      const chave = $('#f-itad').value.trim();
      if (!chave) { toast('Cole a chave do IsThereAnyDeal.'); return; }
      el.disabled = true;
      try { S.e.lojas.itad = (await api.post('lojas', { acao: 'itad', chave })).itad; S.trocarITAD = false; S.pre = null; toast('Chave do IsThereAnyDeal guardada.'); render(); } catch (err) { el.disabled = false; toast(err.message); }
    },
    'itad-trocar': () => { S.trocarITAD = true; render(); },
    'itad-cancelar': () => { S.trocarITAD = false; render(); },
    'itad-apagar': async () => { try { S.e.lojas.itad = (await api.post('lojas', { acao: 'itad', chave: '' })).itad; S.pre = null; render(); } catch (err) { toast(err.message); } },
    'pre-conferir': async () => { try { S.pre = await api.post('precos', { acao: 'conferir' }); render(); vigiarLojas(); } catch (err) { toast(err.message); } },
    'bib-loja': el => { S.bibLoja = el.dataset.v; render(); },
    'bib-abrir': el => abrirFolha({ tipo: 'bib', id: el.dataset.v }),
    'bib-mover': async el => {
      S.bibMovendo = true;
      render();
      try { await api.post('biblioteca', { acao: 'mover', k: el.dataset.k, para: el.dataset.v }); S.bib = await api.get('biblioteca'); S.pre = null; await carregar(); toast(`Em ${BIB_SIT[el.dataset.v]}.`); } catch (err) { toast(err.message); }
      S.bibMovendo = false;
      render();
    },
    'rel-itens': () => { guardar(REL_ITENS, relItens() ? '0' : '1'); render(); },  // 0.49.0: o Mostrar itens do Relatório
    hist: el => { S.hist = el.dataset.v; guardar('odisseia-vistos', S.hist); S.sel = null; if (history.state && history.state.sel) history.replaceState({ t: S.tela }, ''); render(); },
    modo: el => { guardar('odisseia-modo', el.dataset.v); render(); },
    'sel-comecar': () => { S.sel = new Set(); history.pushState({ t: S.tela, sel: 1 }, ''); render(); },
    'sel-fim': () => { if (history.state && history.state.sel) history.back(); else { S.sel = null; render(); } },
    'sel-marcar': el => { const id = el.dataset.id; if (S.sel.has(id)) S.sel.delete(id); else S.sel.add(id); render(); },
    'sel-todos': () => { const todos = S.podem.length && S.podem.every(id => S.sel.has(id)); S.sel = new Set(todos ? [] : S.podem); render(); },
    'sel-alterar': () => { S.lote = { cat: MANTER, quem: null, sit: MANTER, data: '' }; abrirFolha({ tipo: 'lote' }); },
    'sel-apagar': async el => {
      const ids = [...S.sel];
      if (!ids.length) return;
      el.disabled = true;
      try {
        const r = await api.post('titulo', { acao: 'apagar_varios', ids });
        S.e.titulos = S.e.titulos.filter(t => !ids.includes(t.id));
        novaRev(r.rev);
        if (history.state && history.state.sel) history.back(); else { S.sel = null; render(); }
        toast(plural(r.apagados.length, 'título apagado', 'títulos apagados'), { rotulo: 'Desfazer', fazer: async () => {
          try { const v = await api.post('titulo', { acao: 'restaurar', titulos: r.apagados }); v.titulos.forEach(trocar); novaRev(v.rev); render(); toast('Desfeito.'); } catch (err) { toast(err.message); }
        } });
      } catch (err) { el.disabled = false; toast(err.message); }
    },
    'lote-sit': el => { S.lote.sit = el.dataset.v; S.cal = null; render(); },
    'lote-cat': el => { S.lote.cat = el.dataset.v; render(); },
    'lote-quem': el => {
      const v = el.dataset.v, L = S.lote, todos = S.e.pessoas.map(p => p.id);
      if (v === MANTER) L.quem = null;
      else if (v === '__ninguem__') L.quem = [];
      else if (v === '__todos__') L.quem = L.quem && todos.every(p => L.quem.includes(p)) ? [] : todos;
      else { const q = L.quem || []; L.quem = q.includes(v) ? q.filter(x => x !== v) : [...q, v]; }
      render();
    },
    'lote-aplicar': async el => {
      const L = S.lote, itens = [], antes = [];
      for (const t of S.e.titulos.filter(x => S.sel.has(x.id))) {
        const c = {}, b = {};
        if (L.cat !== MANTER && L.cat !== (t.categoria || '')) { c.categoria = L.cat; b.categoria = t.categoria || ''; }
        if (L.quem && (L.quem.length !== t.quem.length || L.quem.some(p => !t.quem.includes(p)))) { c.quem = L.quem; b.quem = t.quem; }
        if (L.sit !== MANTER && L.sit !== t.situacao) c.situacao = L.sit;
        if (L.sit === 'visto' && L.data && L.data !== t.visto_em) c.visto_em = L.data;
        if (Object.keys(c).length) { itens.push({ id: t.id, campos: c }); antes.push({ id: t.id, campos: b }); }
      }
      if (!itens.length) { fecharFolha(); toast('Nada mudou.'); return; }
      el.disabled = true;
      try {
        const r = await api.post('titulo', { acao: 'lote', itens });
        r.titulos.forEach(trocar);
        novaRev(r.rev);
        S.sel = new Set();
        fecharFolha();
        toast(plural(r.titulos.length, 'título alterado', 'títulos alterados'), { rotulo: 'Desfazer', fazer: async () => {
          try { const v = await api.post('titulo', { acao: 'lote', itens: antes.map(x => r.antes[x.id] ? Object.assign(x, { antes: r.antes[x.id] }) : x) }); v.titulos.forEach(trocar); novaRev(v.rev); render(); toast('Desfeito.'); } catch (err) { toast(err.message); }
        } });
      } catch (err) { el.disabled = false; toast(err.message); }
    },
    aba: el => { S.aba = el.dataset.v; S.conf = ''; guardar('odisseia-aba', S.aba); render(); },
    tema: el => { S.tema = el.dataset.v; guardar('odisseia-tema', S.tema); aplicarTema(); render(); },
    cor: async el => { try { S.e.ajustes = (await api.post('ajustes', { cor: el.dataset.v })).ajustes; aplicarCor(); render(); } catch (err) { toast(err.message); } },
    aj: async el => {
      const k = el.dataset.k;
      try {
        S.e.ajustes = (await api.post('ajustes', { [k]: !S.e.ajustes[k] })).ajustes;
        if (k === 'correria') { S.e.correria.ligado = S.e.ajustes.correria; if (S.e.ajustes.ia) carregarIA(); }  // 0.59.0: o Claude e o Gemini do CorrerIA vêm e vão nas caixas das IAs
        if (k === 'ia') { if (!S.e.ajustes.ia && S.folha && S.folha.tipo === 'conversa') { pararFala(); fecharFolha(); } carregarIA(); }
        if (k === 'historico') await carregar();  // 0.49.0: o que foi concluído some (ou volta) da lista
        if (k === 'novidades' || k === 'historico') S.nov = null;  // 0.52.0: a lista das novidades de novo
        if (/^(loja_|precos$|gratis$)/.test(k)) {  // 0.54.0: a loja ligada lê de novo; o Grátis na Epic olha já
          S.bib = null; S.pre = null;
          S.e.lojas = await api.get('lojas');
          vigiarLojas();
          if (k === 'gratis' && S.e.ajustes.gratis) setTimeout(() => carregarPre(true), 1500);
        }
        aplicarCor();
        render();
      } catch (err) { toast(err.message); }
    },
    'aj-tipo': async el => {
      try { S.e.ajustes = (await api.post('ajustes', { tipos: { [el.dataset.k]: !S.e.ajustes.tipos[el.dataset.k] } })).ajustes; S.add.listas = {}; await carregar(); } catch (err) { toast(err.message); }
    },
    'aj-cat': async () => {
      try { S.e.ajustes = (await api.post('ajustes', { cat_unicas: !S.e.ajustes.cat_unicas })).ajustes; await carregar(); toast(S.e.ajustes.cat_unicas ? 'Uma lista só de categorias.' : 'Cada tipo com as suas categorias.'); } catch (err) { toast(err.message); }
    },
    'cat-abrir': el => {
      const k = el.dataset.k, c = el.dataset.id && (S.e.categorias[k] || []).find(x => x.id === el.dataset.id);
      S.catf = { nome: c ? c.nome : '', cor: c ? c.cor : corLivre(S.e.categorias[k] || []) };
      abrirFolha({ tipo: 'categoria', k, id: c ? c.id : '' });
    },
    'cat-cor': el => { S.catf.cor = el.dataset.v; render(); },
    'cat-tipo': el => { S.catf.k = el.dataset.v; render(); },
    // 0.48.0 (o dono: "Cadê os adicionar e abrir outra? Tem um monte de lugar faltando"): o Adicionar e abrir outro da
    // Nova categoria grava e deixa a janela aberta, limpa, no mesmo tipo, com a próxima cor livre
    'cat-outro': el => ACOES['cat-salvar'](el, true),
    'cat-salvar': async (el, outro = false) => {
      const f = S.folha, nome = (S.catf.nome || '').trim();
      if (!nome) { toast('Escreva o nome da categoria.'); recusar($('#cat-nome')); return; }
      el.disabled = true;
      if (await categorias(f.id ? { acao: 'editar', id: f.id, nome, cor: S.catf.cor } : { acao: 'nova', tipo: S.catf.k || f.k, nome, cor: S.catf.cor })) {
        if (outro && !f.id) {
          const k = S.catf.k || f.k;
          S.catf = { nome: '', cor: corLivre(S.e.categorias[k] || []), k };
          f.orig = fotoGuarda(f);  // a janela limpa é o novo começo: fechar sem mexer não pergunta
          render(); toast('Adicionado. Pode adicionar o próximo.'); return;
        }
        toast(f.id ? 'Categoria salva.' : 'Categoria criada.'); fecharFolha();
      } else el.disabled = false;
    },
    'cat-apagar': async el => { if (await categorias({ acao: 'apagar', id: el.dataset.id })) { toast('Categoria apagada.'); fecharFolha(); } },
    'chave-salvar': async el => {
      const v = ($('#f-chave') || {}).value || '';
      if (!v.trim()) { toast('Cole a chave do TMDB.'); return; }
      el.disabled = true;
      try { S.e.tmdb = (await api.post('tmdb', { chave: v })).tmdb; S.trocarChave = false; toast('Chave do TMDB funcionando.'); render(); } catch (err) { el.disabled = false; toast(err.message); }
    },
    'igdb-salvar': async el => {
      const cid = (($('#f-igdb-id') || {}).value || '').trim(), seg = (($('#f-igdb-segredo') || {}).value || '').trim();
      if (!cid || !seg) { toast('Cole o Client ID e o Client Secret.'); return; }
      el.disabled = true;
      try { S.e.igdb = (await api.post('igdb', { cliente: cid, segredo: seg })).igdb; S.trocarIGDB = false; S.add.listas = {}; toast('Conta do IGDB funcionando.'); render(); } catch (err) { el.disabled = false; toast(err.message); }
    },
    'igdb-trocar': () => { S.trocarIGDB = true; render(); },
    'igdb-cancelar': () => { S.trocarIGDB = false; render(); },
    'igdb-apagar': async () => { try { S.e.igdb = (await api.post('igdb', {})).igdb; S.add.listas = {}; render(); } catch (err) { toast(err.message); } },
    'chave-trocar': () => { S.trocarChave = true; render(); },
    'chave-cancelar': () => { S.trocarChave = false; render(); },
    'gb-salvar': async el => {
      const v = $('#f-gb').value;  // o Salvar e testar só aparece com o campo
      if (!v.trim()) { toast('Cole a chave do Google Books.'); return; }
      el.disabled = true;
      try { S.e.gb = (await api.post('googlebooks', { chave: v })).gb; S.trocarGB = false; toast('Chave do Google Books funcionando.'); render(); } catch (err) { el.disabled = false; toast(err.message); }
    },
    'gb-trocar': () => { S.trocarGB = true; render(); },
    'gb-cancelar': () => { S.trocarGB = false; render(); },
    'gb-apagar': async () => { try { S.e.gb = (await api.post('googlebooks', { chave: '' })).gb; render(); } catch (err) { toast(err.message); } },
    'chave-apagar': async () => { try { S.e.tmdb = (await api.post('tmdb', { chave: '' })).tmdb; render(); } catch (err) { toast(err.message); } },
    backup: async el => { el.disabled = true; try { const r = await api.post('dados/backup'); S.dados.backups = r.backups; toast('Backup criado'); render(); } catch (err) { el.disabled = false; toast(err.message); } },
    'ver-zips': el => { S.dados = null; abrirFolha({ tipo: el.dataset.v }); },
    // 0.74.0: o aviso de que o app voltou sozinho a uma versão anterior sai, para a casa toda
    entendi: async () => { try { await api.post('dados/entendi'); S.e.voltou = ''; render(); } catch (err) { toast(err.message); } },
    'abrir-de-novo': () => { $('#app').innerHTML = '<p class="boot">Abrindo…</p>'; abrir(); },
    restaurar: async el => {
      try {
        const v = el.dataset.origem === 'versao';
        await api.post('dados/restaurar', { origem: el.dataset.origem, nome: el.dataset.nome });
        S.conf = ''; S.dados = null;
        if (S.folha) fecharFolha();
        toast(v ? 'Versão restaurada' : 'Backup restaurado'); await carregar();
      } catch (err) { toast(err.message); }
    },
    escolher: () => escolherArquivo($('#dados-arquivo')),
    importar: async () => {
      try { await api.post('dados/importar', { arquivo: S.importar.b64 }); S.importar = null; S.dados = null; toast('Importado.'); await carregar(); } catch (err) { toast(err.message); }
    },
    // 0.90.0: Importar o que já vi
    'ass-abrir': el => {
      const p = procuraAss();
      Object.assign(S.ass, { fonte: el.dataset.v, erro: '', pergunta: null }, p || S.ass.fonte === el.dataset.v ? {} : { texto: '' }, p ? {} : { quem: S.e.ajustes.quem && S.e.eu ? [S.e.eu] : [] });
      abrirFolha({ tipo: 'assistidos' });
    },
    'ass-quem': el => { const q = S.ass.quem, v = el.dataset.v; S.ass.quem = q.includes(v) ? q.filter(x => x !== v) : [...q, v]; render(); },
    'ass-arquivo': () => escolherArquivo($('#ass-arquivo')),
    'ass-ler': () => { if (!S.ass.texto.trim()) { recusar($('#ass-texto')); return toast('Cole o histórico ou escolha o arquivo.'); } return lerAss({ texto: S.ass.texto }); },
    'ass-ordem': el => lerAss(Object.assign({}, S.ass.pergunta.corpo, { ordem: el.dataset.v })),
    'ass-ir': async el => {
      S.conf = '';
      try { porAss(await api.post('assistidos', { acao: el.dataset.v, id: S.ass.id })); } catch (err) { toast(err.message); }
      render();
    },
    'ass-aba': el => { S.ass.aba = el.dataset.v; render(); },
    'ass-mais': el => { pedirGrupoAss(el.dataset.v); render(); },
    'ass-marcar': el => { const k = el.dataset.k, M = S.ass.marcas; if (M[k] != null) delete M[k]; else M[k] = S.ass.certos ? -1 : 0; render(); },
    'ass-opcao': el => { const k = el.dataset.k, i = +el.dataset.i, M = S.ass.marcas; if (M[k] === i) delete M[k]; else M[k] = i; render(); },
    // as marcas das Dúvidas ficam: o botão é dos Certos
    'ass-todos': () => { const A = S.ass, d = new Set(((A.g.duvida || {}).itens || []).map(x => String(x.k))); A.certos = !A.certos; A.marcas = Object.fromEntries(Object.entries(A.marcas).filter(([k]) => d.has(k))); render(); },
    'ass-gravar': async () => {
      try { porAss(await api.post('assistidos', { acao: 'gravar', id: S.ass.id, certos: S.ass.certos, escolhas: S.ass.marcas })); } catch (err) { toast(err.message); }
      render();
    },
    'ass-desfazer': async () => {
      S.conf = '';
      try {
        const r = await api.post('assistidos', { acao: 'desfazer', id: S.ass.r.ultima.id });
        porAss(r);
        toast(`Importação desfeita.${r.ficaram ? ` ${titulosN(r.ficaram)} que a casa mudou depois ${r.ficaram === 1 ? 'ficou como está' : 'ficaram como estão'}.` : ''}`);
        await carregar();
      } catch (err) { toast(err.message); }
      render();
    },
    zerar: async () => { try { await api.post('dados/zerar', { confirmar: true }); S.conf = ''; S.dados = null; S.conv = null; toast('Tudo apagado. Uma cópia ficou em Versões anteriores.'); await carregar(); } catch (err) { toast(err.message); } },
  };
  // 0.60.0: os Últimos pedidos abertos continuam abertos quando a tela se desenha de novo (como o S.usoAberto do CorrerIA)
  // 0.60.0 (o dono: "quem usou deve estar no mesmo padrão de como criar outra chave … revisar em todos os apps"): os
  // Deixados de fora, uma lista dentro do cartão, também: a seta, o ícone, o número, e aberto continua aberto
  // 0.74.0: no toque, e não no toggle: a lista que já nasce aberta no computador também dispara o toggle, e ficava aberta
  // no celular sem ninguém ter tocado nela
  function lembrarLista(d) {
    const tem = c => d.classList.contains(c), aberta = !d.open;
    if (tem('uso-onde')) S.usoOndeAberto = aberta;  // 0.68.1: a dobra das notas
    else if (tem('uso-ult')) S.usoAberto = aberta;
    else if (tem('nov-fora')) S.novForaAberto = aberta;
  }
  document.addEventListener('click', ev => {
    const titulo = ev.target.closest('details > summary');
    if (titulo) lembrarLista(titulo.parentElement);
    const el = ev.target.closest('[data-a]');
    if (el && ACOES[el.dataset.a] && !el.disabled) { ev.preventDefault(); ACOES[el.dataset.a](el); return; }
    // 0.75.0: o toque no número do Outro já o marca (escrever troca, sem apagar antes), depois de o navegador pôr o cursor
    const dias = ev.target.dataset && ev.target.dataset.cada;
    if (dias) setTimeout(() => { if (!(S.cada[dias] || {}).escreveu) ev.target.select(); });
    const campo = ev.target.closest('[data-campo]');
    if (campo) {
      ev.preventDefault();
      const F = new Set(lerJSON('odisseia-campos', [])), k = campo.dataset.campo, veio = !!(S.folha && S.folha.nov && campo.closest('.nov-campo'));
      if (veio) S.folha.nov = false;
      if (F.has(k) && !veio) F.delete(k); else F.add(k);
      guardar('odisseia-campos', JSON.stringify([...F]));
      semPular(`[data-campo="${CSS.escape(k)}"]`, render);
      return;
    }
    const dobra = ev.target.closest('[data-dobra]');
    if (dobra) {
      const F = fechadas(), k = dobra.dataset.dobra;
      if (F.has(k)) F.delete(k); else F.add(k);
      guardar('odisseia-fechadas', JSON.stringify([...F]));
      semPular(`[data-dobra="${CSS.escape(k)}"]`, render);
    }
  });
  document.addEventListener('contextmenu', ev => {
    const b = ev.target.closest && ev.target.closest('#app .linha-tit .tit[data-a="abrir"]');
    if (!b || S.sel || !b.closest('.lista-g').querySelector('[data-a="sel-comecar"]')) return;  // 0.50.0: o Selecionar fica na linha de cima, fora dos cartões dos grupos
    ev.preventDefault();
    try { navigator.vibrate && navigator.vibrate(12); } catch (e) { /* sem vibração */ }
    S.sel = new Set([b.dataset.id]);
    history.pushState({ t: S.tela, sel: 1 }, '');
    render();
  });
  document.addEventListener('keydown', ev => {
    if ((ev.key === 'Enter' || ev.key === ' ') && ev.target.matches('[data-dobra]')) { ev.preventDefault(); ev.target.click(); }
    if (ev.key === 'Escape' && S.folha && !(window.__selectSheet && window.__selectSheet.isOpen())) { if (S.sair) { S.sair = false; render(); } else guardaFechar(); }
    // a Conversa: com teclado de verdade, o Enter envia; no celular, é uma linha nova (o botão envia), como nos outros apps
    if (ev.key === 'Enter' && !ev.shiftKey && ev.target.id === 'conv-texto' && !noCelular() && !ev.isComposing) { ev.preventDefault(); enviarConversa(); }
    if (ev.key === 'Enter' && !ev.shiftKey && ev.target.id === 'mem-texto') { ev.preventDefault(); ACOES['mem-add'](); }
    if (ev.key === 'Enter' && !ev.shiftKey && ev.target.id === 'perg-nova') { ev.preventDefault(); ACOES['perg-add'](); }
    if (ev.key === 'Enter' && !ev.shiftKey && ev.target.classList && ev.target.classList.contains('perg-txt')) { ev.preventDefault(); ev.target.blur(); }
    if (ev.key === 'Enter' && ev.target.id === 'f-chave') { ev.preventDefault(); ACOES['chave-salvar']($('[data-a="chave-salvar"]')); }
    if (ev.key === 'Enter' && ev.target.id === 'f-gb') { ev.preventDefault(); ACOES['gb-salvar']($('[data-a="gb-salvar"]')); }
    if (ev.key === 'Enter' && (ev.target.id === 'f-pagina' || ev.target.id === 'f-paginas')) { ev.preventDefault(); ACOES.pagina(); }
    if (ev.key === 'Enter' && ev.target.dataset && ev.target.dataset.cada) { ev.preventDefault(); ev.target.blur(); }  // 0.75.0: sair do campo grava
    if (ev.key === 'Enter' && ev.target.id === 'f-igdb-segredo') { ev.preventDefault(); ACOES['igdb-salvar']($('[data-a="igdb-salvar"]')); }
    if (ev.key === 'Enter' && ev.target.dataset && ev.target.dataset.loja) { ev.preventDefault(); ACOES['loja-conectar']($(`[data-a="loja-conectar"][data-v="${ev.target.dataset.loja}"]`)); }
    if (ev.key === 'Enter' && ev.target.id === 'f-itad') { ev.preventDefault(); ACOES['itad-salvar']($('[data-a="itad-salvar"]')); }
    // o nome da categoria: um campo de uma linha só, o Enter salva
    if (ev.key === 'Enter' && !ev.shiftKey && ev.target.id === 'cat-nome') { ev.preventDefault(); ACOES['cat-salvar']($('[data-a="cat-salvar"]')); }
    // 0.78.0: no Escrever à mão também, menos na Sinopse, que tem linhas
    if (ev.key === 'Enter' && !ev.shiftKey && ev.target.dataset && ev.target.dataset.mao && ev.target.id !== 'mao-sinopse') { ev.preventDefault(); ACOES['mao-salvar']($('[data-a="mao-salvar"]')); }
  });
  document.addEventListener('input', ev => {
    const id = ev.target.id;
    if (ev.target.dataset && ev.target.dataset.bqCampo) {  // 0.23.0: a busca rápida
      const k = ev.target.dataset.bqCampo, antes = !!semAcento(bq(k));
      S.bq = Object.assign({}, S.bq, { [k]: ev.target.value });
      if (k === 'config' && antes !== !!semAcento(ev.target.value)) render(); else aplicarBuscas();
      return;
    }
    if (ev.target.dataset && ev.target.dataset.cada) { cadaEscreveu(ev.target); return; }  // 0.75.0: o Outro do Conferir a cada
    if (id === 'sorte-min') {  // 0.85.0: o Outro do Tempo, em minutos
      const o = S.sorte;
      o.txt = ev.target.value.replace(/\D/g, '');
      o.min = sorteVale(o.txt) ? +o.txt : 0;
      sorteMudou();
      return;
    }
    if (id === 'lado-q') { LADO_Q = ev.target.value; filtrarLado(); }  // 0.76.0: o Procurar das Categorias, na barra do lado
    if (id === 'b-texto') { S.busca.texto = ev.target.value; render(); }
    if (id === 'v-texto') { S.vtexto = ev.target.value; render(); }
    if (id === 'f-notas') { const t = S.folha && S.e.titulos.find(x => x.id === S.folha.id); if (t) escreverNota(t, ev.target.value); }
    if (id === 'add-q') { S.add.q = ev.target.value; buscarTMDB(); }
    if (id === 'add-colar-txt' && S.add) S.add.colar = ev.target.value;
    if (id === 'ass-texto') S.ass.texto = ev.target.value;
    if (id === 'cat-nome' && S.catf) S.catf.nome = ev.target.value;
    if (ev.target.dataset.mao && S.mao) S.mao[ev.target.dataset.mao] = ev.target.value;
    if (id === 'perg-nova' && S.ch.editando) S.ch.editando.rascunho = ev.target.value;
    if (ev.target.dataset && ev.target.dataset.edI != null && S.ch.editando) S.ch.editando.lista[Number(ev.target.dataset.edI)] = ev.target.value;
    if (id === 'conv-texto') {  // o botão troca entre o Falar e o Enviar quando o campo fica vazio ou não
      const antes = !S.ch.texto.trim();
      S.ch.texto = ev.target.value;
      if (antes !== !S.ch.texto.trim()) pintarJanela();
    }
  });
  // 0.75.0: ao sair do número do Outro. Um instante depois, para o toque numa das prontas vir antes; a tela desenhada de novo
  // com a pessoa escrevendo devolve o foco ao campo, e aí ela não saiu
  document.addEventListener('focusout', ev => {
    const k = ev.target.dataset && ev.target.dataset.cada;
    if (k) setTimeout(() => { const c = $('#cada-' + k); if (S.cada[k] && !(c && c === document.activeElement)) cadaGravar(k, true); }, 200);
  });
  /* 0.74.0: a tela desenhada de novo enquanto a pessoa escolhe o arquivo (a lista acabou de abrir, outro aparelho mudou algo)
     troca o <input>, e o «change» do antigo não chegava ao documento: a foto escolhida se perdia. O próprio <input> avisa */
  const escolherArquivo = i => { if (!i) return; i.onchange = () => { if (!i.isConnected) mudouCampo({ target: i }); }; i.click(); };
  document.addEventListener('change', mudouCampo);
  function mudouCampo(ev) {
    const id = ev.target.id, t = S.folha && S.e.titulos.find(x => x.id === S.folha.id);
    if (id === 'cod-foto' && ev.target.files && ev.target.files[0]) { lerFoto(ev.target.files[0]); ev.target.value = ''; return; }
    if ((id === 'add-ler-foto' || id === 'mao-foto-arquivo') && ev.target.files && ev.target.files[0]) {  // 0.72.0: a foto diminuída, como na Conversa
      const arq = ev.target.files[0], url = URL.createObjectURL(arq), img = new Image();
      ev.target.value = '';
      img.onload = () => {
        const b = encolher(img, id === 'mao-foto-arquivo' ? 720 : 1600, 0.85).split(',')[1];
        URL.revokeObjectURL(url);
        if (id !== 'mao-foto-arquivo') return lerComIA({ anexos: [{ tipo: 'image/jpeg', b64: b }] }, 'foto');
        if (S.mao) { Object.assign(S.mao, { foto: b, sem_foto: false }); render(); }  // 0.84.0: a da capa do Escrever à mão
      };
      img.onerror = () => { URL.revokeObjectURL(url); toast('Não consegui abrir a foto.'); };
      img.src = url;
      return;
    }
    if (id === 'f-temp' && t) {
      const n = +ev.target.value;
      if (!n) { delete S.tempEsc[t.id]; mudar(t.id, { temp: 0, ep: 0, pessoa: deQuem(t) }, x => `${x.nome}: nenhum episódio visto.`).then(foi => { if (!foi) render(); }); return; }
      S.tempEsc[t.id] = n;
      render();
    }
    if (id === 'f-ep' && t && ev.target.value) {
      const de = deQuem(t), temp = S.tempEsc[t.id] != null ? S.tempEsc[t.id] : parou(t, de).temp;
      delete S.tempEsc[t.id];
      mudar(t.id, { temp, ep: +ev.target.value, pessoa: de }, x => `${x.nome}: ${de && de !== S.e.eu ? nomeDe(de) + ' ' : ''}parou em ${ep(parou(x, de).temp, parou(x, de).ep)}.`).then(foi => { if (!foi) render(); });  // não gravou: a caixa volta ao que está guardado
    }
    if (id === 'f-notas' && t) salvarNota(t.id);
    if (id === 'nov-hora' || id === 'pre-hora' || id === 'sai-hora' || id === 'ser-hora') {  // 0.52.0: o Horário das Novidades dos jogos; 0.54.0: o dos preços
      api.post('ajustes', { [id.replace('-', '_')]: ev.target.value }).then(r => { S.e.ajustes = r.ajustes; render(); }).catch(err => toast(err.message));
      return;
    }
    const k = ev.target.dataset && ev.target.dataset.ajSel;  // 0.7.0: a IA de cada uso
    if (k) {
      api.post('ajustes', { [k]: ev.target.value }).then(r => {
        S.e.ajustes = r.ajustes;
        if (k !== 'fala') S.ia = Object.assign({}, S.ia, { [k.slice(3)]: ev.target.value });
        // o Falar diz com qual vai transcrever; 0.59.0: se a IA está pronta (e o que saiu) depende da escolhida (o CorrerIA)
        if (k !== 'ia_pesquisa') carregarIA();
        render();
      }).catch(err => toast(err.message));
    }
    if (id === 'conv-foto-arquivo' && ev.target.files[0]) { lerFotos(Array.from(ev.target.files)); ev.target.value = ''; }
    if (id === 'ass-arquivo' && ev.target.files[0]) {
      const r = new FileReader();
      r.onload = () => lerAss({ arquivo: String(r.result).split(',')[1] || '' });
      r.onerror = () => toast('Não consegui ler o arquivo.');
      r.readAsDataURL(ev.target.files[0]);
      ev.target.value = '';
    }
    if (id === 'dados-arquivo' && ev.target.files[0]) {
      const f = ev.target.files[0], r = new FileReader();
      r.onload = () => { S.importar = { nome: f.name, b64: String(r.result).split(',')[1] || '' }; render(); };
      r.readAsDataURL(f);
      ev.target.value = '';
    }
  }

  // a lista muda pelo CorrerIA ou em outro aparelho: a tela vê pela revisão (a cada 20 s, com a tela à vista)
  // (0.76.0: o cursor no Procurar da barra do lado não segura: o pintarLado guarda o campo)
  setInterval(async () => {
    const a = document.activeElement;
    if (!S.e || document.visibilityState !== 'visible' || a && /^(INPUT|TEXTAREA)$/.test(a.tagName) && a.id !== 'lado-q') return;
    try { await conferirRev(); religar(); } catch (e) { /* sem conexão agora */ }
  }, 20000);
  addEventListener('online', () => { if (S.e) religar(); else if ($('#app [data-a="abrir-de-novo"]')) abrir(); });

  // 0.27.0: a barra lateral aparece ou some com a largura (o styles.css); a tela desenha de novo junto (o Mais sem o que a barra
  // já tem; 0.74.0: os Filtros como começam em cada um e a ficha em pares)
  try { matchMedia(LADO_MQ).addEventListener('change', render); } catch (e) { /* navegador antigo */ }

  history.replaceState({ t: 'agora' }, '');
  // 0.74.0: sem conexão na abertura, a frase e o Tentar de novo (era uma tela vazia, com o erro em inglês)
  // 0.75.2: sem conexão ou com o app reiniciando, tenta de novo sozinho a cada 5 segundos
  function abrir() {
    clearTimeout(abrir.t);
    return carregar().catch(err => {
      if (S.e) return;
      const h = `<div class="boot">${deNovo(err.semRede ? err.message : 'Não consegui abrir o OdisseIA. ' + err.message, 'abrir-de-novo')}</div>`;
      if (abrir.h !== h || !$('#app [data-a="abrir-de-novo"]')) $('#app').innerHTML = abrir.h = h;
      if (err.semRede) abrir.t = setTimeout(abrir, 5000);
    });
  }
  abrir();
  // 0.23.0: o Tab preso na janela de cima e as setas nas escolhas, no computador (o teclas.js, o mesmo em todos os apps)
  // 0.24.0: o Abrir tudo e o Fechar tudo; 0.26.0, nas janelas também, numa linha no alto (o dono: "faltou o abrir tudo e
  // fechar tudo dentro das telas de cadastro")
  if (window.dobrarTudo) window.dobrarTudo.observar(document, { janelas: [{ janela: '.folha-corpo', topo: '.folha-cab', cabecas: '.campo > .dobra-campo[aria-expanded]' }] });  // o botão no .folha-cab, antes do X
  // 0.26.0 (o dono: "nas telas de configurações o abrir tudo e fechar vale para todas as abas"): por um instante, as
  // Configurações desenham os cartões de todas as abas, e o Abrir tudo e o Fechar tudo tocam em todos
  document.addEventListener('dobrartudo-todas', (e) => { S.cfgTodas = !!e.detail.liga; semPular('#app .dobrar-tudo', render); });
  /* 0.25.0 (o dono: "Só pressionar Scroll do meio no menu lateral deveria abrir uma nova página"): o botão do meio do mouse
     (ou Ctrl + clique) numa linha da barra lateral abre a tela numa aba nova (o abanova.js, o mesmo em todos os apps), pelo
     painel do Home Assistant (/app/<slug>/<caminho>), que passa o resto do endereço por mensagem (home-assistant/properties) */
  if (window.abaNova) window.abaNova.ligar(document);
  // 0.44.0 (o dono: "os textos nunca devem cortar nos botões, em todos os apps"): sem o ícone, a linha de baixo, a letra
  // menor (o semcorte.js, o mesmo em todos os apps)
  if (window.semCorte) window.semCorte.observar(document, { botoes: '.seg > button, .modo > button, .temas > button, .btn, .escolha, .chip, .f-chip' });
  // 0.31.0: a ordem da página em volta (o CorrerIA), só dela e da mesma origem: fechar é o mesmo que tocar no X (o + daqui
  // não tem Salvar: nunca pergunta)
  if (JANELA) {
    window.addEventListener('message', e => {
      if (e.source !== window.parent || e.origin !== location.origin || !e.data || e.data.novo !== 'fechar' || JANELA.fim) return;
      if (!JANELA.aberta) { JANELA.fim = true; avisar('fechou'); return; }  // ainda abrindo
      guardaFechar();
    });
  } else if (window.parent !== window) {
    let visto = null;
    window.addEventListener('message', e => {
      if (e.source !== window.parent || (e.origin && e.origin !== location.origin) || !e.data || e.data.type !== 'home-assistant/properties') return;
      const p = String((e.data.route && e.data.route.path) || '').replace(/\/+$/, '');
      if (p === visto) return;
      visto = p;
      const m = /^\/buscar\/([a-z]+)$/.exec(p), nv = /^\/novo\/([a-z_]{1,20})$/.exec(p), ct = /^\/categoria\/(\w+)$/.exec(p);
      if (nv) abrirNovo(nv[1]);
      else if (m && SIT[m[1]]) soSituacao(m[1]);
      else if (ct) soCategoria(ct[1]);  // 0.76.0
      else if (/^\/(agora|buscar|vistos|mais|config|sobre|categorias|graficos|relatorio|pesquisas|biblioteca)$/.test(p)) ir(p.slice(1));
    });
    try { window.parent.postMessage({ type: 'home-assistant/subscribe-properties' }, '*'); } catch (e) { /* fora do Home Assistant */ }
  }
  if (window.tecladoComputador) window.tecladoComputador({ raiz: () => document, janelas: '#janela .folha, #janela .sair-caixa', grupos: '.escolhas, .modo, .cores, .temas, [role=radiogroup], [role=group]', adicionar: '.add-top, #nav [data-a="adicionar"]' });
  // 0.60.0 (o dono: "se eu aperto f3 ele abre o conversa, mas quando aperto f3 de novo ele não fecha a conversa, ajustar,
  // para todos os apps"): o teclas.js (igual em todos os apps) abre pelo Conversar e, com uma janela aberta, deixa a tecla
  // passar; aqui, com a Conversa por cima, o F3 fecha pelo mesmo caminho do X dela (o guardaFechar)
  /* 0.80.0 (o dono, com a lista de ideias: "Os 8 juntos / Pode fazer essa sessão inteira"): a tecla «/» leva ao Procurar da tela, como no ResolvIA; sem ele, ao das Mídias. Não vale com uma janela
     aberta nem enquanto se escreve. */
  document.addEventListener('keydown', ev => {
    if (ev.key !== '/' || ev.ctrlKey || ev.metaKey || ev.altKey || ev.defaultPrevented || S.folha || S.sair || (window.__selectSheet && window.__selectSheet.isOpen())) return;
    if (ev.target.closest && ev.target.closest('input, textarea, select, [contenteditable]')) return;
    ev.preventDefault();
    const campo = () => [...document.querySelectorAll('#app input[type=search]')].find(i => i.offsetWidth);
    if (!campo()) ir('buscar');
    const c = campo(); if (c) { c.focus(); c.select(); }
  });
  document.addEventListener('keydown', ev => {
    if (ev.key !== 'F3' || ev.shiftKey || ev.ctrlKey || ev.altKey || ev.metaKey || ev.repeat || ev.defaultPrevented) return;
    if (!(S.folha && S.folha.tipo === 'conversa') || S.sair || (window.__selectSheet && window.__selectSheet.isOpen())) return;
    ev.preventDefault();
    guardaFechar();
  });
})();

// O teclado do celular: ao abrir uma janela, o campo recebe o foco enquanto ela ainda sobe, e o navegador rola as páginas
// em volta do app (a do Home Assistant) para "mostrar" o campo: a barra de cima some e a janela fica fora do lugar, até
// um toque. Aqui, quando um campo de texto recebe o foco (e quando o teclado muda a altura da tela), as páginas em volta
// voltam para o começo. A página do próprio app não é tocada. O mesmo código em todos os apps da família (teclado.js).
(function (win) {
  if (!win || win.__tecladoCalmo) return;
  win.__tecladoCalmo = true;
  // Nada abre o teclado sozinho (o dono: "tira de todos os apps essa merda de recurso de abrir automático o teclado"):
  // no celular, o foco num campo de texto só vem do toque da pessoa nele. O foco que o app põe (ao abrir uma janela, a
  // Conversa, um formulário) só vale se a pessoa já estava escrevendo: um campo com o foco agora ou há menos de 1 s.
  const fino = win.matchMedia && win.matchMedia("(hover: none) and (pointer: coarse)");
  const P = win.HTMLElement && win.HTMLElement.prototype;
  if (fino && fino.matches && P && P.focus) {
    let escrevendo = null, saiu = 0, toque = null, toqueEm = 0;
    const texto = (t) => {
      if (!t || !t.tagName || t.disabled || t.readOnly) return false;
      if (t.isContentEditable || t.tagName === "TEXTAREA") return true;
      return t.tagName === "INPUT" && /^(text|search|email|number|tel|url|password|)$/.test((t.getAttribute("type") || "").toLowerCase());
    };
    const alvo = (e) => (e.composedPath && e.composedPath()[0]) || e.target;
    const pode = () => !!escrevendo || Date.now() - saiu < 1000;
    // o toque foi no campo, no rótulo dele ou numa área de escrever (data-escrever: a folha do MemorIA, que põe o cursor ali)
    const tocou = (t) => {
      if (!toque || Date.now() - toqueEm > 1500) return false;
      if (toque === t || (t.contains && t.contains(toque))) return true;
      const r = toque.closest && toque.closest("label");
      return !!(r && (r.contains(t) || (r.htmlFor && r.htmlFor === t.id))) || !!(toque.closest && toque.closest("[data-escrever]"));
    };
    win.addEventListener("pointerdown", (e) => { toque = alvo(e); toqueEm = Date.now(); }, true);
    win.addEventListener("focusin", (e) => {
      const t = alvo(e);
      if (!texto(t)) { escrevendo = null; return; }
      // o foco que o navegador põe sozinho (a primeira caixa de uma janela que abre) também sai
      if (!pode() && !tocou(t)) { t.blur(); return; }
      escrevendo = t;
    }, true);
    // só a saída do campo em que a pessoa escrevia abre o prazo de 1 s: o foco que o navegador pôs e saiu (acima) não abre
    win.addEventListener("focusout", (e) => { const t = alvo(e); if (texto(t)) { if (t === escrevendo) saiu = Date.now(); escrevendo = null; } }, true);
    const focar = P.focus;
    P.focus = function () {
      if (texto(this) && !pode() && !tocou(this)) return;
      return focar.apply(this, arguments);
    };
  }
  const voltar = () => {
    for (const w of [win.parent, win.top]) {
      try {
        if (!w || w === win) continue;
        const el = w.document && w.document.scrollingElement;
        if (w.scrollY || (el && el.scrollTop)) w.scrollTo(0, 0);
      } catch (e) { /* outra origem: não dá para mexer */ }
    }
  };
  let ate = 0;
  const ciclo = () => { voltar(); if (Date.now() < ate) win.setTimeout(ciclo, 60); };
  win.addEventListener("focusin", (e) => {
    const t = (e.composedPath && e.composedPath()[0]) || e.target;
    if (!t || !/^(INPUT|TEXTAREA)$/.test(t.tagName || "")) return;
    const parado = Date.now() >= ate;
    ate = Date.now() + 900; // a janela sobe em 0,3 s e o teclado, logo depois
    if (parado) ciclo();
  }, true);
  if (win.visualViewport) win.visualViewport.addEventListener("resize", voltar);
})(window);
