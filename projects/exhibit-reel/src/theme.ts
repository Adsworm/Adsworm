// Adsworm colours (brands/adsworm/brand.json) in two skins. `paper` is the default for this format: the tactile
// cards and slabs need a light ground. `night` is the navy brand ground for a darker reel.
export const W = 1080;
export const H = 1920;
export const MARGIN = 90;
// Stage: where each beat's exhibit lives. Everything below CAPTION_Y + 120 is furniture (axis, ghost number).
export const STAGE = {x: MARGIN, y: 330, w: W - 2 * MARGIN, h: 760};
export const CAPTION_Y = 1150;
export const AXIS_Y = 1400;

export type Tone = 'ink' | 'accent' | 'gold' | 'steel' | 'bright';
export type Theme = {
  name: string;
  bg: string;
  bg2: string;
  ink: string;
  sub: string;
  card: string;
  cardInk: string;
  hair: string;
  shadow: string;
  ghost: string;
  tone: Record<Tone, {fill: string; deep: string; on: string}>;
};

const tones = {
  accent: {fill: '#1B5EF7', deep: '#0F3BA6', on: '#FFFFFF'},
  gold: {fill: '#C8A96E', deep: '#96793F', on: '#080C14'},
  steel: {fill: '#8E8F93', deep: '#5F6066', on: '#FFFFFF'},
  bright: {fill: '#2B7BFF', deep: '#1650B8', on: '#FFFFFF'},
};

export const THEMES: Record<'paper' | 'night', Theme> = {
  paper: {
    name: 'paper',
    bg: '#EFECE4',
    bg2: '#E2DED3',
    ink: '#080C14',
    sub: '#6B6E76',
    card: '#FFFFFF',
    cardInk: '#080C14',
    hair: 'rgba(8,12,20,0.10)',
    shadow: 'rgba(8,12,20,0.16)',
    ghost: 'rgba(8,12,20,0.045)',
    tone: {ink: {fill: '#080C14', deep: '#000000', on: '#FFFFFF'}, ...tones},
  },
  night: {
    name: 'night',
    bg: '#080C14',
    bg2: '#0D1320',
    ink: '#F0EEE8',
    sub: '#8E8F93',
    card: '#F0EEE8',
    cardInk: '#080C14',
    hair: 'rgba(240,238,232,0.14)',
    shadow: 'rgba(0,0,0,0.5)',
    ghost: 'rgba(240,238,232,0.05)',
    tone: {ink: {fill: '#F0EEE8', deep: '#B9B6AC', on: '#080C14'}, ...tones},
  },
};

export const SERIES: Tone[] = ['ink', 'accent', 'gold', 'bright', 'steel'];
export const body = 'DM Sans';
export const display = 'Bebas Neue';
