// Stand-in for the three Firebase modules (app, auth, firestore) used by the site; talks to dev.mjs.
const O = '', U = () => JSON.parse(localStorage.getItem('fakeuser') || 'null');
const call = async q => { const r = await (await fetch(O + '/__fs', {method: 'POST', body: JSON.stringify({...q, uid: (U() || {}).uid || null})})).json(); if (r.err) { const e = new Error(r.err + ' ' + (r.at || '') + ' ' + (r.errs || [])); e.code = r.err; if (!localStorage.getItem('quiet')) console.warn('FS', e.message); throw e; } return r; };
export class Timestamp { constructor(m) { this.m = m; } toMillis() { return this.m; } static fromMillis(m) { return new Timestamp(m); } }
const enc = v => v === undefined ? (() => { throw new Error('undefined value'); })() : v instanceof Timestamp ? {__t: v.m} : v instanceof Date ? {__t: +v} : Array.isArray(v) ? v.map(enc) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, enc(x)])) : v;
const dec = v => v && v.__t !== undefined ? new Timestamp(v.__t) : Array.isArray(v) ? v.map(dec) : v && typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, dec(x)])) : v;
const snap = (p, d) => ({id: p.split('/').pop(), ref: {p}, exists: () => d != null, data: () => dec(d)});
export const initializeApp = () => ({}), getFirestore = () => ({}), collection = (d, ...s) => ({c: s.join('/')});
const rid = () => [...Array(20)].map(() => 'ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnpqrstuvwxyz23456789'[Math.random() * 56 | 0]).join('');
export const doc = (d, ...s) => ({p: d && d.c ? d.c + '/' + (s[0] || rid()) : s.join('/')});
export const serverTimestamp = () => ({__now: 1}), increment = n => ({__inc: n}), where = (f, o, v) => ({w: [f, o, v]}), orderBy = (f, d) => ({o: [f, d]}), limit = n => ({l: n});
export const query = (c, ...x) => ({c: c.c, w: x.filter(y => y.w).map(y => [y.w[0], y.w[1], enc(y.w[2])]), o: (x.find(y => y.o) || {}).o, l: (x.find(y => y.l) || {}).l});
export const getDoc = async r => snap(r.p, (await call({k: 'get', p: r.p})).d), getDocs = async q => { const L = (await call({k: 'q', c: q.c, w: q.w || [], o: q.o, l: q.l})).L.map(([p, d]) => snap(p, d)); return {docs: L, size: L.length, empty: !L.length}; };
export const getCountFromServer = async q => { const s = await getDocs(q.w ? q : {c: q.c}); return {data: () => ({count: s.size})}; };
const W = (op, r, d, o) => ({op, p: r.p, ...(d ? {d: enc(d)} : {}), ...(o && o.merge ? {merge: true} : {})});
export const setDoc = (r, d, o) => call({k: 'c', W: [W('set', r, d, o)]}), updateDoc = (r, d) => call({k: 'c', W: [W('update', r, d)]}), deleteDoc = r => call({k: 'c', W: [W('delete', r)]}), addDoc = async (c, d) => { const r = doc(c); await setDoc(r, d); return {...r, id: r.p.split('/').pop()}; };
export const writeBatch = () => { const L = []; return {set: (r, d, o) => L.push(W('set', r, d, o)), update: (r, d) => L.push(W('update', r, d)), delete: r => L.push(W('delete', r)), commit: () => call({k: 'c', W: L})}; };
export const runTransaction = async (d, f) => { const L = [], w = o => (r, x, y) => { L.push(W(o, r, x, y)); }; const v = await f({get: r => { if (L.length) throw new Error('Firestore transactions require all reads to be executed before all writes.'); return getDoc(r); }, set: w('set'), update: w('update'), delete: w('delete')}); if (L.length) await call({k: 'c', W: L}); return v; };
const wrap = u => u && {uid: u.uid, displayName: u.name, email: u.email, getIdToken: async () => 'x.' + btoa(JSON.stringify({user_id: u.uid})).replace(/=/g, '') + '.x', getIdTokenResult: async () => ({claims: {email_verified: u.v !== false}})};
export const getAuth = () => ({get currentUser() { return wrap(U()); }}), onAuthStateChanged = (a, f) => { setTimeout(() => f(wrap(U())), 5); }, signOut = async () => localStorage.removeItem('fakeuser'), deleteUser = signOut; export class GoogleAuthProvider {}
