import fs from 'node:fs';

let content = fs.readFileSync('src/scene/Character.jsx', 'utf8');
content = content.replace(
  "export const AVATAR_URL = `${import.meta.env.BASE_URL}models/${AVATAR_FILES[avatarParam] || 'shyam_avatar'}.glb`;",
  "export const AVATAR_URL = `${import.meta.env.BASE_URL}models/${AVATAR_FILES[avatarParam] || 'shyam_final_candidate'}.glb`;"
);
fs.writeFileSync('src/scene/Character.jsx', content, 'utf8');
console.log('Successfully set AVATAR_URL to shyam_final_candidate');
