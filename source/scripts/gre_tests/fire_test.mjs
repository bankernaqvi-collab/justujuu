// The account copy against Firebase's own library (needs: npm i firebase, run from that folder). setDoc checks the shape of the
// data before anything is sent, so no network or account is needed. An unfinished mock holds a list inside a list.
import {readFileSync} from 'node:fs'; import {createRequire} from 'node:module'; import {pathToFileURL} from 'node:url';
const req = createRequire(process.cwd() + '/x.js');
const {initializeApp} = await import(pathToFileURL(req.resolve('firebase/app')).href), F = await import(pathToFileURL(req.resolve('firebase/firestore')).href);
const db = F.getFirestore(initializeApp({projectId: 'test', apiKey: 'x', appId: 'x'})); await F.disableNetwork(db);
const P = {v: 3, ts: 5, att: {G1: [1, 5, 30.5, 1, 1, 'tc', 2, 'V', 0, 1, 0, 0]}, sims: [], run: {ts: 5, S: {mock: 1, secs: [{key: 'V1', ans: [[0], [1, 2], null, '25/36']}]}}};
const ref = F.doc(db, 'users', 'u', 'gre', 'progress');
const tryIt = async d => { try { const r = await Promise.race([F.setDoc(ref, d).then(() => 'ok'), new Promise(r => setTimeout(() => r('accepted'), 400))]); return r; } catch (e) { return 'refused: ' + e.message; } };
const a = await tryIt(P); console.log((/refused.*[Nn]ested/.test(a) ? 'PASS' : 'FAIL') + ' 3 BEFORE: the old way of saving an unfinished mock is refused by Firebase :: ' + a);
const src = readFileSync(new URL('../../assets/app.js', import.meta.url), 'utf8');
const save = src.match(/async greSave\(p\) \{ await fb\.fs\.setDoc\(.*?, (\{j: .*?\})\); \}/)[1], load = src.match(/const x = d\.data\(\); return (.*?); \},/)[1];
const doc = new Function('p', 'return (' + save + ')')(P), b = await tryIt(doc); console.log((b === 'accepted' ? 'PASS' : 'FAIL') + ' 3 AFTER: the new way is accepted :: ' + b);
const back = new Function('x', 'return ' + load); console.log((JSON.stringify(back(doc)) === JSON.stringify(P) && back(P) === P ? 'PASS' : 'FAIL') + ' 3 it is read back unchanged, and copies saved the old way can still be read');
process.exit(0);
