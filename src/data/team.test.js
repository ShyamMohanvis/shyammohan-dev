import { existsSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { FORMATION_ORIGIN, TEAM_MEMBERS, memberById } from './team';
import { ACHIEVEMENT } from './stories';
import { SCENES, formation, groundY, pathX, zAt } from '../lib/world';

const VERIFIED_NAMES = ['Shyam Mohan Vishwakarma', 'Arpit', 'Prakhar', 'Pranav'];
const publicFile = (url) => fileURLToPath(new URL(`../../public/${url.replace(/^\//, '')}`, import.meta.url));

describe('achievement team: who is on stage', () => {
  it('has exactly four members with unique ids', () => {
    expect(TEAM_MEMBERS).toHaveLength(4);
    expect(new Set(TEAM_MEMBERS.map((m) => m.id)).size).toBe(4);
  });

  it('lists only the four verified people, Shyam first', () => {
    expect(TEAM_MEMBERS.map((m) => m.displayName)).toEqual(VERIFIED_NAMES);
  });

  it('makes Shyam the only main character', () => {
    const mains = TEAM_MEMBERS.filter((m) => m.mainCharacter);
    expect(mains.map((m) => m.id)).toEqual(['shyam']);
  });

  it('credits the portfolio owner once and everyone else as a team member', () => {
    expect(memberById('shyam').role).toBe('PORTFOLIO OWNER');
    TEAM_MEMBERS.filter((m) => !m.mainCharacter).forEach((m) => expect(m.role).toBe('TEAM MEMBER'));
  });
});

describe('achievement team: name to character mapping', () => {
  it('looks every member up by id, never by position', () => {
    TEAM_MEMBERS.forEach((m) => expect(memberById(m.id)).toBe(m));
    expect(memberById('nobody')).toBeUndefined();
  });

  it('keeps each floating label in step with the member name', () => {
    TEAM_MEMBERS.forEach((m) => {
      expect(m.labelLines.join(' ')).toBe(m.name);
      expect(m.name).toBe(m.displayName.toUpperCase());
    });
  });

  it('feeds the credit panel and the Lite version from the same members, in the same order', () => {
    expect(ACHIEVEMENT.team).toEqual(TEAM_MEMBERS.map((m) => m.displayName));
  });
});

describe('achievement team: four distinct characters', () => {
  it('gives each person their own model file, and the file exists', () => {
    const urls = TEAM_MEMBERS.map((m) => m.model);
    expect(new Set(urls).size).toBe(4);
    urls.forEach((url) => expect(existsSync(publicFile(url)), url).toBe(true));
  });

  it('gives each teammate a different outfit', () => {
    const teammates = TEAM_MEMBERS.filter((m) => !m.mainCharacter);
    const outfits = teammates.map((m) => JSON.stringify(m.palette));
    expect(new Set(outfits).size).toBe(teammates.length);
    teammates.forEach((m) => expect(Object.keys(m.palette).length).toBeGreaterThan(2));
  });

  it('gives each teammate their own idle timing so they do not move in unison', () => {
    const timings = TEAM_MEMBERS.filter((m) => !m.mainCharacter).map((m) => `${m.idle}@${m.idleSpeed}`);
    expect(new Set(timings).size).toBe(timings.length);
  });

  it('starts each teammate well behind the lead and to a different side, so they run in past the camera and never pop into view', () => {
    const teammates = TEAM_MEMBERS.filter((m) => !m.mainCharacter);
    teammates.forEach((m) => {
      expect(m.follow[1], `${m.id} depth`).toBeGreaterThanOrEqual(10);
      expect(Math.abs(m.follow[0]), `${m.id} side`).toBeGreaterThanOrEqual(3);
    });
    expect(new Set(teammates.map((m) => m.follow.join(','))).size).toBe(teammates.length);
  });

  it('staggers the label reveal, one member after another', () => {
    const delays = TEAM_MEMBERS.map((m) => m.delay);
    expect(delays).toEqual([...delays].sort((a, b) => a - b));
    expect(new Set(delays).size).toBe(4);
  });
});

describe('achievement team: formation on the stage', () => {
  const xs = TEAM_MEMBERS.map((m) => m.position[0]);

  it('lines the team up left to right in listing order, with no two in the same spot', () => {
    expect(xs).toEqual([...xs].sort((a, b) => a - b));
    expect(new Set(xs).size).toBe(4);
  });

  it('leaves at least two units between neighbours so bodies and labels do not overlap', () => {
    for (let i = 1; i < xs.length; i++) expect(xs[i] - xs[i - 1]).toBeGreaterThanOrEqual(2);
  });

  it('keeps the formation centred on the trophy', () => {
    expect(xs.reduce((a, b) => a + b, 0)).toBeCloseTo(0, 5);
  });

  it('puts everyone on the raised stage floor', () => {
    TEAM_MEMBERS.forEach((m) => {
      const x = FORMATION_ORIGIN[0] + m.position[0];
      expect(groundY(x, FORMATION_ORIGIN[2] + m.position[2])).toBeCloseTo(0.9, 5);
    });
  });

  it('brings the scroll-driven lead character to Shyam\'s own spot when the stand begins', () => {
    const [standStart, standEnd] = SCENES[1].stand;
    const lead = memberById('shyam').position[0];
    formation.scale = 1;
    expect(pathX(zAt(standStart))).toBeCloseTo(lead, 5);
    expect(pathX(zAt(standEnd))).toBeCloseTo(lead, 5);
  });

  it('holds the lead still during the stand, on the same row as the teammates', () => {
    const [standStart, standEnd] = SCENES[1].stand;
    expect(zAt(standStart)).toBe(zAt(standEnd));
    expect(Math.abs(zAt(standStart) - FORMATION_ORIGIN[2])).toBeLessThan(1);
  });
});

describe('achievement facts', () => {
  it('keeps the verified award text and the team prize amount', () => {
    expect(ACHIEVEMENT).toMatchObject({
      title: 'Second Runner-Up',
      event: 'Global AI Summit Hackathon',
      prize: '₹15,000',
      prizeLabel: 'Team prize money',
      track: 'AI for Social Good',
      rank: 'Top 3 among 1,000+ teams',
      organisers: ['GLA University', 'TATA Advanced Systems Limited'],
      date: 'January 2026',
      link: 'civic',
    });
  });
});
