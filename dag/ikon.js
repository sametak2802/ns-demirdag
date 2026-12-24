// ikon.js: eşya resimleri tek dosyada, sıraya göre
import { ESYA } from './veri.js';
const SIRA = Object.keys(ESYA), KOL = 8, SAT = Math.ceil(SIRA.length / KOL);
export const ikon = (el, id) => { const k = SIRA.indexOf(id); el.style.backgroundPosition = `${(k % KOL) / (KOL - 1) * 100}% ${Math.floor(k / KOL) / (SAT - 1) * 100}%`; el.style.backgroundSize = `${KOL * 100}% ${SAT * 100}%`; };
