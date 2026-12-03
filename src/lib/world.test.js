import { describe, expect, it } from 'vitest';
import { framingShift, isShortScreen, shiftWithin, teamShotDolly } from './world';

describe('framing guard: keeping the character out from behind the story card', () => {
  it('leaves a well-placed subject on the base shift', () => {
    expect(framingShift(0.11, 0, 0.3)).toBe(0.11);
    expect(framingShift(0.11, -0.2, 0.3)).toBe(0.11);
  });

  it('moves the picture left just enough to bring a subject back inside the right-hand limit', () => {
    // at x = 0.9 with the card starting at 0.3, the picture must move 0.3 of its width (0.6 in NDC)
    expect(framingShift(0.11, 0.9, 0.3)).toBeCloseTo(0.3, 5);
    const shift = framingShift(0.11, 0.9, 0.3);
    expect(0.9 - 2 * shift).toBeCloseTo(0.3, 5);
  });

  it('never leaves the subject past the right-hand limit when it can be avoided', () => {
    for (let x = -0.9; x <= 1.4; x += 0.1) {
      const shift = framingShift(0.11, x, 0.2);
      expect(x - 2 * shift).toBeLessThanOrEqual(0.2 + 1e-9);
    }
  });

  it('eases the picture right to rescue a subject at the left edge', () => {
    const shift = framingShift(0.11, -1, 0.3);
    expect(shift).toBeLessThan(0.11);
    expect(-1 - 2 * shift).toBeCloseTo(-0.88, 5);
  });

  it('puts clearing the card ahead of the left edge when both cannot be met', () => {
    // the card limit is so far left that the minimum shift exceeds the left-edge maximum
    expect(framingShift(0.2, 0.9, -0.28)).toBeCloseTo((0.9 + 0.28) / 2, 5);
  });

  it('shiftWithin picks the nearest value in range, and the minimum on conflict', () => {
    expect(shiftWithin(0.5, 0.1, 0.3)).toBe(0.3);
    expect(shiftWithin(0, 0.1, 0.3)).toBe(0.1);
    expect(shiftWithin(0.2, 0.1, 0.3)).toBe(0.2);
    expect(shiftWithin(0.2, 0.4, 0.3)).toBe(0.4);
  });
});

describe('team-photo camera distance', () => {
  it('keeps the authored framing on tablets and other near-square screens', () => {
    expect(teamShotDolly(1024 / 768, 768)).toBe(1);
    expect(teamShotDolly(768 / 1024, 1024)).toBe(1);
    expect(teamShotDolly(375 / 812, 812)).toBe(1);
  });

  it('moves in the most (about 0.8) on large 16:9 and wider screens', () => {
    // 16:9 is an aspect of 1.778, just under the 1.8 where the ramp saturates, so it is ~0.805.
    [[1440, 810], [1920, 1080], [1366, 768]].forEach(([w, h]) => {
      expect(teamShotDolly(w / h, h)).toBeGreaterThanOrEqual(0.8);
      expect(teamShotDolly(w / h, h)).toBeLessThan(0.81);
    });
    expect(teamShotDolly(2560 / 1080, 1080)).toBeCloseTo(0.8, 5);
  });

  it('eases in between, never leaving the 0.8 to 1 range', () => {
    const mid = teamShotDolly(1280 / 800, 800);
    expect(mid).toBeGreaterThan(0.8);
    expect(mid).toBeLessThan(1);
    expect(teamShotDolly(1280 / 720, 720)).toBeGreaterThan(0.8);
    for (let aspect = 0.4; aspect <= 3; aspect += 0.1) {
      for (let height = 300; height <= 1400; height += 50) {
        const k = teamShotDolly(aspect, height);
        expect(k).toBeGreaterThanOrEqual(0.8);
        expect(k).toBeLessThanOrEqual(1);
      }
    }
  });

  it('uses a gentler move on short landscape screens', () => {
    expect(isShortScreen(812 / 375, 375)).toBe(true);
    expect(isShortScreen(568 / 320, 320)).toBe(true);
    expect(teamShotDolly(812 / 375, 375)).toBe(0.85);
  });

  it('does not treat a short portrait window or a normal screen as short', () => {
    expect(isShortScreen(0.8, 500)).toBe(false);
    expect(isShortScreen(1440 / 810, 810)).toBe(false);
  });

  it('keeps shorter large windows from moving in as far, so the labels stay clear of the team panel', () => {
    expect(teamShotDolly(1440 / 600, 600)).toBeGreaterThan(teamShotDolly(1440 / 810, 810));
  });
});
