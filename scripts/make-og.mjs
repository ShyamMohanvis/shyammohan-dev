// Renders public/og.png (1200x630) for social sharing.
import sharp from 'sharp';

const svg = `
<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630">
  <defs>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#1b2a44"/><stop offset="0.55" stop-color="#d99c62"/><stop offset="1" stop-color="#3a2a22"/>
    </linearGradient>
  </defs>
  <rect width="1200" height="630" fill="url(#sky)"/>
  <circle cx="860" cy="330" r="70" fill="#ffe2b0" opacity="0.95"/>
  <path d="M0 420 L170 330 L300 400 L470 300 L640 410 L800 340 L1000 430 L1200 350 L1200 630 L0 630Z" fill="#26323f"/>
  <path d="M0 500 L220 440 L420 490 L640 450 L900 500 L1200 460 L1200 630 L0 630Z" fill="#14100e"/>
  <g fill="#0e1612"><path d="M120 520 l40 -120 l40 120z"/><path d="M190 530 l50 -150 l50 150z"/><path d="M980 520 l45 -130 l45 130z"/></g>
  <rect width="1200" height="630" fill="#0d0b0a" opacity="0.28"/>
  <text x="80" y="300" font-family="Georgia, 'Times New Roman', serif" font-size="150" letter-spacing="14" fill="#f2e9d8">SHYAM</text>
  <text x="84" y="370" font-family="Georgia, serif" font-size="38" fill="#f2e9d8" opacity="0.92">Shyam Mohan Vishwakarma</text>
  <text x="84" y="420" font-family="Arial, Helvetica, sans-serif" font-size="26" letter-spacing="4" fill="#e8a05a">FULL-STACK DEVELOPER · AI &amp; ML</text>
  <text x="84" y="560" font-family="Arial, Helvetica, sans-serif" font-size="22" letter-spacing="3" fill="#f2e9d8" opacity="0.8">AN INTERACTIVE 3D PORTFOLIO</text>
</svg>`;

await sharp(Buffer.from(svg)).png({ compressionLevel: 9 }).toFile('public/og.png');
console.log('wrote public/og.png');
