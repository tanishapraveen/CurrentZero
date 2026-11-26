// Offline raster proof of the original SVG keyframes; not a Jitter export.
const fs = require('node:fs/promises');
const path = require('node:path');

async function main() {
  const sharpLocation = process.argv[2];
  if (!sharpLocation) throw new Error('Pass the reviewed local Sharp package path.');
  const sharp = require(sharpLocation);
  const root = path.resolve(__dirname, '..');
  const source = path.join(root, 'shared/content/history_lab/iloveyou_2000/source/storyboard');
  const destination = path.join(root, 'frontend/build/history-lab-source-review');
  await fs.mkdir(destination, { recursive: true });
  const tiles = [];
  for (let index = 1; index <= 6; index += 1) {
    const name = `shot_${String(index).padStart(2, '0')}`;
    await sharp(path.join(source, `${name}.svg`))
      .resize(1280, 720).png().toFile(path.join(destination, `${name}.png`));
    tiles.push({
      input: await sharp(path.join(source, `${name}.svg`)).resize(640, 360).png().toBuffer(),
      left: ((index - 1) % 2) * 640,
      top: Math.floor((index - 1) / 2) * 360,
    });
  }
  await sharp({ create: { width: 1280, height: 1080, channels: 4, background: '#07131d' } })
    .composite(tiles).png().toFile(path.join(destination, 'contact-sheet.png'));
  console.log('Rendered six static keyframes and a contact sheet. No motion export.');
}

main().catch(() => {
  console.error('Static storyboard render failed. Verify local Sharp and SVG sources.');
  process.exitCode = 1;
});
