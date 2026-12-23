import assert from 'node:assert/strict';
import {API} from './src/config.js';
import {predire} from './src/service.js';
const benali={montant:1800,anciennete:30,freq_24h:4,nuit:1};
const r=await predire(API,benali);
assert.equal(r.probabilite,0.8899); assert.equal(r.fraude,true);
console.log('Mobile Benali 0.8899 ref='+r.id_requete);
for (const [label,api,data,delay,expected] of [
 ['invalid',API,{...benali,montant:-5},8000,'Donnees saisies invalides.'],
 ['key',{...API,cle:'cle-perdue'},benali,8000,'Application non autorisee.'],
 ['offline',{...API,url:'http://localhost:8999'},benali,3000,'Pas de connexion au service.'],
 ['timeout',{...API,url:'http://localhost:8998'},benali,8000,'Le service ne repond pas, reessayez.']
]) {
 await assert.rejects(predire(api,data,delay),e=>e.message===expected);
 console.log(label+' -> '+expected);
}
