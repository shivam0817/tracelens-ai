import {mkdirSync,copyFileSync} from 'node:fs'
mkdirSync('app',{recursive:true})
for(const file of ['layout.tsx','page.tsx','style.css'])copyFileSync(file,'app/'+file)