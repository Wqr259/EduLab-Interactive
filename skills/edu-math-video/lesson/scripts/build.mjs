#!/usr/bin/env node
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { compile, toSrt, expandIntro } from './compile.mjs';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
export const STYLES = ['chalk', 'lab', 'whiteboard', 'notebook'];

export function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a.startsWith('--')) { const k = a.slice(2); const v = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; out[k] = v; }
    else out._.push(a);
  }
  return out;
}

export function makePage(timeline) {
  const nm = (p) => pathToFileURL(path.join(ROOT, 'node_modules', p)).href;
  const fonts = ['katex/dist/katex.min.css', 'lxgw-wenkai-webfont/style.css', '@fontsource/noto-serif-sc/400.css', '@fontsource/noto-serif-sc/600.css', '@fontsource/noto-sans-sc/400.css', '@fontsource/zcool-kuaile/400.css', '@fontsource/jetbrains-mono/400.css'];
  const eng = (f) => fs.readFileSync(path.join(ROOT, 'engine', f), 'utf8');
  const scripts = `<script src="${nm('katex/dist/katex.min.js')}"></script>\n` + ['core.js', 'figure.js', 'themes.js', 'player.js'].map((f) => `<script>\n${eng(f)}\n</script>`).join('\n');
  const data = JSON.stringify(timeline).replace(/</g, '\\u003c');
  const title = (timeline.meta.title || '解题视频').replace(/[<&]/g, '');
  return eng('page.html')
    .replaceAll('{{TITLE}}', title)
    .replace('{{FONT_LINKS}}', fonts.map((f) => `<link rel="stylesheet" href="${nm(f)}">`).join('\n'))
    .replace('{{THEME_CSS}}', () => eng('themes.css'))
    .replace('{{SCRIPTS}}', () => scripts)
    .replace('{{AUDIO}}', '')
    .replace('{{DATA}}', () => data);
}

export async function build(lessonPath, opts = {}) {
  const lesson = expandIntro(JSON.parse(fs.readFileSync(lessonPath, 'utf8')));
  lesson.meta = lesson.meta || {};
  if (opts.style) lesson.meta.style = opts.style;
  if (!STYLES.includes(lesson.meta.style || 'chalk')) throw new Error(`未知风格 ${lesson.meta.style}，可选：${STYLES.join(' / ')}`);
  const outDir = path.resolve(opts.out || path.dirname(lessonPath));
  fs.mkdirSync(outDir, { recursive: true });
  const beats = lesson.scenes.flatMap((s) => s.beats);
  const clips = beats.map(beat => ({
    duration: Math.max(2, Array.from(beat.say || '').length / 5),
    words: [],
  }));
  const tl = compile(lesson, clips);
  delete tl.audio;
  fs.writeFileSync(path.join(outDir, 'timeline.json'), JSON.stringify(tl, null, 1));
  fs.writeFileSync(path.join(outDir, 'preview.html'), makePage(tl));
  fs.writeFileSync(path.join(outDir, 'subtitles.srt'), toSrt(tl.captions));
  return { timeline: tl, outDir };
}

if (import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = parseArgs(process.argv.slice(2));
  if (!args._[0]) { console.error('usage: node build.mjs <lesson.json> [--style s] [--out dir] [--preview]'); process.exit(2); }
  build(args._[0], { style: args.style, out: args.out, preview: args.preview }).then(({ timeline, outDir }) => {
    console.log(JSON.stringify({ outDir, style: timeline.style, duration: timeline.duration, captions: timeline.captions.length, warnings: timeline.warnings }, null, 1));
  }).catch((e) => { console.error('构建失败：' + e.message); process.exit(1); });
}
